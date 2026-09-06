# 문제 소스 폴더 (sources)

직접 만든 문제를 이 폴더에 .tex 파일로 넣습니다.
**한 파일에 문제 여러 개**를 넣는 세트 단위로 관리하세요 — 파일 하나가 기출 세트·단원·회차 하나에
대응하는 식입니다. (예: `kmc48.tex` = KMC 제48회 기출 17문항 전체)
이 폴더는 `scripts/genexams.py`(자동 생성기)가 건드리지 않으므로 안전하게 보관됩니다.

## 문제 블록 형식 (실전N제 포맷)

한 문제는 아래 블록 하나입니다. 파일 안에 이 블록을 원하는 만큼 이어 붙이면 됩니다.
(`_example.tex` 참고)

```latex
\begin{problem}{<중1 \textperiodcentered\ 소인수분해> (기본)}
$60$의 모든 소인수의 합은? \hfill \mbox{\textbf{[2점]}}
\vfill
\answerline
\Answer{$10$}
\Solution{%
\textbf{정답풀이 : } $60=2^2\times3\times5$이므로 소인수의 합은 $10$.\par
\begin{flushright}정답 $10$\end{flushright}
}
\end{problem}
```

- 첫 인자: `<학년 · 단원> (기본|표준|발전)` — **시험지에는 인쇄되지 않고, 해설 맨 윗줄에
  `출처 : <학년 · 단원> (난이도)` 형태로 자동 출력됩니다.** 시험지에는 번호 옆에 문제 내용이 바로 옵니다.
  `{}`로 비우면 출처 줄이 생기지 않으므로, 출처 문구를 손으로 쓰고 싶을 때는 비운 뒤 `\Solution` 안에
  `\textbf{출처 : } ...\par` (또는 `\textbf{범위 : } ...\par`) 줄을 직접 넣으세요.
- `[n점]`: 배점, `\vfill`: 답란을 반 페이지 블록의 하단으로 밀어 그 사이가 풀이 공간이 됨, `\answerline`: 답란
- 조건 (가)(나)…는 `\begin{conditionbox} ... \end{conditionbox}` 테두리 상자에 넣는다
- `\Answer{...}`: 정답표에 실릴 정답 — **반드시 수(정수·분수·소수)로**
- 문항 번호는 자동으로 매겨지고, 번호는 왼쪽에 분리되어 조판되며, 한 페이지에 두 문제씩(반 페이지 블록) 배치됩니다.

## 시험지에 넣는 법

원하는 회차 파일(`contents/<학년>/roundNN.tex`)의 본문 위치에 한 줄 추가:

```latex
\input{contents/high2/sources/내세트.tex}
```

- 세트 파일 전체가 그 자리에 순서대로 들어갑니다. (mid1 제1회 `round01.tex`가 실제 예시)
- 정답표(`\answerkey` 또는 직접 만든 표)는 자동 생성 문항 기준이므로, 문항을 넣고 빼면
  정답표도 함께 고쳐야 합니다. (해설은 `\Solution`이 자동 수집되어 맞게 나옵니다.)
- 주의: `python scripts/genexams.py` 를 다시 돌리면 roundNN.tex 가 재생성되어 `\input` 줄이
  사라집니다. 손으로 편집한 회차는 `genexams.py`의 `HAND_ROUNDS`에 등록해 보호하세요.


## PDF로 문제 주기

시중 문제집·프린트의 PDF를 이 폴더에 넣고 Claude에게 `어느 학년 몇 회에 넣어 달라`고
알려주면, PDF를 읽고 실전N제 포맷 .tex 세트로 만들어 해당 round에 연결한다.

- 파일명은 알아보기 쉽게: 예) `쎈-일차함수.pdf`, `개념원리-3단원.pdf`
- 회차와 함께 원하는 문항 수·배점 구성이 있으면 같이 알려줄 것
- 손으로 채운 회차는 `genexams.py`의 `HAND_ROUNDS`에 등록해 보호한다
