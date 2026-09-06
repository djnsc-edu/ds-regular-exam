# -*- coding: utf-8 -*-
"""
compile.py — 회차별 컴파일 (jobname 만으로)

exam.tex 이 jobname(<학년키>-r<회차>)을 스스로 해석하므로, 이 스크립트는
출력 폴더를 만들고 알맞은 jobname 으로 xelatex 을 호출해 주기만 한다.

사용법 (프로젝트 루트 또는 아무 데서나):
    python scripts/compile.py mid1-r01              # 한 부
    python scripts/compile.py mid1-r01 high2-r05    # 여러 부
    python scripts/compile.py mid1                  # 중1 12회 전부
    python scripts/compile.py all                   # 72부 전체
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRADES = ["mid1", "mid2", "mid3", "high1", "high2", "high3"]


def build(grade, rnd):
    job = "%s-r%02d" % (grade, rnd)
    outdir = os.path.join(ROOT, "output", grade)
    os.makedirs(outdir, exist_ok=True)
    cmd = ["xelatex", "-interaction=nonstopmode", "-halt-on-error",
           "-jobname=" + job, "-output-directory=" + outdir, "exam.tex"]
    print("==== %s 빌드 중 ====" % job)
    res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    ok = res.returncode == 0
    if ok:
        print("  -> output/%s/%s.pdf" % (grade, job))
    else:
        tail = "\n".join((res.stdout or "").splitlines()[-12:])
        print(tail)
        print("  !! 실패 — output/%s/%s.log 확인" % (grade, job))
    return ok


def targets(args):
    for a in args:
        a = a.strip().lstrip("-")
        if a.startswith("jobname="):          # -jobname=mid1-r01 형태도 허용
            a = a[len("jobname="):]
        if a == "all":
            for g in GRADES:
                for r in range(1, 13):
                    yield g, r
            continue
        if a in GRADES:
            for r in range(1, 13):
                yield a, r
            continue
        m = re.fullmatch(r"(mid[123]|high[123])-r(\d{1,2})", a)
        if m:
            yield m.group(1), int(m.group(2))
        else:
            print("!! 알 수 없는 대상: %r  (예: mid1-r01, mid1, all)" % a)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(0)
    results = [build(g, r) for g, r in targets(args)]
    fail = results.count(False)
    if fail:
        print("실패 %d건" % fail)
        sys.exit(1)
    print("완료 (%d부)" % len(results))


if __name__ == "__main__":
    main()
