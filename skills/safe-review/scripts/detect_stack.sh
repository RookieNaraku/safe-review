#!/usr/bin/env bash
# detect_stack.sh — 只读技术栈探测脚本，供 /safe_review 第 1 步使用。
# 不修改任何文件，不执行任何写操作。适用于 Unix/Linux/macOS/Codex 容器环境。
#
# 注意：故意不用 `set -e`/`set -o pipefail`。这是一个尽力而为的诊断脚本，
# grep/find 在"没匹配到"时返回非零退出码是正常情况，不应该导致脚本提前中断、
# 漏掉后面的探测段落。

set -u

echo "== Language / Package Manager Markers =="
for f in package.json go.mod Cargo.toml pyproject.toml requirements.txt pom.xml build.gradle *.csproj Gemfile composer.json mix.exs pubspec.yaml; do
  if compgen -G "$f" > /dev/null 2>&1; then
    echo "  found: $f"
  fi
done

echo
echo "== Test Framework Hints (from manifest / config files) =="
if [ -f package.json ] && grep -lE "jest|vitest|mocha|playwright|cypress" package.json > /dev/null 2>&1; then
  echo "  -> JS/TS test framework markers in package.json"
fi
if [ -f pytest.ini ] || [ -f setup.cfg ] || { [ -f pyproject.toml ] && grep -q "pytest" pyproject.toml 2>/dev/null; }; then
  echo "  -> pytest markers found"
fi
find . -maxdepth 3 \( -iname "*Test*.cs" -o -iname "*Tests.csproj" \) 2>/dev/null | head -5
find . -maxdepth 3 -iname "*_test.go" 2>/dev/null | head -5

echo
echo "== Auth / Permission Keyword Scan (source files, top matches only) =="
grep -RIlE "jwt|session|passport|oauth|authorize|authentication|permission|role[_-]?based|casbin" \
  --include="*.ts" --include="*.js" --include="*.py" --include="*.go" --include="*.cs" --include="*.java" \
  . 2>/dev/null | grep -v -E "node_modules|dist|build|vendor|\.git" | head -20
true

echo
echo "== Data Ownership Filter Keyword Scan (owner_id / tenant_id / user_id in queries) =="
grep -RInE "owner_id|tenant_id|organization_id|user_id" \
  --include="*.ts" --include="*.js" --include="*.py" --include="*.go" --include="*.cs" --include="*.java" --include="*.sql" \
  . 2>/dev/null | grep -v -E "node_modules|dist|build|vendor|\.git" | head -20
true

echo
echo "== Current Git Diff Summary =="
if git rev-parse --is-inside-work-tree > /dev/null 2>&1; then
  git diff --stat 2>/dev/null || echo "  (no unstaged diff)"
  echo "  --- staged ---"
  git diff --cached --stat 2>/dev/null || echo "  (no staged diff)"
  echo "  --- changed files (working tree vs HEAD) ---"
  git diff --name-only HEAD 2>/dev/null
else
  echo "  not a git repository"
fi

echo
echo "== Done. This script only reads; make your own judgment calls from here. =="
