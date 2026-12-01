#!/usr/bin/env python3
"""检查 Markdown 文档里的常见问题。

用法：
    python3 check_doc.py <file.md> [more.md ...] [--json]

只报不改：要不要改由内容和上下文决定。
退出码：0 没有 error；1 有 error；2 参数或读文件失败。
"""

import argparse
import json
import os
import re
import sys

# 模板空话。出现在正文里基本都能删掉而不损失信息。
FILLER_PHRASES = [
    "本文介绍了",
    "本文主要介绍",
    "本文旨在",
    "众所周知",
    "不言而喻",
    "综上所述",
    "下面我们来看",
    "接下来我们来看",
    "让我们来看看",
    "在当今",
]

# 含糊指路词。文档要能独立读通，指代必须写全。
GUIDE_PHRASES = [
    "如上文",
    "上文所述",
    "见上文",
    "前文提到",
    "前面提到",
    "前面说到",
    "刚才提到",
    "刚才那个",
    "如上所述",
]

PLACEHOLDER = re.compile(r"(?<![A-Za-z0-9])(TODO|TBD|FIXME|XXX)(?![A-Za-z0-9])")
FENCE = re.compile(r"^(```+|~~~+)(.*)$")
HEADING = re.compile(r"^(#{1,6})\s+(\S.*)$")
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")

# 代码块里允许不标语言的情况：纯输出、目录树。留空仍然提示，
# 因为大多数渲染器把无标识代码块当纯文本，语法高亮和复制体验都会变差。
SKIP_LINK_SCHEMES = ("http://", "https://", "mailto:", "tel:", "#", "ftp://")

MAX_TABLE_COLUMNS = 5
TOC_AFTER_LINES = 100
TOC_HEADING = re.compile(r"^#{1,6}\s+.*目录")
TABLE_ROW = re.compile(r"^\|.*\|$")
TABLE_SEPARATOR = re.compile(r"^\|[\s:|-]+\|$")


class Issue(object):
    def __init__(self, line, level, rule, message):
        self.line = line
        self.level = level
        self.rule = rule
        self.message = message

    def as_dict(self):
        return {
            "line": self.line,
            "level": self.level,
            "rule": self.rule,
            "message": self.message,
        }


def mask_quoted(line):
    """把行内代码和引号内容替换成等长空格。

    文中引用坏例子（「本文介绍了……」）是在讲反例，不该算进这份文档的问题。
    等长替换保证报告里的列位置仍然对得上原文。
    """
    for pattern in (r"`[^`]*`", r"「[^」]*」", r"“[^”]*”", r"「[^」]*$", r"“[^”]*$"):
        line = re.sub(pattern, lambda m: " " * len(m.group(0)), line)
    return line


def check_file(path):
    issues = []
    try:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
    except OSError as exc:
        raise SystemExit("无法读取 %s：%s" % (path, exc))
    except UnicodeDecodeError:
        raise SystemExit("无法按 UTF-8 读取 %s，确认文件编码后重试" % path)

    lines = text.splitlines()
    base_dir = os.path.dirname(os.path.abspath(path))

    fence = None  # (起始行号, 标记, 语言)
    prev_heading_level = 0
    in_table = False
    has_toc = False

    for number, line in enumerate(lines, 1):
        stripped = line.strip()

        match = FENCE.match(stripped)
        if fence is None:
            if match:
                marker = match.group(1)
                info = match.group(2).strip()
                fence = (number, marker, info)
                in_table = False
                if not info:
                    issues.append(Issue(
                        number, "warning", "fence-no-lang",
                        "代码块没有语言标识（写 bash、yaml、json、python 或 text）",
                    ))
                continue

            # 代码块之外才检查正文
            if line != line.rstrip():
                issues.append(Issue(
                    number, "warning", "trailing-space", "行尾有多余空格",
                ))

            heading = HEADING.match(stripped)
            if heading:
                if TOC_HEADING.match(stripped):
                    has_toc = True
                level = len(heading.group(1))
                if prev_heading_level and level > prev_heading_level + 1:
                    issues.append(Issue(
                        number, "warning", "heading-jump",
                        "标题层级从 %d 跳到 %d，中间缺一级" % (prev_heading_level, level),
                    ))
                if heading.group(2).rstrip().endswith("。"):
                    issues.append(Issue(
                        number, "warning", "heading-period", "标题以句号结尾",
                    ))
                prev_heading_level = level

            # 表格只看表头那一行；分隔行不算新表，同一个表格只报一次。
            if TABLE_ROW.match(stripped):
                if not in_table and not TABLE_SEPARATOR.match(stripped):
                    in_table = True
                    columns = len(stripped.strip("|").split("|"))
                    if columns > MAX_TABLE_COLUMNS:
                        issues.append(Issue(
                            number, "warning", "table-too-wide",
                            "表格有 %d 列，超过 %d 列就拆表或改列表"
                            % (columns, MAX_TABLE_COLUMNS),
                        ))
            else:
                in_table = False

            if not stripped.startswith("#"):
                masked = mask_quoted(line)
                for phrase in FILLER_PHRASES:
                    if phrase in masked:
                        issues.append(Issue(
                            number, "warning", "filler",
                            "模板空话「%s」，删掉后补一句具体内容" % phrase,
                        ))
                for phrase in GUIDE_PHRASES:
                    if phrase in masked:
                        issues.append(Issue(
                            number, "warning", "vague-reference",
                            "含糊指路「%s」，改成具体指代" % phrase,
                        ))
                for found in PLACEHOLDER.findall(masked):
                    issues.append(Issue(
                        number, "warning", "placeholder",
                        "占位符 %s 没有替换" % found,
                    ))

            for label, target in LINK.findall(line):
                if not target or target.startswith(SKIP_LINK_SCHEMES):
                    continue
                if target.startswith("//"):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                if path_part.startswith("/"):
                    continue  # 站点绝对路径，脚本判断不了
                resolved = os.path.normpath(os.path.join(base_dir, path_part))
                if not os.path.exists(resolved):
                    issues.append(Issue(
                        number, "error", "broken-relative-link",
                        "相对链接「%s」指向不存在的文件（%s）" % (target, resolved),
                    ))
                if not label.strip():
                    issues.append(Issue(
                        number, "warning", "empty-link-text", "链接没有文字",
                    ))
        else:
            start_line, marker, _info = fence
            if match and match.group(1)[0] == marker[0] and not match.group(2).strip():
                fence = None

    if fence is not None:
        issues.append(Issue(
            fence[0], "error", "fence-unclosed",
            "代码块没有闭合，一直到文件末尾",
        ))

    if len(lines) > TOC_AFTER_LINES and not has_toc:
        issues.append(Issue(
            1, "warning", "missing-toc",
            "全文 %d 行，超过 %d 行要给一个「目录」小节" % (len(lines), TOC_AFTER_LINES),
        ))

    return issues


def render(files, issues_by_file):
    total_errors = 0
    total_warnings = 0
    for path in files:
        issues = issues_by_file[path]
        if not issues:
            print("%s\n  没有发现问题" % path)
            continue
        print(path)
        for issue in sorted(issues, key=lambda item: item.line):
            print("  %4d: %-7s %s" % (issue.line, issue.level, issue.message))
            if issue.level == "error":
                total_errors += 1
            else:
                total_warnings += 1
    if files:
        print("\n共 %d 个 error，%d 个 warning" % (total_errors, total_warnings))
    return total_errors


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="检查 Markdown 文档的常见问题：代码块、空话、指路词、占位符、标题层级、相对链接。",
    )
    parser.add_argument("files", nargs="+", help="要检查的 Markdown 文件")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出，便于脚本处理")
    args = parser.parse_args(argv)

    issues_by_file = {}
    for path in args.files:
        issues_by_file[path] = check_file(path)

    if args.json:
        payload = {
            "files": [
                {"path": path, "issues": [issue.as_dict() for issue in issues_by_file[path]]}
                for path in args.files
            ],
            "summary": {
                "errors": sum(1 for p in args.files for i in issues_by_file[p] if i.level == "error"),
                "warnings": sum(1 for p in args.files for i in issues_by_file[p] if i.level == "warning"),
            },
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 1 if payload["summary"]["errors"] else 0

    errors = render(args.files, issues_by_file)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
