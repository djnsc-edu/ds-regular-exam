# ==========================================================================
#  merge.ps1 — 학년별 12회분 PDF를 하나로 병합
#  사용법:
#    scripts\merge.ps1           # 6개 학년 전부 → output\merged\<학년>-all.pdf
#    scripts\merge.ps1 mid1      # 특정 학년만
#  Ghostscript(rungs, TeX Live 동봉)를 사용한다.
# ==========================================================================
param([string]$Grade = "")

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$grades = @("mid1", "mid2", "mid3", "high1", "high2", "high3")
if ($Grade -ne "") { $grades = @($Grade) }

$outdir = "output\merged"
if (-not (Test-Path $outdir)) { New-Item -ItemType Directory -Force $outdir | Out-Null }

foreach ($g in $grades) {
    $parts = Get-ChildItem "output\$g" -Filter "$g-r*.pdf" | Sort-Object Name | ForEach-Object { $_.FullName }
    if ($parts.Count -eq 0) {
        Write-Host "!!!! $g : 병합할 PDF가 없습니다" -ForegroundColor Red
        continue
    }
    $out = Join-Path $outdir "$g-all.pdf"
    Write-Host "==== $g : $($parts.Count)부 병합 → $out ====" -ForegroundColor Cyan
    rungs -dBATCH -dNOPAUSE -q -sDEVICE=pdfwrite -dPDFSETTINGS=/prepress -sOutputFile="$out" @parts
    if ($LASTEXITCODE -ne 0) {
        Write-Host "!!!! $g 병합 실패" -ForegroundColor Red
    }
}

Write-Host "완료. 병합본은 output\merged\ 에 있습니다." -ForegroundColor Green
