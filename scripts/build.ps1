# ==========================================================================
#  build.ps1 — 정기고사 일괄 빌드 (중등 6개 학기 x 3회 = 18부, + midkmo)
#  사용법:
#    scripts\build.ps1                # 중등 6개 학기(18부) 전체 빌드
#    scripts\build.ps1 mid1-2         # 특정 학기 전부
#    scripts\build.ps1 mid1-2 3       # 특정 학기 특정 회차만
#    scripts\build.ps1 midkmo         # 영재반 (있는 회차만 빌드)
#  결과 PDF는 output\<학기>\<학기>-r<회차>.pdf (시험지) 와
#  output\<학기>\<학기>-r<회차>-답지.pdf (정답표·해설) 로 나뉘어 생성된다.
# ==========================================================================
param(
    [string]$Grade = "",
    [int]$Round = 0
)

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$grades = @("mid1-1", "mid1-2", "mid2-1", "mid2-2", "mid3-1", "mid3-2", "high1-1")
$rounds = 1..3
# 학기를 명시하면 회차 수가 다른 트랙(midkmo)도 담도록 1..12 를 훑는다 — 없는 회차는 아래에서 건너뛴다
if ($Grade -ne "") { $grades = @($Grade); $rounds = 1..12 }
if ($Round -gt 0) { $rounds = @($Round) }

$fail = @()
foreach ($g in $grades) {
    $outdir = "output\$g"
    if (-not (Test-Path $outdir)) { New-Item -ItemType Directory -Force $outdir | Out-Null }
    foreach ($r in $rounds) {
        $rr = "{0:d2}" -f $r
        $job = "$g-r$rr"
        if (-not (Test-Path "contents\$g\round$rr.tex")) { continue }  # 없는 회차는 건너뛴다
        Write-Host "==== $job 빌드 중 ====" -ForegroundColor Cyan
        $tex = "\def\ExamGradeKey{$g}\def\ExamRoundDisp{$r}\def\ExamRoundFile{round$rr}\input{exam.tex}"
        xelatex -interaction=nonstopmode -halt-on-error -jobname="$job" -output-directory="$outdir" $tex | Select-Object -Last 2
        if ($LASTEXITCODE -ne 0) {
            Write-Host "!!!! $job 빌드 실패 — $outdir\$job.log 확인" -ForegroundColor Red
            $fail += $job
            continue
        }
        # 답지 분리: $job.pdf → 시험지만, $job-답지.pdf → 정답표·해설
        python scripts\split_answers.py "$outdir\$job.pdf"
        if ($LASTEXITCODE -ne 0) { $fail += "$job(답지 분리)" }
    }
}

if ($fail.Count -gt 0) {
    Write-Host "실패: $($fail -join ', ')" -ForegroundColor Red
    exit 1
} else {
    Write-Host "완료. PDF는 output\<학기>\ 폴더에 있습니다." -ForegroundColor Green
}
