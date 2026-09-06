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
| `midkmo` | KMO 대비 영재반 | 제1~6회 (20문항 · 120분) |

### 채워진 회차 (2026-09 기준)

| 회차 | 문항 | 비고 |
|---|---|---|
| `mid1-1` 제1회 | 19 | 기존 의대반 정기고사 제1회를 그대로 가져온 회차 |
| `mid1-2` 제1~3회 | 각 30 | 「에이급수학 중등 1-하」 원문 문항 (I. 기본 도형 / II. 작도와 합동) |
| `midkmo` 제1~5회 | 각 20 | KJMO·KMO 중등부 1차 기출을 분야별(대수·기하·정수·조합 각 5)로 재구성 |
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
exam-<학기>-r<NN>.tex → 회차 하나를 단독 컴파일하는 래퍼
preamble/fonts/      → Pretendard 폰트 (SIL OFL 1.1)
assets/              → 표지·배경 로고 이미지
scripts/
  build.ps1          → 일괄 빌드 스크립트
  merge.py           → 학기별·전과정 합본 PDF 생성
  genrounds.py       → midkmo 회차 생성기 (KMO문제은행에서 뽑아 조판)
output/              → 빌드 결과 PDF (git 에는 올리지 않음, .gitignore)
  mid1-1/ … mid3-2/    학기별 폴더, <학기>-r<회차>.pdf
  merged/              합본 PDF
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

트랙별 이름은 `exam.tex`에서 분기: `midkmo` → **영재반 정기고사**, 중등 학기(mid1-1~mid3-2) → **의대반 정기고사**.
기본값은 `mogosa.sty`의 `\examname{…}`, `\examtagline{…}`.

## 저작권

시험지 본문의 저작권은 도전과성취 학원에 있습니다. 수록 문항 중 기출·시판 교재에서 가져온 것은
해설의 「출처 : 」 줄에 출처를 밝혔습니다. 동봉한 Pretendard 폰트는 SIL Open Font License 1.1 을 따릅니다.
