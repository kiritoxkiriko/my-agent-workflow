# AGENTS.md（项目级规则）

> **本文件是仓库 `kiritoxkiriko/my-agent-workflow` 的项目级 Agent 规则。**
>
> Codex / Claude Code / OpenCode 进入本仓库工作时会优先读取本文件，其后再叠加用户的全局规则。
>
> ⚠️ 三个角色别混：
> - 本文件 = **项目级规则**，只管「在本仓库迭代 workflow 资产」的 agent，不分发。
> - [`rules/AGENTS.md`](./rules/AGENTS.md) = **要分发给下游的全局规则**，通过 raw URL 被 `curl` 下载到各 agent 的规则位。
> - [`install/AGENT-BOOTSTRAP.md`](./install/AGENT-BOOTSTRAP.md) = 下游安装时执行的剧本，不是规则。
>
> 三者更新触发条件不同，不要写到一起。

## 目录

- [0. 优先级与适用范围](#0-优先级与适用范围)
- [1. 仓库内容物地图](#1-仓库内容物地图)
- [2. 何时改哪个文件](#2-何时改哪个文件)
- [3. 默认开发流程](#3-默认开发流程)
- [4. 改动前的强制核对清单](#4-改动前的强制核对清单)
- [5. 自检（提交前必跑）](#5-自检提交前必跑)
- [6. Commit / Push 规范](#6-commit--push-规范)
- [7. 发布与下游同步](#7-发布与下游同步)
- [8. 安全边界](#8-安全边界)
- [9. 后续路线](#9-后续路线)

## 0. 优先级与适用范围

1. 用户当前会话的明确要求
2. 本 `AGENTS.md`（项目级）
3. [`rules/AGENTS.md`](./rules/AGENTS.md) 中适用于所有仓库的稳定偏好

适用受众：在本仓库工作的 agent；或人类维护者按本文件做提交前自检。

---

## 1. 仓库内容物地图

仓库分三层：**规则 / 技能 / 安装**。新增东西先想清楚它属于哪一层，放错层比放错目录难改。

| 路径 | 角色 | 对外分发 |
|---|---|---|
| [`rules/AGENTS.md`](./rules/AGENTS.md) | 全局规则真相源（T3 Code 版），下游 `curl` 后写入各 agent 规则位 | ✅ raw URL |
| [`rules/AGENTS-no-t3.md`](./rules/AGENTS-no-t3.md) | 同一份规则去掉 T3 专有做法的版本；两版到「派活与交接」为止必须逐字一致 | ✅ raw URL |
| [`skills/writing-documentation/`](./skills/writing-documentation) | Skill：写文档的工程面 | ✅ raw URL 按文件下载 |
| [`skills/interrogate/`](./skills/interrogate) | Skill：多对手拆改动，只认跑出来的证据 | ✅ raw URL 按文件下载 |
| [`skills/reframe/`](./skills/reframe) | Skill：换术语、借邻域词、重写描述 | ✅ raw URL 按文件下载 |
| [`install/AGENT-BOOTSTRAP.md`](./install/AGENT-BOOTSTRAP.md) | Agent 环境安装剧本 | ✅ raw URL |
| [`install/TERMINAL-SETUP.md`](./install/TERMINAL-SETUP.md) | macOS 终端工具链剧本，独立于 Agent 环境 | ✅ raw URL |
| [`README.md`](./README.md) | 给人类的仓库地图与快速开始 | 仅 GitHub 阅读 |
| [`AGENTS.md`](./AGENTS.md)（本文件） | 项目级迭代规则 | ❌ |
| [`LICENSE`](./LICENSE) | MIT | ✅ |

> 不要把全局规则写进本文件，也不要把项目流程写进 `rules/AGENTS.md`。

---

## 2. 何时改哪个文件

| 触发情境 | 改哪个 | 同步要点 |
|---|---|---|
| 新增 / 删除 / 重命名 Skill | `README.md` §随仓库分发的 Skill + `install/AGENT-BOOTSTRAP.md` §1 的 `BUNDLED_SKILLS` / `BUNDLED_SKILL_FILES` | 两处名字必须完全一致；`skills/` 下加减文件都要改 `BUNDLED_SKILL_FILES` |
| 新增支持一种 agent | `README.md` §支持哪些 Agent + 剧本 §1 的 case + §3 软链接 + §5 验证 | 派生路径优先复用 `~/.agents/AGENTS.md` 通用位 |
| 调整下游全局工作流 | `rules/AGENTS.md` 对应章节 | 「派活与交接」之前的改动两份都要改；之后只改对应版本 |
| 改安装步骤 / 升级方式 | `install/AGENT-BOOTSTRAP.md`（agent 视角）+ `README.md` §快速开始（人类视角） | 两边小节序号对齐，便于互相引用 |
| 改终端工具链 | `install/TERMINAL-SETUP.md` + `README.md` 的入口与摘要 | 不并进 `AGENT-BOOTSTRAP.md`；不得无提示覆盖用户 dotfiles |
| 改本仓库迭代流程 | 本文件 | 不影响下游 |
| 措辞 / 排版微调 | 谁的就改谁的 | — |

判断口诀：**新规则给下游 → `rules/`；安装动作 → `install/`；可复用能力 → `skills/`；新解释 → `README.md`；本仓库怎么干 → 本文件。**

---

## 3. 默认开发流程

多数改动是轻量任务，默认这样走：

```text
理解请求 → 影响面分析 → 直接改 → 自检 → 输出报告
```

升级到中流程的信号：

- 同时改 ≥ 3 个文件且彼此有引用关系
- 引入新目标 agent、新安装机制或新分发协议
- 改动影响已分发内容的兼容性

升级时先明确目标、边界、风险和验证方式，再进入实现。

---

## 4. 改动前的强制核对清单

- [ ] 这属于「规则」「Skill」「安装」「人类导览」「项目流程」哪一类？只动对应文件。
- [ ] 是否动了 `rules/` 里被 `curl` 分发的部分？下游要重跑安装才能拿到新版，commit message 里提示。
- [ ] 是否动了 `install/AGENT-BOOTSTRAP.md` 里的 `BUNDLED_SKILLS`、`BUNDLED_SKILL_FILES`？必须和 README 的 Skill 表一致。
- [ ] `README.md` 与剧本的小节编号还能对上吗（§1 平台与预检、§2 共享安装、§3 软链接、§4 规则、§5 验证）？
- [ ] 是否改了 `install/TERMINAL-SETUP.md`？同步核对 README 的入口与摘要，且不得写私人绝对路径或凭证。
- [ ] 命令是否仍然**不需要 clone 本仓库**就能跑完？（这是硬约束）

---

## 5. 自检（提交前必跑）

```bash
# 5.1 README ↔ BOOTSTRAP ↔ skills/ 三处 Skill 名单一致
readme_skills=$(grep -oE '`(writing-documentation|interrogate|reframe)`' README.md | tr -d '`' | sort -u)
boot_skills=$(grep -oE 'BUNDLED_SKILLS=\([^)]*\)' install/AGENT-BOOTSTRAP.md \
  | sed 's/BUNDLED_SKILLS=(//; s/)//' | tr -s ' ' '\n' | sed '/^$/d' | sort -u)
disk_skills=$(find skills -maxdepth 2 -name SKILL.md -exec dirname {} \; | sed 's|skills/||' | sort -u)
diff <(echo "$readme_skills") <(echo "$boot_skills") && echo "[ok] README ↔ BOOTSTRAP Skill 名单一致"
diff <(echo "$boot_skills") <(echo "$disk_skills") && echo "[ok] BOOTSTRAP ↔ skills/ 实际目录一致"

# 5.1b BUNDLED_SKILL_FILES 与 skills/ 实际文件一致，且不含私人路径
bundled_listed=$(awk '/^BUNDLED_SKILL_FILES=\(/{f=1;next} f&&/^\)/{f=0} f{print $1}' install/AGENT-BOOTSTRAP.md | sort)
bundled_actual=$(cd skills && find . -type f ! -name '.DS_Store' | sed 's|^\./||' | sort)
diff <(echo "$bundled_listed") <(echo "$bundled_actual") && echo "[ok] BUNDLED_SKILL_FILES ↔ skills/ 一致"
grep -rnE '/Users/|bytedance' skills && echo "[warn] skills/ 含私人路径" || echo "[ok] skills/ 无私人路径"

# 5.1c 两份全局规则在「派活与交接」之前逐字一致
diff <(sed '/^## 派活与交接/,$d' rules/AGENTS.md) <(sed '/^## 派活与交接/,$d' rules/AGENTS-no-t3.md) \
  && echo "[ok] rules/ 两份前半段一致"

# 5.2 raw URL 拼写
grep -qE 'raw\.githubusercontent\.com/kiritoxkiriko/my-agent-workflow/next/rules/AGENTS\.md' README.md install/AGENT-BOOTSTRAP.md \
  && echo "[ok] rules/AGENTS.md raw URL" \
  || echo "[warn] 未匹配到 rules/AGENTS.md raw URL"
grep -qE 'raw\.githubusercontent\.com/kiritoxkiriko/my-agent-workflow/next/install/AGENT-BOOTSTRAP\.md' README.md \
  && echo "[ok] AGENT-BOOTSTRAP.md raw URL" \
  || echo "[warn] 未匹配到 AGENT-BOOTSTRAP.md raw URL"
grep -qE 'raw\.githubusercontent\.com/kiritoxkiriko/my-agent-workflow/next/install/TERMINAL-SETUP\.md' README.md \
  && echo "[ok] TERMINAL-SETUP.md raw URL" \
  || echo "[warn] 未匹配到 TERMINAL-SETUP.md raw URL"

# 5.3 没有残留的旧路径（本文件含检查用字面量，排除自身）
grep -rn 'global/AGENTS' README.md install/ rules/ && echo "[warn] 还残留 global/AGENTS"
# README 在根目录，指向安装剧本必须带 install/ 前缀
grep -nE '\]\(\./(AGENT-BOOTSTRAP|TERMINAL-SETUP)\.md\)' README.md && echo "[warn] README 里安装剧本链接少了 install/ 前缀"
echo "[done] 5.3 旧路径检查"

# 5.4 文件大小 sanity check，防误清空
for f in AGENTS.md rules/AGENTS.md rules/AGENTS-no-t3.md install/AGENT-BOOTSTRAP.md install/TERMINAL-SETUP.md README.md LICENSE; do
  size=$(wc -c < "$f")
  [ "$size" -gt 200 ] && echo "[ok]  $f ($size B)" || echo "[warn] $f 仅 $size B，疑似被清空"
done

# 5.5 文档检查：Markdown 超过 100 行要有目录，代码块要有语言
python3 skills/writing-documentation/scripts/check_doc.py README.md AGENTS.md install/*.md rules/*.md skills/*/SKILL.md
```

输出全部 `[ok]` 才能进 §6。

---

## 6. Commit / Push 规范

- 格式：`<type>(scope): <summary>`
- `summary` 用中文，动词开头，≤ 50 字，不加句号
- 常用 `scope`：`rules` / `skills` / `install` / `readme` / `agents`

```text
feat(skills): 落地 interrogate 与 reframe
docs(readme): 按三层结构重写仓库导览
refactor(rules): global/ 改名为 rules/
chore(install): 更新 skill 分发清单
```

只在用户明确要求时 `commit` / `push`。用 `git add <file>` 逐个列文件，禁用 `git add -A` / `git add .`，免得把 `*.bak.*` 带进去。

---

## 7. 发布与下游同步

本仓库没有 release，但要记住：

- `rules/`、`install/`、`skills/` 一旦推到默认分支，下游**任何时候重跑 README 里的 raw URL** 都会拿到新版本。
- 所以别在默认分支上留半成品；大改走特性分支，或者一次提交做完。
- 需要钉版本时，在 commit message 里写明 SHA，让人用 `https://raw.githubusercontent.com/kiritoxkiriko/my-agent-workflow/<sha>/rules/AGENTS.md`。

---

## 8. 安全边界

- 不把私人路径（如 `/Users/<name>/...`）写进任何会被 `curl` 分发的文件；只用 `$HOME` / `~/`。
- 不把内部链接、内网 ID、token、API Key 写进任何文件。
- 本文件可以用仓库内相对路径做示意，同样不放凭证。

---

## 9. 后续路线

按需扩，不强制。新增项同时更新本节和 [README.md](./README.md)：

- [ ] 加 GitHub Actions：`rules/` 或 `skills/` 改动时自动跑 §5 自检。
- [ ] 提供 `install.sh` 一键脚本，整合 README 五步，仍不要求 clone。
- [ ] README 补「钉到 commit SHA」的用法段。
- [ ] 适配更多 agent：cursor / cline / aider / continue，每加一个按 §2 同步三处。
