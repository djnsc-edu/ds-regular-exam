# -*- coding: utf-8 -*-
"""
split_answers.py — 시험지 PDF에서 답지(정답표·해설)를 떼어 내 별도 파일로 만든다.

사용법:
  python scripts/split_answers.py output/high1-1/high1-1-r02.pdf   # 파일 하나
  python scripts/split_answers.py output/high1-1                    # 폴더 안 PDF 전부
  python scripts/split_answers.py                                   # output 아래 전부

결과 (같은 폴더):
  <이름>.pdf       → 시험지만 (표지 ~ 「시험지 끝」 면)
  <이름>-답지.pdf  → 「정답 및 해설」 면부터 끝까지

「정답 및 해설」 표제가 없는 PDF(이미 분리했거나 해설이 없는 것)는 건너뛴다.
시험지 끝의 빈 면(해설을 앞면에서 시작시키려던 양면 인쇄용 여백)은 시험지 쪽에서 뺀다.
"""
import io
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
MARK = "정답및해설"
SUFFIX = "-답지"


def page_text(page) -> str:
    try:
        return "".join((page.extract_text() or "").split())
    except Exception:
        return ""


def split(pdf: Path) -> str:
    if pdf.stem.endswith(SUFFIX):
        return "skip"
    reader = PdfReader(io.BytesIO(pdf.read_bytes()))  # 원본을 덮어쓰므로 메모리로 읽는다
    texts = [page_text(p) for p in reader.pages]
    # 표지(1쪽)는 건너뛰고 「정답 및 해설」 표제가 처음 나오는 면
    start = next((i for i in range(1, len(texts)) if MARK in texts[i]), None)
    if start is None:
        return "none"
    end = start
    while end > 1 and not texts[end - 1]:  # 시험지 끝의 빈 면 제거
        end -= 1

    exam, ans = PdfWriter(), PdfWriter()
    for i in range(end):
        exam.add_page(reader.pages[i])
    for i in range(start, len(reader.pages)):
        ans.add_page(reader.pages[i])

    ans_path = pdf.with_name(pdf.stem + SUFFIX + ".pdf")
    tmp = pdf.with_name(pdf.stem + ".split-tmp.pdf")
    with open(ans_path, "wb") as f:
        ans.write(f)
    with open(tmp, "wb") as f:
        exam.write(f)
    tmp.replace(pdf)
    return f"시험지 {end}쪽 / 답지 {len(reader.pages) - start}쪽"


def targets(args):
    if not args:
        args = [str(ROOT / "output")]
    for a in args:
        p = Path(a)
        if p.is_dir():
            yield from sorted(q for q in p.rglob("*.pdf")
                              if "merged" not in q.parts and not q.stem.endswith(SUFFIX))
        elif p.suffix.lower() == ".pdf":
            yield p


def main():
    bad = 0
    for pdf in targets(sys.argv[1:]):
        try:
            r = split(pdf)
        except Exception as e:  # 열려 있는 PDF 등
            r = f"실패: {e}"
            bad += 1
        if r not in ("skip",):
            print(f"{pdf.name}: {r}")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
