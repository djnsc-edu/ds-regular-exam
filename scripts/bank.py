# -*- coding: utf-8 -*-
"""
bank.py — KMO문제은행에서 문항을 추출하는 공용 모듈

문제은행 형식:
  \begin{problem}{contest={2022년 한국주니어수학올림피아드}, number=1, points=5}
  <문제 본문>
  \Answer{376}
  \Solution{...}
  \end{problem}

추출 결과(dict): contest, year, kind(KJMO/KMO), number, points, field,
                 body, answer, solution, srcfile
"""
import re
from pathlib import Path

BANK = Path(r"C:\Users\PC\Desktop\workspace\KMO문제은행")
CHAPTERS = BANK / "chapters"

FIELD_BY_DIR = {"기하": "기하", "대수": "대수", "정수": "정수", "조합": "조합"}


def _match_brace(text: str, i: int) -> int:
    """text[i] == '{' 일 때 대응하는 '}'의 인덱스를 돌려준다."""
    assert text[i] == "{"
    depth = 0
    while i < len(text):
        c = text[i]
        if c == "\\":          # 이스케이프된 문자 건너뛰기
            i += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return i
        i += 1
    raise ValueError("unbalanced brace")


def _take_arg(text: str, cmd: str):
    """\cmd{...} 의 인자 내용과 (시작, 끝) 위치를 돌려준다. 없으면 None."""
    m = re.search(re.escape(cmd) + r"\s*\{", text)
    if not m:
        return None
    open_i = m.end() - 1
    close_i = _match_brace(text, open_i)
    return text[open_i + 1:close_i], m.start(), close_i + 1


def _field_of(path: Path, opt: str) -> str:
    parts = path.parts
    for p in parts:
        if p in FIELD_BY_DIR:
            return p
    # 주니어 폴더: 파일명이 2021_기하.tex / 01_대수.tex 꼴
    stem = path.stem
    for f in FIELD_BY_DIR:
        if f in stem:
            return f
    return "?"


def parse_file(path: Path):
    txt = path.read_text(encoding="utf-8", errors="replace")
    out = []
    for m in re.finditer(r"\\begin\{problem\}\s*\{", txt):
        opt_open = m.end() - 1
        opt_close = _match_brace(txt, opt_open)
        opt = txt[opt_open + 1:opt_close]
        end = txt.find(r"\end{problem}", opt_close)
        if end < 0:
            continue
        inner = txt[opt_close + 1:end]

        contest = re.search(r"contest=\{([^{}]*)\}", opt)
        contest = contest.group(1).strip() if contest else "?"
        num = re.search(r"number=(\d+)", opt)
        pts = re.search(r"points=(\d+)", opt)

        ans = _take_arg(inner, r"\Answer")
        sol = _take_arg(inner, r"\Solution")
        body_end = min(x[1] for x in (ans, sol) if x) if (ans or sol) else len(inner)
        body = inner[:body_end]
        # 본문 끝의 여백 지시어 제거
        body = re.sub(r"(\\vspace\*?\{[^}]*\}|\\vfill|\s)+$", "", body).strip()

        year = re.match(r"(\d{4})", contest)
        out.append({
            "contest": contest,
            "year": int(year.group(1)) if year else 0,
            "kind": "KJMO" if "주니어" in contest else "KMO",
            "number": int(num.group(1)) if num else 0,
            "points": int(pts.group(1)) if pts else 0,
            "field": _field_of(path.relative_to(CHAPTERS), opt),
            "body": body,
            "answer": ans[0].strip() if ans else "",
            "solution": sol[0].strip() if sol else "",
            "srcfile": path.relative_to(CHAPTERS).as_posix(),
        })
    return out


def load_all():
    problems = []
    for f in sorted(CHAPTERS.rglob("*.tex")):
        if f.name in ("index.tex", "문제.tex"):
            continue
        problems.extend(parse_file(f))
    return problems


if __name__ == "__main__":
    import sys, collections
    sys.stdout.reconfigure(encoding="utf-8")
    ps = load_all()
    print("총", len(ps), "문항")
    for kind in ("KJMO", "KMO"):
        sub = [p for p in ps if p["kind"] == kind]
        print(f"\n=== {kind} ({len(sub)}) ===")
        for c in sorted({p["contest"] for p in sub}):
            g = [p for p in sub if p["contest"] == c]
            nums = sorted(p["number"] for p in g)
            fields = collections.Counter(p["field"] for p in g)
            print(f"  {c}: {len(g)}문항 번호{nums} {dict(fields)}")
