# detect_stack.ps1 — 只读技术栈探测脚本，供 /safe_review 第 1 步使用。
# 不修改任何文件，不执行任何写操作。适用于 Windows PowerShell 5.1+。

Write-Host "== Language / Package Manager Markers ==" -ForegroundColor Cyan
$markers = @("package.json","go.mod","Cargo.toml","pyproject.toml","requirements.txt","pom.xml","build.gradle","Gemfile","composer.json","mix.exs","pubspec.yaml")
foreach ($m in $markers) {
    if (Get-ChildItem -Path . -Filter $m -ErrorAction SilentlyContinue) {
        Write-Host "  found: $m"
    }
}
if (Get-ChildItem -Path . -Filter "*.csproj" -ErrorAction SilentlyContinue) {
    Write-Host "  found: *.csproj"
}

Write-Host ""
Write-Host "== Test Framework Hints ==" -ForegroundColor Cyan
if (Test-Path "package.json") {
    $pkg = Get-Content "package.json" -Raw
    if ($pkg -match "jest|vitest|mocha|playwright|cypress") {
        Write-Host "  -> JS/TS test framework markers in package.json"
    }
}
Get-ChildItem -Path . -Recurse -Include "*Test*.cs","*Tests.csproj" -ErrorAction SilentlyContinue -Depth 3 | Select-Object -First 5 FullName
Get-ChildItem -Path . -Recurse -Include "*_test.go" -ErrorAction SilentlyContinue -Depth 3 | Select-Object -First 5 FullName

Write-Host ""
Write-Host "== Auth / Permission Keyword Scan (top matches only) ==" -ForegroundColor Cyan
$authPattern = "jwt|session|passport|oauth|authorize|authentication|permission|role[_-]?based|casbin"
Get-ChildItem -Path . -Recurse -Include "*.ts","*.js","*.py","*.go","*.cs","*.java" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "node_modules|dist|build|vendor|\.git" } |
    Select-String -Pattern $authPattern -ErrorAction SilentlyContinue |
    Select-Object -First 20 Path, LineNumber

Write-Host ""
Write-Host "== Data Ownership Filter Keyword Scan (owner_id / tenant_id / user_id) ==" -ForegroundColor Cyan
$ownerPattern = "owner_id|tenant_id|organization_id|user_id"
Get-ChildItem -Path . -Recurse -Include "*.ts","*.js","*.py","*.go","*.cs","*.java","*.sql" -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch "node_modules|dist|build|vendor|\.git" } |
    Select-String -Pattern $ownerPattern -ErrorAction SilentlyContinue |
    Select-Object -First 20 Path, LineNumber

Write-Host ""
Write-Host "== Current Git Diff Summary ==" -ForegroundColor Cyan
$isGitRepo = git rev-parse --is-inside-work-tree 2>$null
if ($isGitRepo -eq "true") {
    Write-Host "  --- working tree diff stat ---"
    git diff --stat
    Write-Host "  --- staged diff stat ---"
    git diff --cached --stat
    Write-Host "  --- changed files (working tree vs HEAD) ---"
    git diff --name-only HEAD
} else {
    Write-Host "  not a git repository"
}

Write-Host ""
Write-Host "== Done. This script only reads; make your own judgment calls from here. ==" -ForegroundColor Green
