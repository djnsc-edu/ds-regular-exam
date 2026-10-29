# -*- coding: utf-8 -*-
"""배경 로고(워터마크) 이미지를 만든다.

투명도를 PDF의 투명 기능(ExtGState)에 맡기면 뷰어·프린터에 따라 무시될 수 있어서,
흰 바탕에 미리 옅게 합성한 불투명 PNG를 만들어 쓴다. 어디서 열어도 결과가 같다.

사용:
  python scripts/make_watermark.py                 # logo-ca.png → logo-ca-watermark.png, 불투명도 0.3
  python scripts/make_watermark.py 0.15            # 더 연하게
  python scripts/make_watermark.py 0.07 assets/logo-doseong-mark.png assets/logo-doseong-watermark.png
                                                   # 도성학원 마크(글자 없는 로고)로 배치고사·특강용 배경 만들기
결과: 세 번째 인자(없으면 assets/logo-ca-watermark.png)
"""
import os
import sys

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "logo-ca.png")
DST = os.path.join(ROOT, "assets", "logo-ca-watermark.png")

opacity = float(sys.argv[1]) if len(sys.argv) > 1 else 0.3
if len(sys.argv) > 2:
    SRC = os.path.join(ROOT, sys.argv[2])
if len(sys.argv) > 3:
    DST = os.path.join(ROOT, sys.argv[3])
if not 0 < opacity <= 1:
    raise SystemExit("불투명도는 0 초과 1 이하여야 합니다: %r" % opacity)

logo = Image.open(SRC).convert("RGBA")
white = Image.new("RGBA", logo.size, (255, 255, 255, 255))

# 1) 투명 배경을 흰색 위에 얹고  2) 다시 흰색과 섞어 옅게 만든다
flat = Image.alpha_composite(white, logo).convert("RGB")
faded = Image.blend(Image.new("RGB", logo.size, (255, 255, 255)), flat, opacity)
faded.save(DST)

print("작성: %s" % os.path.relpath(DST, ROOT))
print("  원본 %s %s, 불투명도 %.2f (투명도 %.0f%%)" % (os.path.relpath(SRC, ROOT), logo.size, opacity, (1 - opacity) * 100))
