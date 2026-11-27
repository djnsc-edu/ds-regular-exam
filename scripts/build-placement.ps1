# ==========================================================================
#  build-placement.ps1 — 도성 배치고사 과정별 시험지 빌드 (초등 + 중1-1 ~ 중3-2, 7부)
#  사용법:
#    scripts\build-placement.ps1            # 일곱 과정 전부 (초등 + 중1-1 ~ 중3-2)
#    scripts\build-placement.ps1 중2-1      # 한 과정만
#  결과 PDF는 output\placement\배치고사-<과정>.pdf (시험지) 와 배치고사-<과정>-답지.pdf 로 나뉘어 생성된다.
#  (-output-directory 에 한글 경로를 주면 xelatex 이 putenv 에서 죽으므로 폴더명은 영문으로 둔다)
# ==========================================================================
param(
    [string]$Course = ""
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$courses = @("초등", "중1-1", "중1-2", "중2-1", "중2-2", "중3-1", "중3-2")
if ($Course -ne "") { $courses = @($Course) }

$outdir = "output\placement"
if (-not (Test-Path $outdir)) { New-Item -ItemType Directory -Force $outdir | Out-Null }

$fail = @()
foreach ($c in $courses) {
    $job = "배치고사-$c"
    if (-not (Test-Path "$job.tex")) { Write-Host "!!!! $job.tex 없음" -ForegroundColor Red; $fail += $job; continue }
    Write-Host "==== $job 빌드 중 ====" -ForegroundColor Cyan
    xelatex -interaction=nonstopmode -halt-on-error -output-directory="$outdir" "$job.tex" | Select-Object -Last 2
    if ($LASTEXITCODE -ne 0) {
        Write-Host "!!!! $job 빌드 실패 — $outdir\$job.log 확인" -ForegroundColor Red
        $fail += $job
        continue
    }
    # 답지 분리: $job.pdf → 시험지만, $job-답지.pdf → 정답표·해설
    python scripts\split_answers.py "$outdir\$job.pdf"
    if ($LASTEXITCODE -ne 0) { $fail += "$job(답지 분리)" }
}

if ($fail.Count -gt 0) {
    Write-Host "실패: $($fail -join ', ')" -ForegroundColor Red
    exit 1
} else {
    Write-Host "완료. PDF는 $outdir\ 폴더에 있습니다." -ForegroundColor Green
}
