# -*- coding: utf-8 -*-
"""
select_rounds.py — 영재반 정기고사 회차 편성기

회차당 20문항 = KJMO 13 + KMO 7, 분야(대수·기하·정수·조합)별 정확히 5문항.
원본 대회의 앞번호 문제일수록 앞쪽에 배치(난이도 오름차순), KMO는 앞문제 위주로 선별.
배점: 1~5번 4점 / 6~15번 5점 / 16~20번 6점.

사용법:  python scripts/select_rounds.py [회차수(기본 4)] [시작회차(기본 2)]
결과는 scripts/rounds_plan.json 에 저장한다.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bank import load_all  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ["대수", "기하", "정수", "조합"]
PER_FIELD = 5
N_KJMO, N_KMO = 13, 7


def used_in_round01():
    """round01.tex 해설의 출처 표기에서 이미 쓴 문항을 읽어낸다."""
    txt = (ROOT / "contents" / "midkmo" / "round01.tex").read_text(encoding="utf-8")
    used = set()
    for m in re.finditer(r"(\d{4})년 한국주니어수학올림피아드\(KJMO\) (\d+)번", txt):
        used.add(("KJMO", int(m.group(1)), int(m.group(2))))
    for m in re.finditer(r"(\d{4})년 제\d+회 KMO 중등부 1차 (\d+)번", txt):
        used.add(("KMO", int(m.group(1)), int(m.group(2))))
    return used


def key_of(p):
    return (p["kind"], p["year"], p["number"])


def usable(p):
    """답이 0~999 정수인 문항만 쓴다 (영재반 정기고사 규칙)."""
    a = p["answer"].strip().strip("$").strip()
    if not re.fullmatch(r"\d{1,3}", a):
        return False
    return bool(p["body"]) and bool(p["solution"]) and p["field"] in FIELDS


def plan(n_rounds: int, start: int):
    problems = [p for p in load_all() if usable(p)]
    used = used_in_round01()
    pool = [p for p in problems if key_of(p) not in used]

    kjmo = [p for p in pool if p["kind"] == "KJMO"]
    kmo = [p for p in pool if p["kind"] == "KMO"]

    # KJMO: 분야별로 원본 번호 오름차순 (앞문제 우선 소진)
    kjmo_by_field = {f: sorted([p for p in kjmo if p["field"] == f],
                               key=lambda p: (p["number"], p["year"])) for f in FIELDS}
    # KMO: 앞문제 위주 — 원본 번호가 작은 것부터, 같은 번호면 최신 연도부터
    kmo_by_field = {f: sorted([p for p in kmo if p["field"] == f],
                              key=lambda p: (p["number"], -p["year"])) for f in FIELDS}

    avail = {f: len(kjmo_by_field[f]) for f in FIELDS}
    total_kjmo_needed = N_KJMO * n_rounds

    # 분야별 KJMO 총 배정량: 각 분야 최대 5*n_rounds, 재고 내에서 골고루
    quota = {f: min(avail[f], PER_FIELD * n_rounds) for f in FIELDS}
    if sum(quota.values()) < total_kjmo_needed:
        sys.exit(f"KJMO 재고 부족: 필요 {total_kjmo_needed}, 가능 {sum(quota.values())}")
    # 넉넉한 분야부터 줄여 총합을 맞춘다
    while sum(quota.values()) > total_kjmo_needed:
        f = max(FIELDS, key=lambda f: quota[f])
        quota[f] -= 1

    # 회차별 분야 배정: 각 분야 quota를 회차에 최대한 고르게 나눈다
    per_round = {f: [quota[f] // n_rounds] * n_rounds for f in FIELDS}
    for f in FIELDS:
        for i in range(quota[f] % n_rounds):
            per_round[f][i] += 1

    # 회차별 합이 13이 되도록 조정
    for r in range(n_rounds):
        while sum(per_round[f][r] for f in FIELDS) > N_KJMO:
            f = max(FIELDS, key=lambda f: per_round[f][r])
            per_round[f][r] -= 1
        while sum(per_round[f][r] for f in FIELDS) < N_KJMO:
            cand = [f for f in FIELDS
                    if per_round[f][r] < PER_FIELD
                    and sum(per_round[f]) < avail[f]]
            if not cand:
                sys.exit("회차별 KJMO 배정 실패")
            f = min(cand, key=lambda f: per_round[f][r])
            per_round[f][r] += 1

    rounds = []
    for r in range(n_rounds):
        picked = []
        for f in FIELDS:
            k = per_round[f][r]
            take = kjmo_by_field[f][:k]
            del kjmo_by_field[f][:k]
            picked += take
            m = PER_FIELD - k              # 같은 분야 KMO 보충
            take = kmo_by_field[f][:m]
            del kmo_by_field[f][:m]
            if len(take) < m:
                sys.exit(f"KMO 재고 부족: {f}")
            picked += take
        assert len(picked) == 20, len(picked)

        # 원본 앞번호가 앞으로 (동점이면 KJMO 먼저 — KMO가 더 어렵다)
        picked.sort(key=lambda p: (p["number"], 0 if p["kind"] == "KJMO" else 1, p["year"]))
        for i, p in enumerate(picked, 1):
            p = dict(p)
            p["slot"] = i
            p["exam_points"] = 4 if i <= 5 else (5 if i <= 15 else 6)
            picked[i - 1] = p
        rounds.append({"round": start + r, "problems": picked})
    return rounds


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    start = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    rounds = plan(n, start)
    out = ROOT / "scripts" / "rounds_plan.json"
    out.write_text(json.dumps(rounds, ensure_ascii=False, indent=1), encoding="utf-8")

    for rd in rounds:
        ps = rd["problems"]
        nk = sum(1 for p in ps if p["kind"] == "KJMO")
        fields = {f: sum(1 for p in ps if p["field"] == f) for f in FIELDS}
        print(f"\n=== 제{rd['round']}회 — KJMO {nk} / KMO {20-nk}, 분야 {fields} ===")
        for p in ps:
            print(f"  {p['slot']:2d}. [{p['exam_points']}점] {p['field']} "
                  f"{p['contest']} {p['number']}번  답 {p['answer']}")
    print(f"\n저장: {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
