# 测试框架与运行命令速查表

用于 `/safe_review` 第 5/6 步。原则：**优先复用项目已有测试框架**，不要引入新框架增加维护成本；没有测试框架时才推荐最小可用方案。

## 按语言/生态查找

| 语言/生态 | 常见测试框架 | 常用运行命令 | 备注 |
|---|---|---|---|
| JavaScript/TypeScript（前端/Node） | Jest、Vitest | `npm test`、`npx jest`、`npx vitest run` | 接口/E2E 常配 Playwright / Cypress，命令通常是 `npx playwright test` / `npx cypress run` |
| Python | Pytest、unittest | `pytest`、`pytest -k <关键字>`、`python -m unittest` | 安全回归可单独建 `tests/security/` 目录，`pytest tests/security` |
| Java | JUnit、TestNG | `mvn test`、`gradle test` | 接口测试可用 REST Assured，命令仍走 `mvn test` |
| C#/.NET | xUnit、NUnit、MSTest | `dotnet test` | 参考本机既有 [csharp-testing skill] 的约定（xUnit + FluentAssertions 为主流） |
| Go | 内建 `testing` | `go test ./...`、`go test -run TestXxx ./...` | 表驱动测试是惯用写法 |
| PHP | PHPUnit | `vendor/bin/phpunit` | |
| 接口层通用 | Postman/Newman | `newman run <collection>.json` | 适合无内部测试框架、只想验证接口契约的场景 |

## 没有测试框架时的最小可用方案

- Node/TS 项目：引入 Vitest（配置成本最低）
- Python 项目：直接用标准库 `unittest` 起步，无需额外依赖
- 纯接口场景（不方便动代码）：用 Postman/Newman 或简单的 curl/http 脚本 + 断言库

## 建议加入 CI/CD 的测试命令写法

在报告"自动回归网"段落里，给出可以直接粘贴进 CI 配置的命令，例如：

```yaml
# 示例：GitHub Actions 片段
- name: Run security regression tests
  run: npm run test:security

- name: Run full test suite
  run: npm test
```

对 P0/P1 功能的测试，建议标注为**合并/上线前的阻断条件**（required check），而不是仅供参考的可选步骤。

## 无法运行测试时怎么办

如果当前环境不能执行测试（缺依赖、缺数据库、无网络等），不要假装跑过了，应在报告里明确说明：
1. 为什么无法运行（缺什么条件）
2. 用户在自己环境里应该执行的具体命令
3. 这部分标记为"需要人工确认"
