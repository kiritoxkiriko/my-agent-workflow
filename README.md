# my-agent-workflow

> 个人 AI Coding Agent 工作流：一份跨仓库通用的全局规则、三个随仓库分发的 Skill，和把它们装进 Codex CLI / Codex App、Claude Code、OpenCode 的安装剧本。

- 仓库地址：<https://github.com/kiritoxkiriko/my-agent-workflow>
- 沟通语言：简体中文。

## 目录

- [这是什么](#这是什么)
- [仓库结构](#仓库结构)
- [核心理念](#核心理念)
- [支持哪些 Agent](#支持哪些-agent)
- [快速开始（让 Agent 安装）](#快速开始让-agent-安装)
- [快速开始（人类操作版）](#快速开始人类操作版)
- [随仓库分发的 Skill](#随仓库分发的-skill)
- [可选：终端工具链](#可选终端工具链)
- [升级与卸载](#升级与卸载)
- [来源](#来源)
- [License](#license)

## 这是什么

这个仓库只管一件事：让任何一台机器上的 coding agent，按同一套规矩干活。

它不提供业务能力，也不是某个项目的脚手架。装完之后你得到的是三样东西：规则进入 agent 的全局指令位，Skill 进入共享目录并被各平台软链接，终端工具链可选地补齐。

| 目录 | 内容 | 谁看 |
|---|---|---|
| [`rules/`](./rules) | 全局规则：指令优先级、怎么配合、哪些事先问、怎么改、怎么验、写文档、派活与交接 | agent 每次会话都读 |
| [`skills/`](./skills) | 随仓库分发的 Skill：`writing-documentation`、`interrogate`、`reframe` | agent 按触发词调用 |
| [`install/`](./install) | 安装剧本：[`AGENT-BOOTSTRAP.md`](./install/AGENT-BOOTSTRAP.md) 装 Agent 环境，[`TERMINAL-SETUP.md`](./install/TERMINAL-SETUP.md) 配 macOS 终端 | 执行安装的 agent |
| [`AGENTS.md`](./AGENTS.md) | 本仓库自己的维护规则 | 只有在本仓库改东西时 |

全局规则只写跨仓库稳定成立的偏好，项目布局和构建命令留给各项目自己的 `AGENTS.md`。这条边界守不住，规则会越写越长，最后没人读。

## 仓库结构

```text
my-agent-workflow/
├── README.md              你正在读的这份
├── AGENTS.md              维护本仓库的规则，不分发
├── rules/
│   ├── AGENTS.md          T3 Code 版全局规则
│   └── AGENTS-no-t3.md    不带 T3 的版本，两版到「派活与交接」为止逐字一致
├── skills/
│   ├── writing-documentation/
│   ├── interrogate/
│   └── reframe/
└── install/
    ├── AGENT-BOOTSTRAP.md Agent 环境安装剧本
    └── TERMINAL-SETUP.md  macOS 终端工具链
```

两份全局规则拆开是有原因的：`rules/AGENTS.md` 用到 T3 Code 的 handoff、worktree、子会话，`rules/AGENTS-no-t3.md` 换成各 harness 自己的等价做法。公共部分逐字相同，改的时候两边都要改。

## 核心理念

- 先读上下文和已有改动，再做与任务直接相关的修改。
- 轻量任务直接处理；复杂的先明确目标、边界、风险和验收方式。
- Skill 只存一份实体，各平台软链接共用。改共享实体会同时影响所有引用了它的平台。
- 安装保留已有文件和本地修改，冲突先核对再动。
- 没有新的验证证据，不说「通过」「完成」「可合并」。
- 提交和推送按任务需要直接做，发起合并请求之前先问。

## 支持哪些 Agent

Skill 实体统一放在 `~/.agents/skills/<name>/`，各平台用软链接指过去。

| Agent | Skill 入口 | 规则文件 |
|---|---|---|
| Codex CLI / Codex App | `~/.codex/skills/<name>` → 共享实体 | `~/.codex/AGENTS.md` |
| Claude Code | `~/.claude/skills/<name>` → 共享实体 | `~/.claude/CLAUDE.md` |
| OpenCode | `~/.config/opencode/skills/<name>` → 共享实体 | `~/.agents/AGENTS.md`，通过 instructions 引用 |
| 其他兼容 Agent | 直接用共享目录，或按平台要求设入口 | 按平台要求加载 `~/.agents/AGENTS.md` |

规则是「通用位 + 平台副本」，两份内容一致；Skill 是「一份实体 + 软链接」。文件就位不等于生效，装完要在目标 agent 里确认它认到了。

## 快速开始（让 Agent 安装）

把下面这句话交给目标 agent，替换成你要装的平台：

> 请阅读并按 <https://raw.githubusercontent.com/kiritoxkiriko/my-agent-workflow/next/install/AGENT-BOOTSTRAP.md> 完成本机安装；目标平台是 `codex`（或 `claude` / `opencode` / `agents`）。保留已有安装和本地修改，遇到冲突先展示差异。

不需要 clone 本仓库。规则和 Skill 都按文件从 raw URL 下载。

## 快速开始（人类操作版）

下面五步和安装剧本的 §1–§5 一一对应。完整命令以剧本为准，在同一个 Bash 会话里依次执行；别把 Markdown 文件直接丢给 shell。

### 1. 选平台并预检

在剧本 §1 设 `PLATFORM=codex`、`claude`、`opencode` 或 `agents`，初始化目录和 Skill 清单，检查共享实体、各平台旧安装和规则文件。

发现独立的旧安装时，先核它的上游、提交和未提交改动；确认保留哪版、备份之后再迁进共享目录。脚本不会替你覆盖旧目录，也不会自动迁移。

### 2. 安装共享 Skill

跑剧本 §2，把缺失的 Skill 装到 `~/.agents/skills`。三个 Skill 都按文件从 raw URL 下载，已有的合法实体会跳过，不自动更新。

例如 `writing-documentation` 的实体在 `~/.agents/skills/writing-documentation/SKILL.md`。每个 Skill 只装一次，多平台共用。

### 3. 建平台软链接

跑剧本 §3，给选定平台建入口：

```text
~/.codex/skills/writing-documentation  ──→ ~/.agents/skills/writing-documentation
~/.claude/skills/writing-documentation ─→ ~/.agents/skills/writing-documentation
```

正确的已有链接会跳过；独立目录、错链和死链报冲突并保留现场。装第二个平台时换 `PLATFORM` 重跑，已装的共享实体会跳过。

### 4. 同步规则

跑剧本 §4，从下面地址下载规则，比较差异后备份再写入通用位和平台副本：

<https://raw.githubusercontent.com/kiritoxkiriko/my-agent-workflow/next/rules/AGENTS.md>

OpenCode 还要把 `~/.agents/AGENTS.md` 合并进 `~/.config/opencode/opencode.json` 的 instructions，保留现有条目和其他配置。

### 5. 验证

跑剧本 §5，检查每个 `SKILL.md`、软链接指向和规则副本一致。然后重开目标 agent 的会话，看 Skill 清单里有没有这三个，或者说一句「写一份文档」验证触发。

脚本能验证文件和链接，验证不了会话有没有真的加载。

## 随仓库分发的 Skill

| Skill | 触发场景 |
|---|---|
| [`writing-documentation`](./skills/writing-documentation) | 写、改、整理技术文档与工作文档：写在哪、用什么骨架、飞书版式与归属、交付前怎么验 |
| [`interrogate`](./skills/interrogate) | 逼供：多个对手并行拆一处改动，每条发现必须有跑出来的证据 |
| [`reframe`](./skills/reframe) | 换词：给要做的东西配上专家术语，从相邻领域借词，再用新词重写描述 |

业务类 Skill（飞书、云厂商、浏览器等）由各自来源管理，不随本仓库分发。

## 可选：终端工具链

macOS + Homebrew + Zsh 用户可以把这句交给 agent：

> 请阅读并按 <https://raw.githubusercontent.com/kiritoxkiriko/my-agent-workflow/next/install/TERMINAL-SETUP.md> 配置本机终端；保留已有配置，修改前先备份并展示差异。

[TERMINAL-SETUP.md](./install/TERMINAL-SETUP.md) 会做四件事：

- 装 Yazi、zoxide 和图片 / 视频 / PDF / 压缩包的预览依赖。
- 配 Yazi 的目录书签、Solarized Light / Dark 自动切换，Neovim 设为默认编辑器。
- 加 `y` 的退出换目录函数和 zoxide 的 `z` / `zi`，移除功能重叠的 `jump`。
- 给 Neovim 装 `solarized.nvim`，跟着 Ghostty 的深浅色走。

终端配置和 Agent 安装互不依赖。这份剧本不装 Neovim 的 Codex 插件；卸载 `jump` 之前仍然要用户点头。

## 升级与卸载

- **规则升级**：对每个装过的平台重跑剧本 §4，比较差异、备份后同步。
- **Skill 升级**：按剧本 §6 下载新版，逐文件 diff，确认后备份替换。所有平台共用更新后那份。
- **单个平台停用 Skill**：只删该平台的软链接。删共享实体会影响其他平台，先核对引用再问。
- **改分发清单**：同时更新本文的 Skill 表和剧本 §1 的 `BUNDLED_SKILLS`、`BUNDLED_SKILL_FILES`。
- **终端升级或回滚**：按 [TERMINAL-SETUP.md](./install/TERMINAL-SETUP.md) §2 / §8 执行，先备份再合并。

## 来源

规则和 Skill 分三个来源，改的时候按这个分：

| 来源 | 内容 | 处理方式 |
|---|---|---|
| [卡兹克（@Khazix0918）的推文](https://x.com/Khazix0918/status/2124680457623425334) | `rules/AGENTS.md` 的写作方向和取材 | 只是启发，规则从零重写，不含他人原文 |
| [backnotprop/pstack](https://github.com/backnotprop/pstack)（MIT，上游 `cursor/plugins/pstack`，作者 Poteto） | 「怎么改」「怎么验」里的四条方法论，以及 `interrogate`、`reframe` 两个 Skill 的原型 | 只取思路，中文重写，没有引入它的原则库、agent 定义和模型选择机制 |
| 本仓库 | `writing-documentation`、安装剧本、终端剧本 | 自己写 |

从 pstack 吸收的四条，方便以后对照上游：

| 本仓库的说法 | 上游原则 | 大意 |
|---|---|---|
| 造杠杆 | `principle-build-the-lever` | 同类改动不是两三处手改得完的，先写脚本、codemod 或检查 |
| 前提怀疑 | `principle-attack-the-premise` | 同一处连修两次不过，先写下失败共有的前提，再测它 |
| 数字的可信度 | `principle-explain-the-number` | 跑之前先写什么结果会改变决定、噪声多大，再报是什么在限制它 |
| 测试的两个反向改动 | `principle-test-behavior-not-implementation` | 把行为改坏要红，只换内部实现要绿 |

两个 Skill 也来自它，但都重写过：

- `interrogate` 原版串了 `arena` 和 `in-your-own-words` 两个 Skill，还从 `pstack-models` 配置文件里按角色挑模型。这里把需要的部分内联进来，模型按本仓库规则固定，不再依赖那两个文件。
- `reframe` 原版要求每个术语都配一条确认过用法的链接。这条保留，因为它是整个 Skill 里唯一防灌水的东西。

没有整套引入的原因：上游约 56 个 Skill、19 万字符，入口文件要求几乎所有原则在场；它默认「可逆的错误不必阻塞，先做后纠偏」，和本仓库要先问的清单直接冲突。

## License

- 本仓库：MIT，见 [LICENSE](./LICENSE)。
- `rules/AGENTS.md` 与 `rules/AGENTS-no-t3.md`：本仓库独立撰写，写作方向受上述推文启发，不含他人规则原文。
- `skills/` 下三个 Skill：随本仓库，MIT。

Fork 之后可以按自己的偏好改 `rules/`；项目级约束继续留在各项目自己的 `AGENTS.md` 里。
