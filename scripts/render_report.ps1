# scripts/render_report.ps1
# 在 Windows（中文系統、使用者名稱含中文）用 Quarto 渲染報告。
# 原因：Quarto 1.11.9 的 Lua 濾鏡在預設暫存路徑（C:\Users\<含中文的使用者名稱>\AppData\Local\Temp）
# 會因 CP950 編碼錯誤失敗（recoverEncode: cannot encode character '\65533'）。
# 做法：只對這次渲染的行程把 TEMP/TMP 指到純英文路徑，不更動系統設定。
#
# 輸出：
#   html  -> 單頁連續捲動版（外觀仿 book：左側章節清單、點擊跳章、右側本頁目錄）。
#            先由 scripts\build_single_report.py 把各章合併到 report\single，再渲染；輸出在 report\single\_output\index.html
#   docx、typst（PDF） -> 仍用 report 的 book 專案渲染，格式與先前相同；輸出在 report\_output
#
# 用法（在專案根目錄）：
#   powershell -ExecutionPolicy Bypass -File scripts\render_report.ps1 [-To html|docx|typst|all]
#   不指定 -To 等同 all；all 會依序渲染三種（docx、typst 之間自動加 --no-clean，避免互相清掉）。

param(
    [string]$To = "all"
)

$quarto = "C:\Program Files\Quarto\bin\quarto.exe"
if (!(Test-Path $quarto)) { Write-Host "[render] 找不到 Quarto：$quarto"; exit 1 }

$tmp = "C:\qtmp"
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$env:TEMP = $tmp
$env:TMP = $tmp
$env:PYTHONIOENCODING = "utf-8"

$root = Split-Path $PSScriptRoot -Parent
Push-Location $root
try {
    $rc = 0
    if ($To -eq "html" -or $To -eq "all") {
        python (Join-Path $PSScriptRoot "build_single_report.py")
        if ($LASTEXITCODE -ne 0) { Write-Host "[render] 合併章節失敗"; exit 1 }
        & $quarto render "report\single" --to html
        if ($LASTEXITCODE -ne 0) { $rc = $LASTEXITCODE }
    }
    if ($To -eq "docx" -or $To -eq "all") {
        & $quarto render "report" --to docx --no-clean
        if ($LASTEXITCODE -ne 0) { $rc = $LASTEXITCODE }
    }
    if ($To -eq "typst" -or $To -eq "all") {
        & $quarto render "report" --to typst --no-clean
        if ($LASTEXITCODE -ne 0) { $rc = $LASTEXITCODE }
    }
    exit $rc
} finally { Pop-Location }
