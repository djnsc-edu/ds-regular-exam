# 정기고사 — 중학 수학 시험지 제작 프로젝트

**중학교 전 과정(중1-1 ~ 중3-2)을 1년 6개월에 끝내는 커리큘럼**의 시험지 **「의대반 정기고사」**
(6개 학기 × 학기당 3회 = 18부)와 KMO 대비 **「영재반 정기고사」**(midkmo)를 XeLaTeX로 조판하는 프로젝트입니다.

- **전 문항 단답형 주관식, 시험당 30문항** — 배점 1~3번 2점 · 4~17번 3점 · 18~30번 4점 (총 100점), 시험 시간 80분
- **학기당 3회** — 한 학기 진도를 3번의 정기고사로 나누어 점검합니다
- **문제 형식은 [실전N제](../실전N제) 포맷** — `problem` 환경 + 출처 태그 + `[배점]` + 풀이 여백 + `\Answer` + `\Solution`(출제의도/정답풀이/정답)
- **시험지에는 번호 옆에 문제 내용만** — `problem`의 출처 태그(범위·난이도)는 시험지에 인쇄되지 않고 해설의 「출처 : 」 줄로만 나온다
- 폰트·원문자·빌드 관례는 [KMO문제은행](../KMO문제은행)을 따릅니다 (Pretendard, pifont, `scripts/build.ps1`)

## 학기 구성 (1년 6개월 = 6학기 × 3회)

| 학기 키 | 대상 | 회차 |
|---|---|---|
| `mid1-1` | 중학교 1학년 1학기 | 제1~3회 |
| `mid1-2` | 중학교 1학년 2학기 | 제1~3회 |
| `mid2-1` | 중학교 2학년 1학기 | 제1~3회 |
| `mid2-2` | 중학교 2학년 2학기 | 제1~3회 |
| `mid3-1` | 중학교 3학년 1학기 | 제1~3회 |
| `mid3-2` | 중학교 3학년 2학기 | 제1~3회 |
| `high1-1` | 고등학교 1학년 1학기 (공통수학1) | 제1회 (40문항 · 100분) |
| `midkmo` | KMO 대비 영재반 | 제1~6회 (20문항 · 120분) |

### 채워진 회차 (2026-09 기준)

| 회차 | 문항 | 비고 |
|---|---|---|
| `mid1-1` 제1회 | 19 | 기존 의대반 정기고사 제1회를 그대로 가져온 회차 |
| `mid1-2` 제1~3회 | 각 30 | 「에이급수학 중등 1-하」 원문 문항 (I. 기본 도형 / II. 작도와 합동) |
| `midkmo` 제1~5회 | 각 20 | KJMO·KMO 중등부 1차 기출을 분야별(대수·기하·정수·조합 각 5)로 재구성 |
| `high1-1` 제1회 | 40 | 「기본정석 공통수학1」 1~15장 연습문제에서 장마다 2~3문항을 난이도순 배열, 1~10번 2점 · 11~30번 2.5점 · 31~40번 3점 (해설 직접 작성) |
| `midkmo` 제6회 | 20 | 2026년 제40회 KMO 중등부 1차 유형 가 전 문항 (원본 순서 그대로) |

나머지 회차는 빈 틀입니다 — 문항은 `contents/<학기키>/roundNN.tex` 의 「문제」 구역에 채웁니다.
이전의 학년별(mid1~high3) 12회분 자동 생성 시험지는 `_archive/` 로 옮겨 두었습니다.

```
exam.tex             → 공통 드라이버 (학기·회차를 주입받아 1부를 조판)
mogosa.sty           → 스타일 + 문답 시스템(problem/\Answer/\Solution, 정답표·해설 자동 수집)
contents/
  mid1-1/ … mid3-2/  → 학기별 회차 파일 round01.tex ~ round03.tex (실전N제 포맷)
  midkmo/            → 영재반 회차 파일 round01.tex ~ round06.tex
    roundNN-meta.tex → 회차별 설정(시험 시간·유의사항) 재정의, 있으면 exam.tex 가 읽는다
    sources/         → 직접 만든 문제 소스 보관 폴더 (세트당 한 .tex)
  placement/         → 배치고사 문항 파일 elem.tex(초등 20문항), mid1-1.tex ~ mid3-2.tex
    sources/         → 배치고사 교과 문항 (한 문제당 한 .tex, <과정>-NN.tex)
    figs/            → 중1-2 과정 KMA 문항의 그림
exam-<학기>-r<NN>.tex → 회차 하나를 단독 컴파일하는 래퍼
특강-<이름>.tex       → 학기·회차에 매이지 않는 단발 특강 교재 (시험지가 아니므로 자체 드라이버)
배치고사-<과정>.tex   → 과정별(초등, 중1-1 ~ 중3-2) 배치고사 시험지 래퍼 (자체 드라이버, 문항은 contents/placement/)
preamble/fonts/      → Pretendard 폰트 (SIL OFL 1.1)
assets/              → 표지·배경 로고 이미지
scripts/
  build.ps1          → 일괄 빌드 스크립트
  build-placement.ps1 → 배치고사 7부 빌드 (초등 + 중1-1 ~ 중3-2)
  merge.py           → 학기별·전과정 합본 PDF 생성
  genrounds.py       → midkmo 회차 생성기 (KMO문제은행에서 뽑아 조판)
output/              → 빌드 결과 PDF (git 에는 올리지 않음, .gitignore)
  mid1-1/ … mid3-2/    학기별 폴더, <학기>-r<회차>.pdf
  merged/              합본 PDF
  placement/           배치고사-<과정>.pdf
_archive/            → 폐기한 학년별(mid1~high3) 회차·래퍼 보관
```

## 빌드

```powershell
scripts\build.ps1                # 중등 6개 학기 18부 전부
scripts\build.ps1 mid1-2         # 중1-2 3회 전부
scripts\build.ps1 mid1-2 3       # 중1-2 제3회만
scripts\build.ps1 midkmo         # 영재반 (있는 회차만)
scripts\build.ps1 midkmo 6       # 영재반 제6회만
python scripts\merge.py          # 학기별 합본 + 전과정 합본
```

`build.bat` 을 더블클릭해도 같은 스크립트가 돌아갑니다. 결과 PDF 는 `output/<학기>/<학기>-r<회차>.pdf`
로 나오며, `output/` 은 커밋 대상이 아니므로 클론한 뒤에는 위 명령으로 직접 빌드하세요.
XeLaTeX(TeX Live / MiKTeX)과 Python 3 이 필요합니다.

## 특강 교재

학기·회차에 매이지 않는 단발 자료는 루트의 `특강-<이름>.tex` 로 두고 **자체 드라이버**로 컴파일합니다.
`exam.tex` 는 학기 키와 회차를 요구하는 데다 시험지 규격(시험 시간 상자·성명/수험 번호 칸·유의사항·
「시험지 끝」 면)을 강제하므로, **시험지가 아닌 교재는 exam.tex 를 쓰지 않습니다.**
표지·머리글·해설 표제를 특강 파일 안에서 직접 만들고, 문항 조판(`problem`/`\Answer`/`\Solution`)과
배경 로고만 `mogosa.sty` 를 그대로 씁니다.

| 파일 | 내용 | 문항 |
|---|---|---|
| `특강-성대경시-1회.tex` | 「영재반 성대경시 특강 1회」 — 성대경시 초등부 기출 9 + KMO·KJMO 기출 10, 5개 유형 | 19 |

교재에는 **배점을 넣지 않습니다.** 시험지가 아니므로 문항에 `\probpoints` 를 쓰지 않고,
난이도는 `problem` 첫 인자 끝의 `(기본)/(표준)/(발전)` 으로만 두어 해설에만 나오게 합니다.

```powershell
xelatex -interaction=nonstopmode -output-directory=output\special 특강-성대경시-1회.tex
```

`-output-directory` 에 한글 경로를 주면 xelatex 이 `putenv` 에서 죽으므로 `output\special` 처럼
ASCII 경로를 씁니다. 문항 소스는 `contents/midkmo/sources/` 에 있고, 그대로 `midkmo` 회차에
`\input` 해 쓸 수도 있습니다.

로고는 도성학원 CI 를 씁니다 — `assets/logo-doseong.png`(표지, 마크 + 「도성학원」 글자),
`assets/logo-doseong-watermark.png`(문제 면 배경). 배경은 글자 없이 **마크만** 넣습니다:
`assets/logo-doseong-mark.png`(표지 로고에서 글자를 잘라 낸 것)를
`python scripts\make_watermark.py 0.07 assets/logo-doseong-mark.png assets/logo-doseong-watermark.png`
로 옅게(불투명도 0.07) 만든 파일입니다. 정기고사 쪽은 기존 `assets/logo-ca*.png` 를 그대로 씁니다.

## 배치고사 (초등 1부 + 중등 과정별 6부)

신입생 반 편성용 **「도성 배치고사」** 입니다. 초등학생은 초등 과정을, 중학생은 어느 학기 진도까지 나갔는지에 따라
여섯 과정 중 하나를 치릅니다. 전 문항 단답형이며 답은 모두 수입니다.

| 과정 | 래퍼 | 문항 파일 | 문항 · 시간 | 대상 |
|---|---|---|---|---|
| 초등 | `배치고사-초등.tex` | `contents/placement/elem.tex` | **20문항 · 80분** | 초등학생 (초4 ~ 초6 · 예비 중1) |
| 중1-1 | `배치고사-중1-1.tex` | `contents/placement/mid1-1.tex` | 10문항 · 60분 | 중1-1 진도까지 나간 학생 |
| 중1-2 | `배치고사-중1-2.tex` | `contents/placement/mid1-2.tex` | **20문항 · 80분** | 중1-2 진도까지 나간 학생 |
| 중2-1 | `배치고사-중2-1.tex` | `contents/placement/mid2-1.tex` | 10문항 · 60분 | 중2-1 진도까지 나간 학생 |
| 중2-2 | `배치고사-중2-2.tex` | `contents/placement/mid2-2.tex` | 10문항 · 60분 | 중2-2 진도까지 나간 학생 |
| 중3-1 | `배치고사-중3-1.tex` | `contents/placement/mid3-1.tex` | 10문항 · 60분 | 중3-1 진도까지 나간 학생 |
| 중3-2 | `배치고사-중3-2.tex` | `contents/placement/mid3-2.tex` | 10문항 · 60분 | 중학교 전 과정을 마친 학생 |

**10문항 과정**(중1-1 · 중2-1 ~ 중3-2)은 100점 만점에 1~3번 8점 · 4~8번 10점 · 9~10번 13점이고 구성이 같습니다 —
**1~3번 교과 범위 자체 출제** → **4~5번 사고력**(성대경시 초등부·KJMO) → **6~8번 KJMO·KMO** → **9~10번 KMO 중등부 1차**.
교과 문항은 `contents/placement/sources/<과정>-NN.tex` 에 한 문제당 한 파일로 두고 문항 파일에서 `\input` 하며,
4~10번은 `contents/midkmo/` 회차 파일의 블록을 그대로 복사해 배점만 바꾼 것입니다(어느 회차의 몇 번인지는
문항 파일 머리 주석에, 출처는 해설 첫 줄에 있습니다). 기출은 **해당 과정까지의 교과 지식만으로 풀리는 문항**을 골랐습니다.

**중1-2 과정은 20문항**이며 초등 KMA 에서 KMO 까지 계단식으로 올라갑니다 —
**1~4번 2025 KMA 한국수학학력평가(하반기) 초5 기출**(각 3점, 원본 25·26·27·30번)
→ **5~9번 KMA 초6 기출**(각 4점, 원본 20·22·26·29·30번) → **10~15번 KMA 중1 기출**(각 5점, 원본 14·19·21·22·28·30번)
→ **16~17번 성대경시 초등부**(각 6점) → **18~19번 2025 KJMO**(각 8점) → **20번 KMO 중등부 1차 소문제형**(10점 = 3+3+4).
KMA 문항은 원본 PDF에 그림만 있어 중1 문항의 그림은 300dpi 로 캡처해 `contents/placement/figs/kma-NN.png` 에 두었고,
초5·초6 문항은 그림 없는 것만 골랐습니다. 문제 글은 옮겨 적고 해설은 직접 썼으며, 원문의 ㉠㉡·☆△□ 기호는 폰트에 없어
$a$, $b$, $A$, $B$ … 로 바꿔 실었습니다.

**초등 과정은 20문항**이며 2025 KMA 한국수학학력평가(하반기) 초4·초5·초6 기출만으로 계단식 구성입니다 —
**1~6번 초4 기출**(각 3점, 원본 17·24·21·27·28·26번) → **7~12번 초5 기출**(각 5점, 원본 14·20·24·21·22·29번)
→ **13~16번 초6 기출**(각 6점, 원본 14·18·23·19번) → **17~20번 초6 기출**(각 7점, 원본 25·21·24·27번).
그림은 캡처 대신 TikZ 로 다시 그렸고, 중1-2 과정에 이미 실린 초5·초6 문항은 피했습니다. 해설은 초등 교과 용어(□, 비례배분, 평균)로 썼습니다.

```powershell
scripts\build-placement.ps1          # 일곱 과정 전부 → output\placement\배치고사-<과정>.pdf
scripts\build-placement.ps1 초등     # 초등 과정만
scripts\build-placement.ps1 중2-1    # 한 과정만
```

특강 교재와 같은 이유로 `exam.tex` 는 쓰지 않고, 래퍼가 `mogosa.sty` 의 시험지 규격(표지·시험 시간
상자·성명/수험 번호 칸·유의사항·「시험지 끝」 면)만 가져다 씁니다. 표지에는 「수학 영역 (중2-1 과정)」처럼
과정이 찍히고(`\examgrade`), 로고는 특강과 같은 도성학원 CI(배경은 글자 없는 마크만)입니다.

## 문제 소스 형식 (실전N제 포맷)

`contents/<학기>/round<NN>.tex` 의 각 문항은 다음 형식입니다. 직접 문제를 추가할 때도 이 형식을 따르세요.

```latex
\begin{problem}{<중1 \textperiodcentered\ 소인수분해> (기본)}
$60$의 모든 소인수의 합은? \hfill \textbf{[2점]}
\vspace{4em}
\answerline
\Answer{$10$}
\Solution{%
\textbf{출제의도 : } 자연수를 소인수분해할 수 있는가?\par
\textbf{정답풀이 : } $60=2^2\times3\times5$이므로 소인수의 합은 $10$.\par
\begin{flushright}정답 $10$\end{flushright}
}
\end{problem}
```

`problem`의 인자(출처·범위·난이도)는 **시험지에 인쇄되지 않습니다.** 시험지에는 번호 옆에
문제 내용이 바로 오고, 이 인자는 해설의 맨 윗줄에 `출처 : <중1 · 소인수분해> (기본)` 형태로
자동 출력됩니다. 인자를 `{}`로 비우면 출처 줄이 생기지 않으므로, 직접 쓴 문제처럼 출처 문구를
손으로 적고 싶으면 `\Solution` 안에 `\textbf{출처 : } …\par`(또는 `\textbf{범위 : } …\par`)를
직접 넣으면 됩니다 (midkmo·mid1 제1회가 이 방식).

`\Answer`·`\Solution` 이 자동 수집되어 시험지 끝의 정답표(`\PrintAnswerKey`)와 해설(`\PrintSolutions`)에 출력됩니다.

**직접 만든 문제는 `contents/<학기>/sources/` 에 한 문제당 한 파일로 보관**하세요
(`_example.tex` 참고). 회차에 넣을 때는 해당 `roundNN.tex`의 multicols 안에
`\input{contents/<학기>/sources/파일명}` 한 줄을 추가하면 되고, 자세한 방법은 각
`sources/README.md`에 있습니다.

## 회차 채우기

각 `contents/<학기키>/roundNN.tex` 의 「문제」 구역에 `problem` 블록 30개를 순서대로 넣으면 됩니다.
정답표(`\PrintAnswerKey`)와 해설(`\PrintSolutions`)은 `\Answer`·`\Solution` 을 자동 수집하므로
따로 손볼 필요가 없습니다. (표 형태 정답표를 원하면 `\answerkey{...}{...}{...}` 로 바꿔 쓰세요.)

`scripts/genexams.py`(구 학년별 자동 생성기)와 그 결과물은 `_archive/` 에 있으며 현재 구조에는 쓰지 않습니다.

## 시험지 이름

트랙별 이름은 `exam.tex`에서 분기: `midkmo` → **영재반 정기고사**, 중등 학기(mid1-1~mid3-2) → **의대반 정기고사**, 고등 학기(high1-1) → **정기고사**(의대반 표기 없음).
기본값은 `mogosa.sty`의 `\examname{…}`, `\examtagline{…}`.

## 저작권

시험지 본문의 저작권은 도전과성취 학원에 있습니다. 수록 문항 중 기출·시판 교재에서 가져온 것은
해설의 「출처 : 」 줄에 출처를 밝혔습니다. 동봉한 Pretendard 폰트는 SIL Open Font License 1.1 을 따릅니다.
