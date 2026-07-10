# Safe Review

**一个给 Claude Code / Codex 等 Vibe Coding 工具用的安全与测试回归审查 Skill。**
**A security & test-regression review skill for Claude Code / Codex and other Vibe Coding tools.**

`/safe_review` 不是"帮你冲测试覆盖率"的工具。它的目标很具体：AI 快速迭代改代码时，最容易被无意改坏的往往是**权限判断、数据归属过滤、核心业务规则**——这个 Skill 教 AI 分清主次，优先守住这几件事，并把关键检查沉淀成可重复运行的自动回归网。

`/safe_review` is not "generate more tests for coverage's sake." Its scope is narrow and deliberate: when AI agents iterate on code quickly, the things most likely to break silently are **authorization checks, data-ownership filters, and core business rules**. This skill teaches the AI to triage — protect those first — and turn the key checks into a repeatable automated regression net.

---

## 为什么需要这个 / Why this exists

AI 辅助开发很擅长把功能做出来，但容易在下面这些地方悄悄留下漏洞：
- 改了一个查询接口，忘记加回 `owner_id` 过滤条件 → 越权读到别人的数据
- 加了一个新角色，某个旧接口的权限判断没跟着更新
- 为了让测试通过，Mock 掉了真正该测的业务规则，测试永远是绿的

`/safe_review` 强制走一遍"风险分级 → 测试矩阵 → 自动化 → 故意改错验证测试有效性 → 攻击者视角检查 → 结构化报告"的流程，而不是让 AI 凭感觉说"看起来没问题"。

AI-assisted development is great at shipping features, but quietly weak at:
- Forgetting to re-add an `owner_id` filter after touching a query → horizontal privilege escalation
- Adding a new role without updating an old endpoint's permission check
- Mocking away the actual business rule just to make a test pass (permanently green, permanently useless)

`/safe_review` forces a disciplined pass — risk triage, test matrix, automation, mutation verification, attacker-perspective checks, structured report — instead of letting the AI just say "looks fine."

## 六大能力 / What it does

1. **分清主次** — P0（权限/数据隔离/资金/核心业务）> P1（常用路径）> P2（普通功能）> P3（纯 UI），不平均用力
2. **正常/边界/异常全覆盖** — 每个关键功能至少 1 正常 + 2~5 边界 + 2~5 异常用例
3. **自动回归网** — 单元/接口/集成/安全回归/关键路径冒烟五类测试，优先复用项目已有测试框架
4. **当下假测试验证** — 故意制造小范围可回滚的错误，确认测试真的会失败，恢复后确认测试真的会通过
5. **安全攻防测试** — 以攻击者视角非破坏性地检查越权、越权、参数篡改、敏感字段泄露、注入、文件安全、业务逻辑绕过、速率限制
6. **避免过度测试** — 明确说明"哪里不值得深度测试、为什么"，不为覆盖率制造低价值用例

## 安装 / Installation

### Claude Code

把整个 `skills/safe-review/` 目录复制到你的 Skill 目录：

```bash
# 项目级（只在当前仓库生效）
cp -r skills/safe-review <your-project>/.claude/skills/safe-review

# 全局级（所有项目都能用）
cp -r skills/safe-review ~/.claude/skills/safe-review
```

之后在 Claude Code 里直接输入 `/safe_review` 即可触发（Claude Code 会根据 `SKILL.md` 的 `description` 自动识别相关场景，也支持中文提问如"帮我做个安全审查"）。

Copy the whole `skills/safe-review/` folder into `.claude/skills/` (project-level) or `~/.claude/skills/` (global), then type `/safe_review` in Claude Code.

### Codex CLI

⚠️ **重要：`assets/report-skeleton.md`（复制骨架）和 `scripts/check_report_format.py`（格式校验脚本）都用相对路径找 `skills/safe-review/` 这个文件夹本身，所以务必保留整个 `skills/safe-review/` 目录结构，不要只单独复制 `SKILL.md` 一个文件——否则骨架复制和格式校验这两个关键约束会失效，格式一致性会退化回"纯提示词自觉遵守"的弱约束。**

推荐做法：把整个仓库（或至少整个 `skills/safe-review/` 目录）clone/放在 Codex 能访问的路径下，然后在 `~/.codex/prompts/safe_review.md` 放一个"指路"用的极简 prompt：

```bash
mkdir -p ~/.codex/prompts
cat > ~/.codex/prompts/safe_review.md <<'EOF'
读取并严格遵循 <你的本地路径>/safe_review/skills/safe-review/SKILL.md 里的全部指令
（包括其引用的 references/、assets/report-skeleton.md、scripts/check_report_format.py），
对当前项目执行一次完整的 Safe Review。
EOF
```

Codex 的 prompt 文件不支持 YAML frontmatter，所以如果你坚持要把 `SKILL.md` 正文整个复制进 prompt 文件，记得先去掉顶部的 `---` frontmatter 块；但更推荐上面"指路"的做法，让 Codex 直接读原始文件夹，保留骨架复制和格式校验脚本的机械约束。

> ⚠️ Codex CLI 的自定义 prompt 机制随版本可能调整，请以 `codex --help` 或官方文档为准。

Codex CLI supports custom prompts as markdown files under `~/.codex/prompts/`, triggered with `/filename`. **Keep the whole `skills/safe-review/` folder intact** — `assets/report-skeleton.md` and `scripts/check_report_format.py` are located via relative paths from `SKILL.md`, so copying only `SKILL.md` breaks the copy-paste skeleton and the format-checker script, degrading format enforcement back to "the model just has to remember to follow it." Prefer a thin pointer prompt that tells Codex to read and follow the real `SKILL.md` in place, over copying its contents elsewhere.

### 其他 Vibe Coding 工具 / Other tools

任何支持"把一段 Markdown 指令当系统/项目级提示词加载"的工具，都可以直接把 `skills/safe-review/SKILL.md`（连同 `references/`）当作项目文档使用，让 AI 在需要时读取。

Any tool that can load a markdown instruction as a system/project prompt can just point the AI at `skills/safe-review/SKILL.md` (and `references/` for details) as project documentation.

## 快速开始 / Quick start

```
/safe_review                     # 审查当前 Git 变更（默认）
/safe_review src/api/orders.ts   # 审查指定文件
/safe_review 订单导出接口         # 审查指定业务功能
/safe_review --full-repo         # 审查全仓库关键路径
```

完整示例报告见 [`examples/sample-report.md`](examples/sample-report.md)。

## 目录结构 / Repository layout

```
safe_review/
├── skills/safe-review/
│   ├── SKILL.md              # 主技能文件（Claude Code 直接可用）
│   ├── references/           # 分级标准 / 测试用例设计 / 假测试验证 / 攻防手册 / 框架速查 / 报告模板
│   ├── assets/
│   │   └── report-skeleton.md   # 报告标题骨架（只有标题，无正文），供 AI 直接复制粘贴，避免自由改写标题
│   └── scripts/
│       ├── detect_stack.sh          # 只读的技术栈探测脚本（Unix/Codex 容器）
│       ├── detect_stack.ps1         # 同上，Windows PowerShell 版本
│       ├── new_report.py            # 从 report-skeleton.md 生成可编辑的草稿文件，标题由脚本写入而非模型默写
│       └── check_report_format.py   # 程序化校验最终报告的标题是否与骨架逐字一致、是否误用繁体中文
├── examples/
│   └── sample-report.md      # 完整示例报告
├── LICENSE
└── README.md
```

### Windows 上运行 PowerShell 探测脚本

`scripts/detect_stack.ps1` 内容只读，不写入/不修改任何文件，但如果本机 PowerShell 执行策略是默认的 `Restricted`，直接执行会被拦截。用下面这条命令绕过（只影响本次执行，不改全局策略）：

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File skills\safe-review\scripts\detect_stack.ps1
```

On Windows, if the default `Restricted` execution policy blocks the script, run it with a one-off bypass (it does not change your global policy): `powershell -NoProfile -ExecutionPolicy Bypass -File skills\safe-review\scripts\detect_stack.ps1`.

## 安全边界 / Safety boundaries

本 Skill 设计为**非破坏性**：默认只在本地/测试/预发或用户明确授权的环境执行验证；不主动扫描公网目标；不执行破坏性 payload；"当下假测试"的故意改错必须可回滚且不得提交；修改安全相关逻辑前必须提醒用户确认。详见 [`skills/safe-review/SKILL.md`](skills/safe-review/SKILL.md) 中的"安全边界"章节。

This skill is designed to be non-destructive by default: verification only runs in local/test/staging or explicitly authorized environments; no scanning of public unknown targets; no destructive payloads; mutation-testing changes must be revertible and never committed; any change to security-related logic requires explicit user confirmation first. See the "安全边界" section in [`skills/safe-review/SKILL.md`](skills/safe-review/SKILL.md).

## License

MIT，见 [LICENSE](LICENSE)。欢迎 fork、修改、提 PR。

MIT licensed — see [LICENSE](LICENSE). Forks, edits, and PRs welcome.
