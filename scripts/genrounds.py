# -*- coding: utf-8 -*-
"""
genrounds.py — rounds_plan.json 을 midkmo 회차 .tex 로 변환

문제은행(KMO문제은행) 형식을 모의고사(mogosa.sty) 형식으로 바꿔 쓴다.
  contents/midkmo/roundNN.tex        문제 + 정답표 + 해설
  contents/midkmo/roundNN-meta.tex   회차 설정(시험 시간·유의사항)
  exam-midkmo-rNN.tex                단독 컴파일용 래퍼

사용법:  python scripts/genrounds.py
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
PLAN = ROOT / "scripts" / "rounds_plan.json"
DEST = ROOT / "contents" / "midkmo"

META = """% midkmo 제{r}회 회차 설정 — 영재반 정기고사 (20문항 · 120분 · 100점 만점)
% 배점(난이도): 1~5번 4점(기본) / 6~15번 5점(표준) / 16~20번 6점(발전)
\\examtime{{120분}}
\\examnotice{{%
  ○ 문제지의 해당란에 성명과 수험 번호를 정확히 쓰시오.\\par
  ○ 본 시험은 도전과성취 학원의 영재반 정기고사입니다.\\par
  ○ 모든 문항은 단답형 주관식이며, 답은 $0$ 이상 $999$ 이하의 정수입니다. 답을 각 문항의 답란에 쓰시오.\\par
  ○ 구한 값이 $1000$ 이상이면 그 값을 $1000$으로 나눈 나머지를 답으로 쓰시오.\\par
  ○ 배점은 난이도에 따라 문항당 4점(1$\\sim$5번), 5점(6$\\sim$15번), 6점(16$\\sim$20번)이며, 100점 만점입니다.\\par
  ○ 계산은 문제지의 여백을 활용하시오. 시험 시간은 120분입니다.}}
"""

WRAPPER = """% exam-midkmo-r{rr}.tex — 이 파일을 직접 컴파일하면 영재반 정기고사 제{r}회 한 부가 나온다 (XeLaTeX)
\\def\\ExamGradeKey{{midkmo}}
\\def\\ExamRoundDisp{{{r}}}
\\def\\ExamRoundFile{{round{rr}}}
\\input{{exam.tex}}
"""


def source_label(p) -> str:
    """해설에 넣을 출처 문구 (문제은행 라이선스상 출처 명기)."""
    c = p["contest"]
    if p["kind"] == "KJMO":
        m = re.match(r"(.*한국주니어수학올림피아드)(.*)$", c)
        head, tail = (m.group(1), m.group(2).strip()) if m else (c, "")
        c = f"{head}(KJMO)" + (f" {tail}" if tail else "")
    return f"{c} {p['number']}번 ({p['field']})"


def clean_solution(sol: str):
    """정답 {N} → 정답 $N$. 문제은행 해설 앞머리의 '출제의도'는 따로 떼어낸다."""
    sol = re.sub(r"정답\s*\{\s*([^{}]*?)\s*\}", lambda m: f"정답 ${m.group(1)}$", sol)
    intent = ""
    m = re.match(r"\s*\\textbf\{출제의도:?\}\s*(.*?)(?:\\par|\\\\)\s*", sol, re.S)
    if m:
        intent = m.group(1).strip()
        sol = sol[m.end():]
    sol = re.sub(r"\n{3,}", "\n\n", sol).strip()
    return sol, intent


def render_problem(p) -> str:
    ans = p["answer"].strip().strip("$")
    sol, intent = clean_solution(p["solution"])
    src = source_label(p)
    intent_line = f"\\textbf{{출제의도 : }} {intent}\\par\n" if intent else ""
    return (
        f"% {p['slot']}번 [{p['exam_points']}점] — {p['field']} "
        f"({p['contest']} {p['number']}번)\n"
        "\\begin{problem}{}\n"
        f"{p['body']}\n"
        f"\\probpoints{{{p['exam_points']}}}\n"
        "\\vfill\n"
        "\\answerline\n"
        f"\\Answer{{${ans}$}}\n"
        "\\Solution{%\n"
        f"\\textbf{{출처 : }} {src}\\par\n"
        + intent_line +
        f"\\textbf{{정답풀이 : }} {sol}\n"
        "}\n"
        "\\end{problem}\n"
    )


def answer_table(ps) -> str:
    def row(name, vals):
        return "    " + name + " & " + " & ".join(vals) + r" \\ \hline"

    first, second = ps[:10], ps[10:]
    lines = [
        r"\begin{center}{\large\bfseries 정답표}\end{center}",
        r"\begin{center}",
        r"  \footnotesize",
        r"  \renewcommand{\arraystretch}{1.6}%",
        r"  \setlength{\tabcolsep}{3.5pt}%",
        r"  \begin{tabular}{|c||c|c|c|c|c|c|c|c|c|c|}",
        r"    \hline",
        row("문항", [str(p["slot"]) for p in first]),
        row("배점", [str(p["exam_points"]) for p in first]),
        row("정답", [f'${p["answer"].strip().strip("$")}$' for p in first]).replace(
            r"\\ \hline", r"\\ \hline\hline"),
        row("문항", [str(p["slot"]) for p in second]),
        row("배점", [str(p["exam_points"]) for p in second]),
        row("정답", [f'${p["answer"].strip().strip("$")}$' for p in second]),
        r"  \end{tabular}",
        r"\end{center}",
    ]
    return "\n".join(lines)


def render_round(rd) -> str:
    r = rd["round"]
    ps = rd["problems"]
    nk = sum(1 for p in ps if p["kind"] == "KJMO")
    fields = {f: sum(1 for p in ps if p["field"] == f) for f in ("대수", "기하", "정수", "조합")}
    head = (
        "% " + "=" * 70 + "\n"
        f"%  contents/midkmo/round{r:02d}.tex — 영재반 정기고사 제{r}회\n"
        "%  (scripts/genrounds.py 자동 생성 — 직접 고치면 다음 생성 때 덮어쓰인다)\n"
        f"%  문제 출처: workspace\\KMO문제은행 — KJMO {nk}문항 + KMO 중등부 1차 {20-nk}문항\n"
        "%  20문항 · 120분 · 100점 만점, 원본 대회의 앞번호 문제일수록 앞에 배치\n"
        "%  배점: 1~5번 4점 / 6~15번 5점 / 16~20번 6점\n"
        f"%  분야 구성: 대수 {fields['대수']} · 기하 {fields['기하']} · 정수 {fields['정수']} · 조합 {fields['조합']}\n"
        "% " + "=" * 70 + "\n"
    )
    body = "\n".join(render_problem(p) for p in ps)
    tail = (
        "\n% ---------------- 정답 및 해설 ----------------\n"
        "\\answersheetheader\n"
        + answer_table(ps) + "\n"
        "\\bigskip\n"
        "\\PrintSolutions\n"
    )
    return head + "\n" + body + tail


def check(rd) -> list:
    """해설의 최종 정답과 \\Answer 값이 일치하는지 검사."""
    bad = []
    for p in rd["problems"]:
        ans = p["answer"].strip().strip("$")
        m = re.findall(r"정답\s*\{?\s*\$?([0-9]+)\$?\s*\}?", p["solution"])
        if m and m[-1] != ans:
            bad.append(f"제{rd['round']}회 {p['slot']}번 ({p['contest']} {p['number']}번): "
                       f"Answer={ans} vs 해설={m[-1]}")
    return bad


def main():
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    problems_seen = {}
    issues = []
    for rd in plan:
        r = rd["round"]
        rr = f"{r:02d}"
        (DEST / f"round{rr}.tex").write_text(render_round(rd), encoding="utf-8")
        (DEST / f"round{rr}-meta.tex").write_text(META.format(r=r), encoding="utf-8")
        (ROOT / f"exam-midkmo-r{rr}.tex").write_text(WRAPPER.format(r=r, rr=rr), encoding="utf-8")
        issues += check(rd)
        for p in rd["problems"]:
            k = (p["contest"], p["number"])
            if k in problems_seen:
                issues.append(f"중복 사용: {k} (제{problems_seen[k]}회, 제{r}회)")
            problems_seen[k] = r
        print(f"[생성] contents/midkmo/round{rr}.tex (+meta, exam-midkmo-r{rr}.tex)")

    if issues:
        print("\n!!! 확인 필요")
        for i in issues:
            print("   ", i)
    else:
        print("\n정답 대조·중복 검사 이상 없음.")


if __name__ == "__main__":
    main()
