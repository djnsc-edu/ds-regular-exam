# -*- coding: utf-8 -*-
"""
merge.py — output 폴더의 시험지 PDF 병합

사용법:
  python scripts/merge.py            # 학기별 합본 전부 + 전체 합본
  python scripts/merge.py mid1-2     # 중1-2 합본만
  python scripts/merge.py all        # 전체 합본만 (전 학기를 한 파일로)

결과: output/merged/<학기>-전체.pdf, output/merged/전과정-전체.pdf

양면 인쇄 배려: 낱개 PDF의 쪽수가 홀수면 병합 시 뒤에 빈 페이지를 덧붙여
다음 시험지의 표지가 항상 새 낱장의 앞면에서 시작하게 한다.
"""
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

GRADES = ["mid1-1", "mid1-2", "mid2-1", "mid2-2", "mid3-1", "mid3-2", "midkmo"]

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output"
MERGED = OUT / "merged"


def grade_pdfs(grade: str) -> list[Path]:
    d = OUT / grade
    if not d.is_dir():
        return []
    # 답지(<이름>-답지.pdf)는 split_answers.py 가 따로 떼어 낸 파일이므로 시험지 합본에서 뺀다
    return sorted(p for p in d.glob(f"{grade}-r*.pdf") if not p.stem.endswith("-답지"))


def append_padded(writer: PdfWriter, pdf: Path) -> int:
    """PDF를 병합하고, 쪽수가 홀수면 빈 페이지 1장을 덧붙인다."""
    reader = PdfReader(str(pdf))
    writer.append(reader)
    n = len(reader.pages)
    if n % 2 == 1:
        last = reader.pages[-1].mediabox
        writer.add_blank_page(width=float(last.width), height=float(last.height))
        n += 1
    return n


def merge(files: list[Path], dest: Path) -> None:
    if not files:
        print(f"[건너뜀] {dest.name}: 병합할 PDF가 없습니다.")
        return
    writer = PdfWriter()
    total = sum(append_padded(writer, f) for f in files)
    MERGED.mkdir(parents=True, exist_ok=True)
    with open(dest, "wb") as fh:
        writer.write(fh)
    print(f"[완료] {dest.relative_to(ROOT)} — {len(files)}부, {total}쪽")


def main() -> None:
    target = sys.argv[1].lower() if len(sys.argv) > 1 else ""

    if target and target != "all":
        if target not in GRADES:
            sys.exit(f"알 수 없는 학기키: {target} (가능: {', '.join(GRADES)}, all)")
        merge(grade_pdfs(target), MERGED / f"{target}-전체.pdf")
        return

    all_files: list[Path] = []
    for g in GRADES:
        files = grade_pdfs(g)
        all_files += files
        if not target:  # 인자 없음: 학기별 합본도 만든다
            merge(files, MERGED / f"{g}-전체.pdf")
    merge(all_files, MERGED / "전과정-전체.pdf")


if __name__ == "__main__":
    main()
