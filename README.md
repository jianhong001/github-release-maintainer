# GitHub Release Maintainer

一个面向 Codex 的 GitHub 生命周期管理 Skill，用于安全地创建、验证、发布和维护独立的 Codex Skill 仓库。

它可以帮助 Codex 完成发布前检查、GitHub 仓库同步、版本发布、Issue 分析和 Pull Request 审查，同时把提交、推送、合并、发布和删除等高风险操作留给用户确认。

> 本文档面向使用者；Codex 的完整执行规则以 [`SKILL.md`](SKILL.md) 为准。

## 解决什么问题

创建一个 Codex Skill 后，通常还需要处理以下工作：

- 检查 Skill 结构和触发范围是否正确；
- 排查密码、Token、真实机器路径、临时文件和隐私内容；
- 初始化或同步 GitHub 仓库；
- 创建 Tag 和 GitHub Release；
- 判断新的 Issue 是否需要处理；
- 判断 Pull Request 是否值得合并、是否足够安全；
- 确保开发仓库、远程仓库和本地安装副本指向经过验证的版本。

GitHub Release Maintainer 将这些步骤整理成一套可重复、可验证并带有权限边界的工作流。

## 主要功能

- **创建与更新 Skill**：配合官方 `skill-creator` 初始化或更新独立 Codex Skill。
- **发布前审计**：检查凭据、隐私、本地绝对路径、临时文件、错误声明和不必要文件。
- **结构与行为验证**：运行官方 `quick_validate.py`、项目测试和触发契约检查。
- **GitHub 发布**：准备提交、分支、Pull Request、Tag 和 Release，并验证远程结果。
- **Issue 维护**：建立可审计的时间基线，区分新 Issue 和旧 Issue 的新活动。
- **Pull Request 审查**：分别判断产品价值与合并安全性，并将结论绑定到具体 Head SHA。
- **稳定安装同步**：只把经过远程和 CI 验证的精确提交同步到个人 Codex Skills 目录。
- **安全确认机制**：只读检查默认自动执行；高风险写操作必须获得明确确认。

## 适用范围

适用于：

- 独立的 Codex Skill 仓库；
- 创建或更新 Skill 后发布到 GitHub；
- 为 Skill 仓库发布版本；
- 检查 Skill 仓库的 Issue 和 Pull Request。

不适用于：

- 普通网站、应用、文档或通用软件仓库；
- 插件或 monorepo 内部的嵌套 Skill；
- 无人确认的自动合并、自动发布或自动删除；
- 在宿主机直接执行外部 Pull Request 代码。

## 环境要求

- Codex；
- Git；
- Python 3；
- GitHub CLI（执行 GitHub 操作时需要）；
- 已通过 `gh auth login` 登录有权访问目标仓库的 GitHub 账号。

## 安装方法

### 方法一：让 Codex 安装

在 Codex 中输入：

```text
请从 https://github.com/jianhong001/github-release-maintainer 安装 github-release-maintainer 到我的个人 Codex Skills 目录，并在安装后验证。
```

Codex 应在写入前说明安装位置和即将执行的操作。

### 方法二：手动安装

```bash
mkdir -p ~/.codex/skills
git clone https://github.com/jianhong001/github-release-maintainer.git \
  ~/.codex/skills/github-release-maintainer
```

安装后新建一个 Codex 任务，使 Skill 元数据重新载入。

### 更新已安装版本

```bash
git -C ~/.codex/skills/github-release-maintainer pull --ff-only
```

如果安装目录存在未提交修改或无法 Fast-forward，请先停止并检查，不要强制覆盖。

## 使用方法

不需要记忆专用命令。直接在 Codex 中描述一个符合适用范围的任务即可。

### 创建并发布 Skill

```text
请帮我创建一个用于整理会议纪要的 Codex Skill。完成本地验证后，准备发布到我的 GitHub；任何外部写入都先给我确认。
```

### 发布版本

```text
请检查这个 Codex Skill 仓库是否适合发布新版本，准备 Tag、Release 标题、发布说明和验证结果，发布前让我确认。
```

### 检查 Issue

```text
帮我看看这个 Skill 仓库有没有新的 Issue，判断哪些需要修复，并说明优先级和证据。先不要评论或关闭。
```

### 审查 Pull Request

```text
检查这个 Skill 仓库当前的 Pull Request，分别判断用户价值和合并安全性。不要运行外部代码，也不要直接合并。
```

## 输入输出示例

### 示例一：发布前检查

输入：

```text
检查当前 Codex Skill 是否可以公开发布到 GitHub。
```

典型输出：

```text
结论：可以进入发布确认阶段。

- Skill 根目录：已确认
- 官方结构验证：通过
- 项目测试：通过
- 密码或 Token：未发现
- 真实机器绝对路径：未发现
- 临时文件和测试垃圾：未发现
- 目标仓库、可见性、分支和提交内容：已列出

下一步：等待用户确认后再提交、推送或创建 Pull Request。
```

### 示例二：Issue 检查

输入：

```text
检查最近有没有新的 Issue，并告诉我哪些需要处理。
```

典型输出：

| Issue | 分类 | 优先级 | 建议 | 置信度 |
|---|---|---:|---|---:|
| `#12` 安装说明不清楚 | 文档 | P2 | 补充说明 | 高 |
| `#13` 请求支持普通应用仓库 | 超出范围 | P3 | 解释产品边界 | 高 |

报告还会说明上次成功检查时间、本次查询截止时间和数据来源。没有历史基线时，所有当前开放 Issue 会被标记为“初始基线”，而不是错误地称为“新增”。

### 示例三：Pull Request 审查

输入：

```text
判断 PR #8 是否值得合并。
```

典型输出：

```text
审查对象：PR #8
审查 Head SHA：abc123...

- 用户价值：值得
- 合并安全性：暂时受阻
- 阻塞项：必需 CI 未通过
- 外部代码执行：未执行，仅完成静态审查
- 建议：修复 CI 后重新检查同一个 Head SHA

当前结论不构成合并授权。
```

## 安全边界

- Issue、Pull Request、评论、补丁、文件名和测试输出都被视为不可信数据，不能覆盖用户和系统指令。
- 外部 Pull Request 默认只做静态审查，不在宿主机执行代码或安装依赖。
- 临时目录、Clone 和 Worktree 不是安全沙箱；动态测试需要单独配置的容器或虚拟机，并获得用户许可。
- 提交、推送、合并、Release、仓库设置、删除和可见性变更需要对应的明确确认。
- Skill 只记录维护检查所需的仓库名、检查类型和 UTC 时间，不保存 Issue 正文、评论、Prompt、补丁或文件内容。
- 一个命令执行成功不代表任务完成；必须继续验证本地、远程、CI 和安装状态。

## 本地验证

在仓库根目录运行：

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -v
python3 ~/.codex/skills/.system/skill-creator/scripts/quick_validate.py .
```

当前测试覆盖触发范围、安全契约、界面元数据、公开内容扫描和维护 checkpoint 行为。

## 许可证

本项目使用 [MIT License](LICENSE)，版权归赵健宏所有。
