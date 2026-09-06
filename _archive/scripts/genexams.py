# -*- coding: utf-8 -*-
"""
genexams.py — 극한돌파 모의고사 문제 소스 생성기 (주관식·누적범위판)

contents/<학년키>/round01.tex ~ round12.tex 를 생성한다.

- 전 문항 단답형 주관식, 시험당 30문항 (배점: 1~3번 2점, 4~17번 3점, 18~30번 4점 = 100점).
- 누적 범위: 각 학년 시험은 이전 학년 템플릿 풀에서도 문항을 뽑는다 (BLUEPRINT 참고).
- 학년별 30개 문항 템플릿에 난수 파라미터를 넣어 회차를 만들며,
  정답·해설이 코드로 계산되므로 정답이 구성상 보장된다.
- 난수 시드가 (학년, 회차)로 고정되어 있어 재실행해도 같은 문제가 나온다.

사용법:  python scripts/genexams.py
"""
import os
import random
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRADES = ["mid1", "mid2", "mid3", "high1", "high2", "high3"]
ROUNDS = 12

# ==========================================================================
#  서식 도우미
# ==========================================================================

def frac_tex(v, disp=False):
    if v.denominator == 1:
        return str(v.numerator)
    s = "-" if v < 0 else ""
    cmd = r"\dfrac" if disp else r"\frac"
    return s + cmd + "{%d}{%d}" % (abs(v.numerator), v.denominator)

def fmt_num(v, disp=False):
    if isinstance(v, Fraction):
        return frac_tex(v, disp)
    if isinstance(v, float):
        return "%g" % v
    return str(v)

def A(v):    return "$" + fmt_num(v) + "$"           # 정답표용 (frac)
def S(v):    return fmt_num(v, disp=True)             # 해설용 (dfrac)
def DEG(v):  return "$%d^\\circ$" % v
def PI(v):   return "$\\pi$" if v == 1 else "$%d\\pi$" % v
def COORD(p, q): return r"$(%d,\,%d)$" % (p, q)

def sqrt_tex(v):
    """v(양의 정수)를 c√r 꼴 math 내용 문자열로 (perfect square면 정수)."""
    c = 1
    k = int(v ** 0.5) + 1
    while k >= 2:
        if v % (k * k) == 0:
            c, v = k, v // (k * k)
            break
        k -= 1
    if v == 1:
        return str(c)
    if c == 1:
        return r"\sqrt{%d}" % v
    return r"%d\sqrt{%d}" % (c, v)

def term(c, var, first):
    if c == 0:
        return ""
    s = ("-" if c < 0 else "") if first else ("+" if c > 0 else "-")
    a = abs(c)
    if var == "":
        return s + str(a)
    return s + ("" if a == 1 else str(a)) + var

def poly_tex(coeffs, var="x"):
    deg = len(coeffs) - 1
    out, first = "", True
    for i, c in enumerate(coeffs):
        d = deg - i
        if c == 0:
            continue
        v = "" if d == 0 else (var if d == 1 else "%s^%d" % (var, d))
        out += term(c, v, first)
        first = False
    return out or "0"

def pmat(m):
    return r"\begin{pmatrix}%d&%d\\%d&%d\end{pmatrix}" % (m[0][0], m[0][1], m[1][0], m[1][1])

def set_tex(xs):
    return r"\{" + ",\\ ".join(str(x) for x in xs) + r"\}"

def Q(q, ans, sol):
    """q: 문제 텍스트, ans: 정답표 표시 문자열, sol: 해설"""
    return dict(q=q, ans=ans, sol=sol)

# ==========================================================================
#  중학교 1학년 (30문항 템플릿)
# ==========================================================================

def m1_q1(rng):
    n, ftex, ans = rng.choice([
        (60, r"2^2\times3\times5", 10), (84, r"2^2\times3\times7", 12),
        (90, r"2\times3^2\times5", 10), (105, r"3\times5\times7", 15),
        (110, r"2\times5\times11", 18), (126, r"2\times3^2\times7", 12),
        (132, r"2^2\times3\times11", 16), (140, r"2^2\times5\times7", 14),
        (150, r"2\times3\times5^2", 10), (198, r"2\times3^2\times11", 16)])
    return Q("$%d$의 모든 소인수의 합은?" % n, A(ans),
             r"$%d=%s$이므로 소인수의 합은 $%d$." % (n, ftex, ans))

def m1_q2(rng):
    x, y, g = rng.choice([(24, 36, 12), (18, 30, 6), (28, 42, 14), (36, 60, 12),
                          (45, 60, 15), (32, 48, 16), (36, 54, 18), (40, 60, 20)])
    return Q("두 수 $%d$, $%d$의 최대공약수는?" % (x, y), A(g),
             r"$%d$와 $%d$의 공약수 중 가장 큰 수는 $%d$." % (x, y, g))

def m1_q3(rng):
    p, q, r = rng.randint(-9, -2), rng.randint(2, 9), rng.randint(-9, -2)
    ans = p + q - r
    return Q("$(%d)+(+%d)-(%d)$의 값은?" % (p, q, r), A(ans),
             r"$%d+%d+%d=%d$." % (p, q, -r, ans))

def m1_q4(rng):
    k = rng.choice([2, 3])
    d = rng.choice([2, 4, 8])
    ans = (-8) * (1 if k % 2 == 0 else -1) // d
    return Q(r"$(-2)^3\times(-1)^%d\div %d$의 값은?" % (k, d), A(ans),
             r"$(-8)\times%d\div%d=%d$." % (1 if k % 2 == 0 else -1, d, ans))

def m1_q5(rng):
    av, bv = rng.randint(1, 4), rng.choice([-3, -2, -1, 1, 2, 3])
    c1, c2 = rng.randint(2, 4), rng.randint(2, 3)
    ans = c1 * av - c2 * bv
    return Q(r"$a=%d$, $b=%d$일 때, $%da-%db$의 값은?" % (av, bv, c1, c2), A(ans),
             r"$%d\times%d-%d\times(%d)=%d$." % (c1, av, c2, bv, ans))

def m1_q6(rng):
    aa, x0 = rng.randint(2, 4), rng.randint(2, 7)
    b = rng.randint(1, 9)
    c = aa * x0 + b
    return Q(r"일차방정식 $%dx+%d=%d$의 해 $x$의 값은?" % (aa, b, c), A(x0),
             r"$%dx=%d$이므로 $x=%d$." % (aa, c - b, x0))

def m1_q7(rng):
    n = rng.randint(10, 25)
    return Q("연속하는 세 자연수의 합이 $%d$일 때, 가운데 수는?" % (3 * n), A(n),
             r"가운데 수를 $n$이라 하면 $3n=%d$, $n=%d$." % (3 * n, n))

def m1_q8(rng):
    qd = rng.randint(1, 4)
    p, q = rng.randint(1, 5), rng.randint(1, 5)
    sx = p if qd in (1, 4) else -p
    sy = q if qd in (1, 2) else -q
    return Q(r"점 $(%d,\,%d)$이 속하는 사분면이 제 $n$사분면일 때, $n$의 값은?" % (sx, sy), A(qd),
             r"$x$좌표의 부호는 $%s$, $y$좌표의 부호는 $%s$이므로 제%d사분면, $n=%d$." %
             ("+" if sx > 0 else "-", "+" if sy > 0 else "-", qd, qd))

def m1_q9(rng):
    aa, x1 = rng.randint(2, 4), rng.randint(2, 3)
    x2 = x1 + rng.randint(2, 4)
    ans = aa * x2
    return Q(r"$y$가 $x$에 정비례하고 $x=%d$일 때 $y=%d$이다. $x=%d$일 때 $y$의 값은?"
             % (x1, aa * x1, x2), A(ans),
             r"$y=ax$에서 $a=%d$이므로 $y=%d\times%d=%d$." % (aa, aa, x2, ans))

def m1_q10(rng):
    k = rng.choice([12, 18, 24, 36])
    x = rng.choice([d for d in (2, 3, 4, 6) if k % d == 0])
    ans = k // x
    return Q(r"반비례 관계 $y=\dfrac{%d}{x}$에서 $x=%d$일 때 $y$의 값은?" % (k, x),
             A(ans), r"$y=\dfrac{%d}{%d}=%d$." % (k, x, ans))

def m1_q11(rng):
    mode = rng.choice(["보각", "여각"])
    if mode == "보각":
        t = rng.choice(range(15, 90, 5)); ans = 180 - t
    else:
        t = rng.choice(range(10, 85, 5)); ans = 90 - t
    return Q(r"$\angle A$의 %s의 크기가 $%d^\circ$일 때, $\angle A$의 크기는 몇 도인가?" % (mode, t),
             A(ans), r"$%d^\circ-%d^\circ=%d^\circ$." % (180 if mode == "보각" else 90, t, ans))

def m1_q12(rng):
    n = rng.randint(5, 8)
    names = {5: "오각형", 6: "육각형", 7: "칠각형", 8: "팔각형"}
    return Q(r"내각의 크기의 합이 $%d^\circ$인 다각형을 $n$각형이라 할 때, $n$의 값은?" % ((n - 2) * 180),
             A(n),
             r"$(n-2)\times180^\circ=%d^\circ$에서 $n=%d$ (%s)." % ((n - 2) * 180, n, names[n]))

def m1_q13(rng):
    n = rng.choice([5, 6, 8, 9, 10])
    ans = 360 // n
    return Q("정%s각형의 한 외각의 크기는 몇 도인가?" % {5: "오", 6: "육", 8: "팔", 9: "구", 10: "십"}[n],
             A(ans), r"$360^\circ\div%d=%d^\circ$." % (n, ans))

def m1_q14(rng):
    r = rng.randint(3, 9)
    return Q(r"반지름의 길이가 $%d$인 원의 넓이가 $k\pi$일 때, 자연수 $k$의 값은?" % r, A(r * r),
             r"$\pi\times%d^2=%d\pi$이므로 $k=%d$." % (r, r * r, r * r))

def m1_q15(rng):
    r, t, k = rng.choice([(6, 60, 2), (9, 120, 6), (12, 30, 2), (4, 90, 2), (6, 90, 3),
                          (12, 45, 3), (9, 40, 2), (10, 36, 2), (6, 120, 4), (9, 80, 4)])
    return Q(r"반지름의 길이가 $%d$, 중심각의 크기가 $%d^\circ$인 부채꼴의 호의 길이가 $k\pi$일 때, 자연수 $k$의 값은?" % (r, t),
             A(k), r"$2\pi\times%d\times\dfrac{%d}{360}=%d\pi$이므로 $k=%d$." % (r, t, k, k))

def m1_q16(rng):
    r, h = rng.randint(2, 4), rng.randint(3, 6)
    ans = r * r * h
    return Q(r"밑면의 반지름의 길이가 $%d$, 높이가 $%d$인 원기둥의 부피가 $k\pi$일 때, 자연수 $k$의 값은?" % (r, h),
             A(ans), r"$\pi\times%d^2\times%d=%d\pi$이므로 $k=%d$." % (r, h, ans, ans))

def m1_q17(rng):
    e = rng.randint(3, 6)
    ans = 6 * e * e
    return Q("한 모서리의 길이가 $%d$인 정육면체의 겉넓이는?" % e, A(ans),
             r"$6\times%d^2=%d$." % (e, ans))

def m1_q18(rng):
    if rng.random() < 0.5:
        r = rng.choice([3, 6])
        ans = 4 * r ** 3 // 3
        return Q(r"반지름의 길이가 $%d$인 구의 부피가 $k\pi$일 때, 자연수 $k$의 값은?" % r, A(ans),
                 r"$\dfrac{4}{3}\pi\times%d^3=%d\pi$이므로 $k=%d$." % (r, ans, ans))
    r = rng.randint(3, 6)
    ans = 4 * r * r
    return Q(r"반지름의 길이가 $%d$인 구의 겉넓이가 $k\pi$일 때, 자연수 $k$의 값은?" % r, A(ans),
             r"$4\pi\times%d^2=%d\pi$이므로 $k=%d$." % (r, ans, ans))

def m1_q19(rng):
    while True:
        data = [rng.randint(2, 9) for _ in range(4)]
        rest = [v for v in range(1, 11) if (sum(data) + v) % 5 == 0]
        if rest:
            data.append(rng.choice(rest))
            break
    ans = sum(data) // 5
    return Q(r"자료 $%s$의 평균은?" % ",\\ ".join(str(v) for v in data), A(ans),
             r"$\dfrac{%s}{5}=\dfrac{%d}{5}=%d$." % ("+".join(str(v) for v in data), sum(data), ans))

def m1_q20(rng):
    total, freq = rng.choice([(20, 4), (20, 5), (25, 5), (40, 10), (40, 8),
                              (50, 10), (50, 15), (40, 14), (20, 7), (25, 10)])
    ans = freq / total
    return Q("전체 학생 수가 $%d$명인 학급에서 어느 계급의 도수가 $%d$명일 때, 이 계급의 상대도수는?"
             % (total, freq), A(ans), r"$\dfrac{%d}{%d}=%s$." % (freq, total, "%g" % ans))

def m1_q21(rng):
    x, y, l = rng.choice([(4, 6, 12), (6, 8, 24), (8, 12, 24), (10, 15, 30),
                          (12, 18, 36), (9, 12, 36), (6, 10, 30), (14, 21, 42)])
    return Q("두 수 $%d$, $%d$의 최소공배수는?" % (x, y), A(l),
             r"$%d$와 $%d$의 공배수 중 가장 작은 수는 $%d$." % (x, y, l))

def m1_q22(rng):
    p, q = rng.randint(-9, -2), rng.randint(2, 9)
    ans = -p + q
    return Q(r"$|%d|+|%d|$의 값은?" % (p, q), A(ans),
             r"$%d+%d=%d$." % (-p, q, ans))

def m1_q23(rng):
    v, t = rng.choice([60, 70, 80]), rng.randint(2, 3)
    return Q("시속 $%d\\,\\mathrm{km}$로 $%d$시간 동안 이동한 거리는 몇 $\\mathrm{km}$인가?" % (v, t),
             A(v * t), r"거리 $=$ 속력 $\times$ 시간 $=%d\times%d=%d\,\mathrm{km}$." % (v, t, v * t))

def m1_q24(rng):
    n, ans = rng.choice([(10, 4), (12, 5), (15, 6), (20, 8), (30, 10)])
    return Q("$%d$ 이하의 자연수 중 소수의 개수는?" % n, A(ans),
             r"$%d$ 이하의 소수를 나열하면 모두 $%d$개." % (n, ans))

def m1_q25(rng):
    b = rng.randint(10, 14)
    x = rng.randint(5, 15)
    a = 2 * b + x
    return Q("아버지의 나이는 $%d$세, 아들의 나이는 $%d$세이다. 아버지의 나이가 아들의 나이의 $2$배가 되는 것은 몇 년 후인가?"
             % (a, b), A(x),
             r"$x$년 후라 하면 $%d+x=2(%d+x)$에서 $x=%d$." % (a, b, x))

def m1_q26(rng):
    r, t, k = rng.choice([(6, 60, 6), (4, 90, 4), (6, 120, 12), (12, 30, 12),
                          (10, 36, 10), (9, 40, 9), (8, 45, 8)])
    return Q(r"반지름의 길이가 $%d$, 중심각의 크기가 $%d^\circ$인 부채꼴의 넓이가 $k\pi$일 때, 자연수 $k$의 값은?" % (r, t),
             A(k), r"$\pi\times%d^2\times\dfrac{%d}{360}=%d\pi$이므로 $k=%d$." % (r, t, k, k))

def m1_q27(rng):
    n = rng.randint(4, 7)
    nm = {4: "사", 5: "오", 6: "육", 7: "칠"}[n]
    kind, what, ans, why = rng.choice([
        ("각기둥", "모서리", 3 * n, r"$3\times%d=%d$" % (n, 3 * n)),
        ("각기둥", "면", n + 2, r"옆면 $%d$개와 두 밑면을 더해 $%d$" % (n, n + 2)),
        ("각뿔", "모서리", 2 * n, r"$2\times%d=%d$" % (n, 2 * n)),
        ("각뿔", "면", n + 1, r"옆면 $%d$개와 밑면을 더해 $%d$" % (n, n + 1))])
    return Q("%s%s의 %s의 개수는?" % (nm, kind, what), A(ans), why + "개.")

def m1_q28(rng):
    a = rng.choice([10, 15, 20, 25, 30, 35, 40])
    return Q("$%d$ 이상 $%d$ 미만인 계급의 계급값은?" % (a, a + 10), A(a + 5),
             r"$\dfrac{%d+%d}{2}=%d$." % (a, a + 10, a + 5))

def m1_q29(rng):
    aa = rng.choice([-3, -2, 2, 3])
    x = rng.choice([-3, -2, 2, 3])
    ans = aa * x
    at = "x" if aa == 1 else "%dx" % aa
    return Q(r"$y=%s$에서 $x=%d$일 때 $y$의 값은?" % (at, x), A(ans),
             r"$y=%d\times(%d)=%d$." % (aa, x, ans))

def m1_q30(rng):
    vals = rng.sample(range(1, 10), 3)
    mode = vals[0]
    data = [mode] * 3 + vals[1:]
    rng.shuffle(data)
    return Q(r"자료 $%s$의 최빈값은?" % ",\\ ".join(str(v) for v in data), A(mode),
             r"$%d$이(가) $3$번으로 가장 많이 나타나므로 최빈값은 $%d$." % (mode, mode))

MID1 = [m1_q1, m1_q2, m1_q3, m1_q4, m1_q5, m1_q6, m1_q7, m1_q8, m1_q9, m1_q10,
        m1_q11, m1_q12, m1_q13, m1_q14, m1_q15, m1_q16, m1_q17, m1_q18, m1_q19, m1_q20,
        m1_q21, m1_q22, m1_q23, m1_q24, m1_q25, m1_q26, m1_q27, m1_q28, m1_q29, m1_q30]

# ==========================================================================
#  중학교 2학년 (30문항 템플릿)
# ==========================================================================

def m2_q1(rng):
    n = rng.choice([12, 18, 27, 36, 45, 54, 63, 72, 81])
    ans = Fraction(n, 99)
    d1, d2 = divmod(n, 10)
    return Q(r"순환소수 $x=0.\dot{%d}\dot{%d}$일 때, $x$를 기약분수로 나타내면?" % (d1, d2),
             A(ans), r"$100x-x=%d$이므로 $x=\dfrac{%d}{99}=%s$." % (n, n, S(ans)))

def m2_q2(rng):
    p, q, c = rng.randint(2, 3), rng.randint(1, 2), rng.randint(2, 3)
    return Q(r"식 $(x%sy%s)^%d$을 간단히 하면 $x^my^n$일 때, $m+n$의 값은?" %
             ("" if p == 1 else "^%d" % p, "" if q == 1 else "^%d" % q, c),
             A(p * c + q * c),
             r"지수법칙에 의하여 $x^{%d}y^{%d}$이므로 $m+n=%d+%d=%d$."
             % (p * c, q * c, p * c, q * c, p * c + q * c))

def m2_q3(rng):
    cc, dd = rng.choice([(12, 4), (12, 3), (8, 2), (6, 2), (15, 3)])
    k = cc // dd
    return Q(r"식 $%dx^3y^2\div %dxy$을 간단히 하면 $ax^by^c$일 때, $a+b+c$의 값은?" % (cc, dd),
             A(k + 3),
             r"$\dfrac{%d}{%d}x^{3-1}y^{2-1}=%dx^2y$이므로 $a+b+c=%d+2+1=%d$." % (cc, dd, k, k, k + 3))

def m2_q4(rng):
    aa = rng.randint(2, 4)
    ccc = rng.randint(1, aa - 1)
    b, d0 = rng.randint(1, 6), rng.randint(1, 6)
    rc, rk = aa - ccc, b + d0
    return Q(r"식 $(%s)-(%s)$을 간단히 하면 $ax+b$일 때, $a+b$의 값은?"
             % (poly_tex([aa, b]), poly_tex([ccc, -d0])),
             A(rc + rk),
             r"$%s-%s+%d=%s$이므로 $a+b=%d+%d=%d$."
             % (poly_tex([aa, b]), poly_tex([ccc, 0]), d0, poly_tex([rc, rk]), rc, rk, rc + rk))

def m2_q5(rng):
    aa, m, b = rng.randint(2, 4), rng.randint(2, 5), rng.randint(1, 5)
    c = aa * m - b
    return Q(r"일차부등식 $%dx-%d>%d$을 만족시키는 가장 작은 정수 $x$의 값은?" % (aa, b, c),
             A(m + 1), r"$%dx>%d$에서 $x>%d$이므로 가장 작은 정수는 $%d$." % (aa, aa * m, m, m + 1))

def m2_q6(rng):
    x = rng.randint(3, 7); y = rng.randint(1, x - 1)
    return Q(r"연립방정식 $\begin{cases} x+y=%d \\ x-y=%d \end{cases}$의 해에 대하여 $xy$의 값은?"
             % (x + y, x - y), A(x * y),
             r"두 식을 더하면 $2x=%d$, $x=%d$, $y=%d$이므로 $xy=%d$." % (2 * x, x, y, x * y))

def m2_q7(rng):
    h = rng.randint(8, 12); rb = rng.randint(2, h - 2)
    legs = 2 * h + 2 * rb
    return Q("닭과 토끼가 모두 $%d$마리 있고 다리의 수의 합이 $%d$일 때, 토끼는 몇 마리인가?"
             % (h, legs), A(rb),
             r"닭 $x$, 토끼 $y$라 하면 $x+y=%d$, $2x+4y=%d$에서 $y=%d$." % (h, legs, rb))

def m2_q8(rng):
    aa = rng.randint(2, 5); b = rng.choice([-3, -2, -1, 1, 2, 3, 4, 5])
    return Q(r"일차함수 $y=%s$의 기울기와 $y$절편의 합은?" % poly_tex([aa, b]), A(aa + b),
             r"기울기 $%d$, $y$절편 $%d$이므로 합은 $%d$." % (aa, b, aa + b))

def m2_q9(rng):
    x1, dx = rng.randint(1, 3), rng.randint(1, 3)
    mm = rng.choice([-3, -2, 2, 3, 4])
    y1 = rng.randint(1, 5)
    x2, y2 = x1 + dx, y1 + mm * dx
    return Q(r"두 점 $(%d,\,%d)$, $(%d,\,%d)$을 지나는 직선의 기울기는?" % (x1, y1, x2, y2),
             A(mm), r"$\dfrac{%d-%d}{%d-%d}=%d$." % (y2, y1, x2, x1, mm))

def m2_q10(rng):
    aa = rng.choice([-3, -2, 2, 3]); x0 = rng.randint(2, 5)
    b = -aa * x0
    return Q(r"일차함수 $y=%s$의 그래프의 $x$절편은?" % poly_tex([aa, b]), A(x0),
             r"$0=%s$에서 $x=%d$." % (poly_tex([aa, b]), x0))

def m2_q11(rng):
    t = rng.choice([30, 40, 50, 60, 80, 100])
    ans = (180 - t) // 2
    return Q(r"꼭지각의 크기가 $%d^\circ$인 이등변삼각형의 한 밑각의 크기는 몇 도인가?" % t, A(ans),
             r"$(180^\circ-%d^\circ)\div2=%d^\circ$." % (t, ans))

def m2_q12(rng):
    al = rng.choice(range(30, 85, 5)); be = rng.choice(range(30, 85, 5))
    return Q(r"삼각형의 두 내각의 크기가 $%d^\circ$, $%d^\circ$일 때, 이 두 내각과 이웃하지 않는 한 외각의 크기는 몇 도인가?"
             % (al, be), A(al + be),
             r"외각의 크기는 이웃하지 않는 두 내각의 크기의 합: $%d^\circ+%d^\circ=%d^\circ$." % (al, be, al + be))

def m2_q13(rng):
    t = rng.choice([60, 65, 70, 75, 80, 110, 115])
    return Q(r"평행사변형에서 한 내각의 크기가 $%d^\circ$일 때, 이와 이웃하는 내각의 크기는 몇 도인가?" % t,
             A(180 - t),
             r"이웃하는 두 내각의 크기의 합은 $180^\circ$이므로 $180^\circ-%d^\circ=%d^\circ$." % (t, 180 - t))

def m2_q14(rng):
    m, n = rng.choice([(2, 3), (1, 2), (3, 4), (2, 5), (3, 5)])
    ans = m * m + n * n
    return Q("닮음비가 $%d:%d$인 두 닮은 삼각형의 넓이의 비를 가장 간단한 자연수의 비 $a:b$로 나타낼 때, $a+b$의 값은?"
             % (m, n), A(ans),
             r"넓이의 비는 $%d^2:%d^2=%d:%d$이므로 $a+b=%d$." % (m, n, m * m, n * n, ans))

def m2_q15(rng):
    L = rng.choice([8, 10, 12, 14, 16])
    return Q("삼각형에서 두 변의 중점을 연결한 선분의 길이는 나머지 한 변의 길이가 $%d$일 때 얼마인가?" % L,
             A(L // 2), r"삼각형의 중점연결정리에 의하여 $%d\div2=%d$." % (L, L // 2))

def m2_q16(rng):
    p, q, r = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15),
                          (8, 15, 17), (7, 24, 25), (12, 16, 20)])
    return Q("직각을 낀 두 변의 길이가 $%d$, $%d$인 직각삼각형의 빗변의 길이는?" % (p, q),
             A(r), r"$\sqrt{%d^2+%d^2}=\sqrt{%d}=%d$." % (p, q, r * r, r))

def m2_q17(rng):
    desc, ans, ev = rng.choice([
        ("$3$의 배수", Fraction(1, 3), "$3,\\,6$"),
        ("짝수", Fraction(1, 2), "$2,\\,4,\\,6$"),
        ("$4$ 이하의 수", Fraction(2, 3), "$1,\\,2,\\,3,\\,4$"),
        ("소수", Fraction(1, 2), "$2,\\,3,\\,5$"),
        ("$6$의 약수", Fraction(2, 3), "$1,\\,2,\\,3,\\,6$"),
        ("$5$ 이상의 수", Fraction(1, 3), "$5,\\,6$")])
    return Q("한 개의 주사위를 던질 때, %s의 눈이 나올 확률은?" % desc, A(ans),
             r"해당하는 눈은 %s이므로 확률은 $%s$." % (ev, S(ans)))

def m2_q18(rng):
    n = rng.choice([2, 3])
    ans = Fraction(1, 2 ** n)
    return Q("$%d$개의 동전을 동시에 던질 때, 모두 앞면이 나올 확률은?" % n, A(ans),
             r"$\left(\dfrac{1}{2}\right)^{%d}=%s$." % (n, S(ans)))

def m2_q19(rng):
    if rng.random() < 0.5:
        n = rng.choice([3, 4])
        ans = 1
        for i in range(1, n + 1):
            ans *= i
        return Q("$%d$명을 한 줄로 세우는 경우의 수는?" % n, A(ans), r"$%d!=%d$." % (n, ans))
    n = rng.randint(4, 6)
    return Q("$%d$명 중에서 회장 $1$명, 부회장 $1$명을 뽑는 경우의 수는?" % n, A(n * (n - 1)),
             r"$%d\times%d=%d$." % (n, n - 1, n * (n - 1)))

def m2_q20(rng):
    s = rng.randint(4, 9)
    cnt = {4: 3, 5: 4, 6: 5, 7: 6, 8: 5, 9: 4}[s]
    ans = Fraction(cnt, 36)
    return Q("서로 다른 두 개의 주사위를 동시에 던질 때, 나온 눈의 수의 합이 $%d$일 확률은?" % s,
             A(ans), r"합이 $%d$인 경우는 $%d$가지이므로 $\dfrac{%d}{36}=%s$." % (s, cnt, cnt, S(ans)))

def m2_q21(rng):
    N, ans, f = rng.choice([(12, 3, r"2^2\times3"), (15, 3, r"3\times5"), (18, 9, r"2\times3^2"),
                            (24, 3, r"2^3\times3"), (28, 7, r"2^2\times7"), (45, 9, r"3^2\times5")])
    return Q(r"분수 $\dfrac{a}{%d}$를 유한소수로 나타낼 수 있도록 하는 가장 작은 자연수 $a$의 값은?" % N,
             A(ans),
             r"$%d=%s$이므로 분모의 소인수가 $2$, $5$만 남도록 하는 가장 작은 $a=%d$." % (N, f, ans))

def m2_q22(rng):
    c = rng.randint(2, 3); d = rng.randint(2, 4)
    e = rng.choice([-4, -3, -2, 2, 3])
    ans = c * e
    inner = "%dx%s" % (d, term(e, "y", False))
    return Q(r"식 $%dx(%s)$을 전개하였을 때, $xy$의 계수는?" % (c, inner),
             A(ans), r"$%dx\times(%dy)=%dxy$이므로 계수는 $%d$." % (c, e, ans, ans))

def m2_q23(rng):
    m = rng.randint(5, 9); n = rng.randint(2, m - 2)
    return Q(r"$a^{%d}\div a^{%d}=a^{k}$일 때, $k$의 값은? (단, $a\neq0$)" % (m, n), A(m - n),
             r"지수법칙에 의하여 $k=%d-%d=%d$." % (m, n, m - n))

def m2_q24(rng):
    mm = rng.choice([-3, -2, 2, 3, 4])
    c1 = rng.randint(1, 4); c2 = c1 + rng.randint(1, 3)
    return Q(r"두 일차함수 $y=ax%s$과 $y=%s$의 그래프가 서로 평행할 때, $a$의 값은?"
             % (term(c1, "", False), poly_tex([mm, -c2])), A(mm),
             r"평행하면 기울기가 같으므로 $a=%d$." % mm)

def m2_q25(rng):
    p = rng.randint(-3, 2); q = p + 2 * rng.randint(1, 3)
    x = (q - p) // 2
    return Q(r"두 직선 $y=x%s$과 $y=-x%s$의 교점의 $x$좌표는?"
             % (term(p, "", False), term(q, "", False)), A(x),
             r"$x%+d=-x%+d$에서 $2x=%d$, $x=%d$." % (p, q, q - p, x))

def m2_q26(rng):
    al = rng.choice(range(30, 85, 5)); be = rng.choice(range(30, 85, 5))
    ans = 180 - al - be
    return Q(r"삼각형의 두 내각의 크기가 $%d^\circ$, $%d^\circ$일 때, 나머지 한 내각의 크기는 몇 도인가?"
             % (al, be), A(ans),
             r"내각의 합은 $180^\circ$이므로 $180^\circ-%d^\circ-%d^\circ=%d^\circ$." % (al, be, ans))

def m2_q27(rng):
    p, q = rng.sample([4, 6, 8, 10, 12], 2)
    return Q("두 대각선의 길이가 $%d$, $%d$인 마름모의 넓이는?" % (p, q), A(p * q // 2),
             r"$\dfrac{1}{2}\times%d\times%d=%d$." % (p, q, p * q // 2))

def m2_q28(rng):
    m, n = rng.choice([(2, 3), (3, 4), (1, 2), (3, 5)])
    k = rng.randint(2, 4)
    return Q(r"닮음비가 $%d:%d$인 두 닮은 삼각형에서 작은 삼각형의 한 변의 길이가 $%d$일 때, 이에 대응하는 큰 삼각형의 변의 길이는?"
             % (m, n, m * k), A(n * k),
             r"$%d:%d=%d:x$에서 $x=%d$." % (m, n, m * k, n * k))

def m2_q29(rng):
    n = rng.choice([2, 3])
    ans = Fraction(2 ** n - 1, 2 ** n)
    return Q("$%d$개의 동전을 동시에 던질 때, 적어도 한 개는 앞면이 나올 확률은?" % n, A(ans),
             r"여사건(모두 뒷면)의 확률이 $\dfrac{1}{%d}$이므로 $1-\dfrac{1}{%d}=%s$."
             % (2 ** n, 2 ** n, S(ans)))

def m2_q30(rng):
    n = rng.choice([4, 5, 6, 7])
    ans = n * (n - 1) // 2
    return Q("어느 세 점도 한 직선 위에 있지 않은 $%d$개의 점 중 두 점을 이어 만들 수 있는 선분의 개수는?" % n,
             A(ans), r"$\dfrac{%d\times%d}{2}=%d$." % (n, n - 1, ans))

MID2 = [m2_q1, m2_q2, m2_q3, m2_q4, m2_q5, m2_q6, m2_q7, m2_q8, m2_q9, m2_q10,
        m2_q11, m2_q12, m2_q13, m2_q14, m2_q15, m2_q16, m2_q17, m2_q18, m2_q19, m2_q20,
        m2_q21, m2_q22, m2_q23, m2_q24, m2_q25, m2_q26, m2_q27, m2_q28, m2_q29, m2_q30]

# ==========================================================================
#  중학교 3학년 (30문항 템플릿)
# ==========================================================================

def m3_q1(rng):
    N, aa, bb = rng.choice([(12, 2, 3), (18, 3, 2), (48, 4, 3), (50, 5, 2),
                            (72, 6, 2), (75, 5, 3), (98, 7, 2), (45, 3, 5)])
    return Q(r"$\sqrt{%d}=a\sqrt{%d}$일 때, 자연수 $a$의 값은?" % (N, bb), A(aa),
             r"$\sqrt{%d}=\sqrt{%d^2\times%d}=%d\sqrt{%d}$이므로 $a=%d$." % (N, aa, bb, aa, bb, aa))

def m3_q2(rng):
    m, n = rng.choice([(5, 3), (7, 3), (10, 7), (11, 6), (6, 2), (13, 11)])
    return Q(r"$(\sqrt{%d}+\sqrt{%d})(\sqrt{%d}-\sqrt{%d})$의 값은?" % (m, n, m, n), A(m - n),
             r"$(\sqrt{%d})^2-(\sqrt{%d})^2=%d-%d=%d$." % (m, n, m, n, m - n))

def m3_q3(rng):
    aa = rng.randint(2, 3)
    b = rng.choice([-3, -2, -1, 1, 2, 3])
    d = rng.choice([-4, -3, -2, 2, 3, 4])
    ans = aa * d + b
    return Q(r"식 $(%s)(%s)$을 전개하였을 때, $x$의 계수는?" % (poly_tex([aa, b]), poly_tex([1, d])),
             A(ans), r"$x$의 계수는 $%d\times%d+%d=%d$." % (aa, d, b, ans))

def m3_q4(rng):
    p, q = rng.sample(range(1, 7), 2)
    s = p + q
    return Q(r"식 $%s$을 인수분해하였을 때, 두 일차식의 합이 $ax+b$이다. $a+b$의 값은?"
             % poly_tex([1, -s, p * q]),
             A(2 - s),
             r"$(x-%d)(x-%d)$이므로 합은 $%s$, $a+b=2+(%d)=%d$." % (p, q, poly_tex([2, -s]), -s, 2 - s))

def m3_q5(rng):
    p, q = rng.sample(range(1, 7), 2)
    return Q(r"이차방정식 $%s=0$의 두 근의 합은?" % poly_tex([1, -(p + q), p * q]), A(p + q),
             r"$(x-%d)(x-%d)=0$에서 두 근은 $%d,\ %d$이므로 합은 $%d$." % (p, q, p, q, p + q))

def m3_q6(rng):
    b = rng.randint(1, 2)
    k = rng.choice([2, 3, 5])
    return Q(r"이차방정식 $%s=0$의 두 근 중 큰 근이 $a+\sqrt{b}$일 때, $a+b$의 값은? (단, $a$, $b$는 자연수)"
             % poly_tex([1, -2 * b, b * b - k]),
             A(b + k),
             r"근의 공식에서 $x=%d\pm\sqrt{%d}$이므로 큰 근은 $%d+\sqrt{%d}$, $a+b=%d$." % (b, k, b, k, b + k))

def m3_q7(rng):
    p = rng.choice([-3, -2, -1, 1, 2, 3])
    qv = rng.choice([-3, -2, -1, 1, 2, 3])
    return Q(r"이차함수 $y=(x%+d)^2%+d$의 그래프의 꼭짓점의 좌표가 $(a,\,b)$일 때, $a+b$의 값은?" % (-p, qv),
             A(p + qv),
             r"표준형이므로 꼭짓점은 $(%d,\,%d)$, $a+b=%d$." % (p, qv, p + qv))

def m3_q8(rng):
    b = rng.choice([-6, -4, -2, 2, 4, 6])
    cc = rng.randint(-2, 3)
    ans = cc - b * b // 4
    return Q(r"이차함수 $y=%s$의 최솟값은?" % poly_tex([1, b, cc]), A(ans),
             r"$y=(x%+d)^2%s$이므로 최솟값은 $%d$." % (b // 2, term(ans, "", False), ans))

def m3_q9(rng):
    expr, ans = rng.choice([
        (r"\sin 30^\circ+\cos 60^\circ", Fraction(1)),
        (r"\tan 45^\circ+\sin 30^\circ", Fraction(3, 2)),
        (r"\sin 30^\circ\times\cos 60^\circ", Fraction(1, 4)),
        (r"\tan 45^\circ-\cos 60^\circ", Fraction(1, 2)),
        (r"\sin 30^\circ+\tan 45^\circ", Fraction(3, 2))])
    return Q("$%s$의 값은?" % expr, A(ans),
             r"특수각의 삼각비에서 $%s=%s$." % (expr, S(ans)))

def m3_q10(rng):
    H = rng.choice([4, 6, 8, 10, 12, 14])
    return Q("빗변의 길이가 $%d$인 직각삼각형에서 한 예각의 크기가 $30^\\circ$일 때, 이 각과 마주 보는 변의 길이는?"
             % H, A(H // 2),
             r"마주 보는 변의 길이는 $%d\times\sin 30^\circ=%d$." % (H, H // 2))

def m3_q11(rng):
    if rng.random() < 0.5:
        t = rng.choice(range(40, 170, 10))
        return Q("한 원에서 어떤 호에 대한 중심각의 크기가 $%d^\\circ$일 때, 같은 호에 대한 원주각의 크기는 몇 도인가?" % t,
                 A(t // 2), r"원주각은 중심각의 절반: $%d^\circ\div2=%d^\circ$." % (t, t // 2))
    t = rng.choice(range(20, 85, 5))
    return Q("한 원에서 어떤 호에 대한 원주각의 크기가 $%d^\\circ$일 때, 같은 호에 대한 중심각의 크기는 몇 도인가?" % t,
             A(2 * t), r"중심각은 원주각의 $2$배: $%d^\circ\times2=%d^\circ$." % (t, 2 * t))

def m3_q12(rng):
    if rng.random() < 0.4:
        return Q("반원의 호에 대한 원주각의 크기는 몇 도인가?", A(90), "지름에 대한 원주각이므로 $90^\\circ$.")
    t = rng.choice(range(70, 125, 5))
    return Q("원에 내접하는 사각형에서 한 내각의 크기가 $%d^\\circ$일 때, 그 대각의 크기는 몇 도인가?" % t,
             A(180 - t),
             r"내접사각형의 대각의 합은 $180^\circ$이므로 $180^\circ-%d^\circ=%d^\circ$." % (t, 180 - t))

def m3_q13(rng):
    t = rng.randint(4, 9)
    return Q(r"원 밖의 점 $\mathrm{P}$에서 원에 그은 두 접선의 접점을 각각 $\mathrm{A}$, $\mathrm{B}$라 하자. "
             r"$\overline{\mathrm{PA}}=%d$일 때, $\overline{\mathrm{PB}}$의 길이는?" % t, A(t),
             r"원 밖의 한 점에서 그은 두 접선의 길이는 같으므로 $\overline{\mathrm{PB}}=%d$." % t)

def m3_q14(rng):
    r, d, ans = rng.choice([(5, 3, 8), (5, 4, 6), (10, 6, 16), (13, 5, 24),
                            (10, 8, 12), (13, 12, 10), (17, 8, 30), (25, 7, 48)])
    return Q("반지름의 길이가 $%d$인 원에서 중심으로부터의 거리가 $%d$인 현의 길이는?" % (r, d),
             A(ans), r"현의 절반은 $\sqrt{%d^2-%d^2}=%d$이므로 현의 길이는 $%d$." % (r, d, ans // 2, ans))

def m3_q15(rng):
    data = sorted(rng.sample(range(1, 16), 5))
    shown = data[:]
    rng.shuffle(shown)
    return Q(r"자료 $%s$의 중앙값은?" % ",\\ ".join(str(v) for v in shown), A(data[2]),
             r"크기순으로 나열하면 $%s$이므로 중앙값은 $%d$." % (",\\ ".join(str(v) for v in data), data[2]))

def m3_q16(rng):
    mm = rng.randint(3, 7)
    offs, ans = rng.choice([([-3, -1, 1, 3], 5), ([-4, -2, 2, 4], 10)])
    data = [mm + o for o in offs]
    return Q(r"자료 $%s$의 분산은?" % ",\\ ".join(str(v) for v in data), A(ans),
             r"평균은 $%d$, 편차 제곱의 합은 $%d$이므로 분산은 $\dfrac{%d}{4}=%d$." % (mm, 4 * ans, 4 * ans, ans))

def m3_q17(rng):
    k = rng.randint(2, 6)
    return Q("어떤 자료의 분산이 $%d$일 때, 표준편차는?" % (k * k), A(k), r"$\sqrt{%d}=%d$." % (k * k, k))

def m3_q18(rng):
    N, ans = rng.choice([(12, 3), (18, 2), (20, 5), (24, 6), (28, 7), (45, 5), (48, 3), (50, 2)])
    return Q(r"$\sqrt{%da}$가 자연수가 되도록 하는 가장 작은 자연수 $a$의 값은?" % N, A(ans),
             r"$%da$가 제곱수가 되어야 하므로 가장 작은 $a=%d$." % (N, ans))

def m3_q19(rng):
    n = rng.randint(5, 9)
    return Q("연속하는 두 자연수의 곱이 $%d$일 때, 두 수의 합은?" % (n * (n + 1)), A(2 * n + 1),
             r"$%d\times%d=%d$이므로 $%d+%d=%d$." % (n, n + 1, n * (n + 1), n, n + 1, 2 * n + 1))

def m3_q20(rng):
    b = rng.randint(1, 3)
    cc = rng.randint(-2, 2)
    ans = b * b + cc
    return Q(r"이차함수 $y=%s$의 최댓값은?" % poly_tex([-1, 2 * b, cc]), A(ans),
             r"$y=-(x-%d)^2%s$이므로 최댓값은 $%d$." % (b, term(ans, "", False), ans))

def m3_q21(rng):
    x, y, ans = rng.choice([(2, 8, 4), (3, 12, 6), (2, 18, 6), (5, 20, 10), (3, 27, 9), (2, 32, 8)])
    return Q(r"$\sqrt{%d}\times\sqrt{%d}$의 값은?" % (x, y), A(ans),
             r"$\sqrt{%d\times%d}=\sqrt{%d}=%d$." % (x, y, x * y, ans))

def m3_q22(rng):
    a = rng.choice([50, 60, 70, 80])
    d = rng.randint(1, 3)
    ans = a * a - d * d
    return Q(r"곱셈 공식을 이용하여 $%d\times%d$을 계산하면?" % (a + d, a - d), A(ans),
             r"$(%d+%d)(%d-%d)=%d^2-%d^2=%d$." % (a, d, a, d, a, d, ans))

def m3_q23(rng):
    b, cc, ans = rng.choice([(4, 4, 1), (2, 3, 0), (4, 3, 2), (6, 9, 1), (2, 5, 0), (5, 4, 2)])
    D = b * b - 4 * cc
    return Q(r"이차방정식 $%s=0$의 서로 다른 실근의 개수는?" % poly_tex([1, b, cc]), "$%d$개" % ans,
             r"판별식 $D=%d^2-4\times%d=%d$이므로 실근은 $%d$개." % (b, cc, D, ans))

def m3_q24(rng):
    p = rng.choice([-3, -2, -1, 1, 2, 3])
    qv = rng.choice([-3, -2, -1, 1, 2, 3])
    return Q(r"이차함수 $y=x^2$의 그래프를 $x$축의 방향으로 $%d$만큼, $y$축의 방향으로 $%d$만큼 평행이동한 "
             r"그래프의 꼭짓점의 좌표가 $(a,\,b)$일 때, $a+b$의 값은?" % (p, qv),
             A(p + qv),
             r"평행이동한 식은 $y=(x%+d)^2%+d$이므로 꼭짓점은 $(%d,\,%d)$, $a+b=%d$." % (-p, qv, p, qv, p + qv))

def m3_q25(rng):
    p, q, r = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17)])
    ans = Fraction(p, q)
    return Q(r"직각삼각형에서 $\angle A$와 이웃한 변의 길이가 $%d$, 마주 보는 변의 길이가 $%d$일 때, $\tan A$의 값은?"
             % (q, p), A(ans),
             r"$\tan A=\dfrac{%d}{%d}=%s$." % (p, q, S(ans)))

def m3_q26(rng):
    d, r, ans = rng.choice([(5, 3, 4), (13, 5, 12), (10, 6, 8), (17, 8, 15), (25, 7, 24)])
    return Q(r"원의 중심 $\mathrm{O}$에서 거리가 $%d$인 점 $\mathrm{P}$에서 반지름의 길이가 $%d$인 이 원에 그은 접선의 접점을 $\mathrm{T}$라 할 때, $\overline{\mathrm{PT}}$의 길이는?"
             % (d, r), A(ans),
             r"$\angle \mathrm{OTP}=90^\circ$이므로 $\overline{\mathrm{PT}}=\sqrt{%d^2-%d^2}=%d$." % (d, r, ans))

def m3_q27(rng):
    while True:
        a, b, c, x = [rng.randint(1, 10) for _ in range(4)]
        if (a + b + c + x) % 4 == 0:
            break
    m = (a + b + c + x) // 4
    return Q(r"자료 $%d,\ %d,\ %d,\ x$의 평균이 $%d$일 때, $x$의 값은?" % (a, b, c, m), A(x),
             r"$%d+%d+%d+x=%d$에서 $x=%d$." % (a, b, c, 4 * m, x))

def m3_q28(rng):
    N, ans = rng.choice([(50, 7), (30, 5), (70, 8), (90, 9), (20, 4), (110, 10)])
    return Q(r"$\sqrt{%d}$보다 작거나 같은 자연수 중 가장 큰 수는?" % N, A(ans),
             r"$%d^2=%d\leq%d<%d^2$이므로 가장 큰 자연수는 $%d$." % (ans, ans * ans, N, (ans + 1) * (ans + 1), ans))

def m3_q29(rng):
    x, y = rng.choice([(7, 3), (8, 2), (9, 4), (11, 9), (12, 8)])
    ans = x * x - y * y
    return Q(r"$x=%d$, $y=%d$일 때, $x^2-y^2$의 값은?" % (x, y), A(ans),
             r"$(x+y)(x-y)=%d\times%d=%d$." % (x + y, x - y, ans))

def m3_q30(rng):
    b = rng.choice([-6, -4, -2, 2, 4, 6])
    cc = rng.randint(-3, 3)
    return Q(r"이차함수 $y=%s$의 그래프의 축의 방정식이 $x=k$일 때, $k$의 값은?" % poly_tex([1, b, cc]),
             A(-b // 2),
             r"축은 $x=-\dfrac{%d}{2}=%d$이므로 $k=%d$." % (b, -b // 2, -b // 2))

MID3 = [m3_q1, m3_q2, m3_q3, m3_q4, m3_q5, m3_q6, m3_q7, m3_q8, m3_q9, m3_q10,
        m3_q11, m3_q12, m3_q13, m3_q14, m3_q15, m3_q16, m3_q17, m3_q18, m3_q19, m3_q20,
        m3_q21, m3_q22, m3_q23, m3_q24, m3_q25, m3_q26, m3_q27, m3_q28, m3_q29, m3_q30]

# ==========================================================================
#  고등학교 1학년 (30문항 템플릿)
# ==========================================================================

def h1_q1(rng):
    a2, a1, a0 = rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(-3, 3)
    r = rng.choice([1, -1, 2])
    ans = r ** 3 + a2 * r * r + a1 * r + a0
    return Q(r"다항식 $P(x)=%s$을 $%s$로 나눈 나머지는?" % (poly_tex([1, a2, a1, a0]), poly_tex([1, -r])),
             A(ans), r"나머지정리에 의하여 $P(%d)=%d$." % (r, ans))

def h1_q2(rng):
    aa = rng.randint(2, 5)
    return Q(r"$(x+%d)^3$을 전개하였을 때, $x^2$의 계수는?" % aa, A(3 * aa),
             r"$(x+a)^3=x^3+3ax^2+3a^2x+a^3$이므로 계수는 $3\times%d=%d$." % (aa, 3 * aa))

def h1_q3(rng):
    n = rng.choice([6, 8, 10, 12, 14, 16])
    ans = 1 if n % 4 == 0 else -1
    return Q(r"$i^{%d}$의 값은? (단, $i=\sqrt{-1}$)" % n, A(ans),
             r"$i^4=1$이므로 $i^{%d}=(i^4)^{%d}\times i^{%d}=%d$." % (n, n // 4, n % 4, ans))

def h1_q4(rng):
    mm = rng.randint(3, 6)
    return Q(r"이차방정식 $x^2+kx+%d=0$이 중근을 갖도록 하는 양수 $k$의 값은?" % (mm * mm),
             A(2 * mm),
             r"판별식 $k^2-4\times%d=0$에서 $k=\pm%d$, 양수이므로 $k=%d$." % (mm * mm, 2 * mm, 2 * mm))

def h1_q5(rng):
    s, p = rng.randint(2, 5), rng.randint(1, 3)
    ans = s * s - 2 * p
    return Q(r"이차방정식 $%s=0$의 두 근을 $\alpha,\ \beta$라 할 때, $\alpha^2+\beta^2$의 값은?"
             % poly_tex([1, -s, p]), A(ans),
             r"$\alpha+\beta=%d$, $\alpha\beta=%d$이므로 $%d^2-2\times%d=%d$." % (s, p, s, p, ans))

def h1_q6(rng):
    aa, b = rng.randint(1, 3), rng.randint(2, 4)
    ans = aa + b - 1
    return Q(r"이차부등식 $%s<0$을 만족시키는 정수 $x$의 개수는?" % poly_tex([1, b - aa, -aa * b]),
             A(ans),
             r"$(x+%d)(x-%d)<0$에서 $-%d<x<%d$이므로 정수는 $%d$개." % (aa, b, aa, b, ans))

def h1_q7(rng):
    Am = [[rng.randint(0, 4) for _ in range(2)] for _ in range(2)]
    Bm = [[rng.randint(0, 3) for _ in range(2)] for _ in range(2)]
    k = rng.randint(2, 3)
    i, j = rng.randint(0, 1), rng.randint(0, 1)
    R = [[Am[u][v] + k * Bm[u][v] for v in range(2)] for u in range(2)]
    return Q(r"두 행렬 $A=%s$, $B=%s$에 대하여 행렬 $A+%dB$의 $(%d,%d)$ 성분은?"
             % (pmat(Am), pmat(Bm), k, i + 1, j + 1), A(R[i][j]),
             r"$A+%dB=%s$이므로 $(%d,%d)$ 성분은 $%d$." % (k, pmat(R), i + 1, j + 1, R[i][j]))

def h1_q8(rng):
    Am = [[rng.randint(0, 3) for _ in range(2)] for _ in range(2)]
    Bm = [[rng.randint(0, 3) for _ in range(2)] for _ in range(2)]
    i, j = rng.randint(0, 1), rng.randint(0, 1)
    R = [[sum(Am[u][t] * Bm[t][v] for t in range(2)) for v in range(2)] for u in range(2)]
    return Q(r"두 행렬 $A=%s$, $B=%s$에 대하여 행렬 $AB$의 $(%d,%d)$ 성분은?"
             % (pmat(Am), pmat(Bm), i + 1, j + 1), A(R[i][j]),
             r"$(%d,%d)$ 성분은 $%d\times%d+%d\times%d=%d$."
             % (i + 1, j + 1, Am[i][0], Bm[0][j], Am[i][1], Bm[1][j], R[i][j]))

def h1_q9(rng):
    n = rng.randint(4, 8)
    return Q(r"$_{%d}\mathrm{P}_2$의 값은?" % n, A(n * (n - 1)), r"$%d\times%d=%d$." % (n, n - 1, n * (n - 1)))

def h1_q10(rng):
    n = rng.randint(4, 9)
    ans = n * (n - 1) // 2
    return Q(r"$_{%d}\mathrm{C}_2$의 값은?" % n, A(ans), r"$\dfrac{%d\times%d}{2}=%d$." % (n, n - 1, ans))

def h1_q11(rng):
    while True:
        Aset = sorted(rng.sample(range(1, 8), 4))
        Bset = sorted(rng.sample(range(1, 8), rng.choice([3, 4])))
        inter = sorted(set(Aset) & set(Bset))
        if inter:
            break
    return Q(r"두 집합 $A=%s$, $B=%s$에 대하여 $A\cap B$의 모든 원소의 합은?"
             % (set_tex(Aset), set_tex(Bset)), A(sum(inter)),
             r"$A\cap B=%s$이므로 합은 $%d$." % (set_tex(inter), sum(inter)))

def h1_q12(rng):
    N = rng.choice([6, 8, 10, 12, 16, 18])
    divs = [d for d in range(1, N + 1) if N % d == 0]
    ans = sum(divs)
    return Q(r"전체집합 $U=\{1,\,2,\,\cdots,\,20\}$에서 조건 `$x$는 $%d$의 약수'의 진리집합의 모든 원소의 합은?" % N,
             A(ans), r"진리집합은 $%s$이므로 합은 $%d$." % (set_tex(divs), ans))

def h1_q13(rng):
    aa, b, k = rng.randint(2, 3), rng.randint(1, 3), rng.randint(1, 2)
    m = aa * k + b
    return Q(r"함수 $f(x)=%s$에 대하여 $f(f(%d))$의 값은?" % (poly_tex([aa, b]), k), A(aa * m + b),
             r"$f(%d)=%d$, $f(%d)=%d$." % (k, m, m, aa * m + b))

def h1_q14(rng):
    aa, x0, b = rng.randint(2, 4), rng.randint(2, 5), rng.randint(1, 5)
    v = aa * x0 - b
    return Q(r"함수 $f(x)=%s$의 역함수를 $f^{-1}$라 할 때, $f^{-1}(%d)$의 값은?"
             % (poly_tex([aa, -b]), v), A(x0), r"$%dx-%d=%d$에서 $x=%d$." % (aa, b, v, x0))

def h1_q15(rng):
    p = rng.choice([-2, -1, 1, 2, 3])
    qv = rng.choice([-3, -2, -1, 1, 2, 3])
    k = rng.choice([1, 2, 3])
    return Q(r"유리함수 $y=\dfrac{%d}{x%+d}%+d$의 그래프의 두 점근선의 교점의 좌표가 $(a,\,b)$일 때, $a+b$의 값은?"
             % (k, -p, qv),
             A(p + qv),
             r"점근선은 $x=%d$, $y=%d$이므로 교점은 $(%d,\,%d)$, $a+b=%d$." % (p, qv, p, qv, p + qv))

def h1_q16(rng):
    aa = rng.choice([-3, -2, -1, 1, 2, 3, 4])
    b = rng.randint(-2, 3)
    return Q(r"무리함수 $y=\sqrt{x%+d}%s$의 정의역이 $\{x\mid x\geq a\}$일 때, $a$의 값은?"
             % (-aa, term(b, "", False)),
             A(aa), r"$x%+d\geq0$에서 $x\geq%d$이므로 $a=%d$." % (-aa, aa, aa))

def h1_q17(rng):
    dx, dy, dist = rng.choice([(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 6, 10), (9, 12, 15)])
    x1, y1 = rng.randint(-2, 2), rng.randint(-2, 2)
    return Q(r"두 점 $(%d,\,%d)$, $(%d,\,%d)$ 사이의 거리는?" % (x1, y1, x1 + dx, y1 + dy),
             A(dist), r"$\sqrt{%d^2+%d^2}=%d$." % (dx, dy, dist))

def h1_q18(rng):
    mm = rng.choice([-3, -2, 2, 3, 4])
    x1, y1 = rng.randint(1, 3), rng.randint(-2, 4)
    ans = y1 - mm * x1
    return Q(r"기울기가 $%d$이고 점 $(%d,\,%d)$을 지나는 직선의 $y$절편은?" % (mm, x1, y1),
             A(ans), r"$y=%d(x-%d)%s$이므로 $y$절편은 $%d$." % (mm, x1, term(y1, "", False), ans))

def h1_q19(rng):
    h = rng.choice([-2, -1, 1, 2]); kk = rng.choice([-2, -1, 1, 2])
    r = rng.randint(2, 4)
    cc = h * h + kk * kk - r * r
    eq = "x^2+y^2" + term(-2 * h, "x", False) + term(-2 * kk, "y", False) + (term(cc, "", False) if cc else "")
    return Q(r"원 $%s=0$의 반지름의 길이는?" % eq, A(r),
             r"$(x%+d)^2+(y%+d)^2=%d$이므로 반지름은 $%d$." % (-h, -kk, r * r, r))

def h1_q20(rng):
    p = rng.choice([-3, -2, -1, 1, 2, 3])
    qv = rng.choice([-3, -2, -1, 1, 2, 3])
    mode, img = rng.choice([("$x$축", (p, -qv)), ("$y$축", (-p, qv)), ("원점", (-p, -qv))])
    return Q(r"점 $(%d,\,%d)$을 %s에 대하여 대칭이동한 점의 좌표가 $(a,\,b)$일 때, $a+b$의 값은?" % (p, qv, mode),
             A(img[0] + img[1]),
             r"%s 대칭이동에 의하여 $(%d,\,%d)$이므로 $a+b=%d$." % (mode, img[0], img[1], img[0] + img[1]))

def h1_q21(rng):
    aa = rng.choice([-4, -3, -2, 2, 3, 4])
    b = -1 - aa
    ptex = "x^3" + term(aa, "x", False) + "+b"
    return Q(r"다항식 $%s$이 $x-1$로 나누어떨어질 때, 상수 $b$의 값은?" % ptex, A(b),
             r"인수정리에 의하여 $P(1)=1%+d+b=0$이므로 $b=%d$." % (aa, b))

def h1_q22(rng):
    a, b = rng.randint(1, 3), rng.randint(1, 3)
    c, d = rng.randint(1, 3), rng.choice([-3, -2, -1, 1, 2, 3])
    re, im = a * c - b * d, a * d + b * c
    which, ans = rng.choice([("실수부", re), ("허수부", im)])
    return Q(r"복소수 $(%d+%di)(%d%+di)$의 %s는? (단, $i=\sqrt{-1}$)" % (a, b, c, d, which),
             A(ans),
             r"$(%d+%di)(%d%+di)=%d%+di$이므로 %s는 $%d$." % (a, b, c, d, re, im, which, ans))

def h1_q23(rng):
    k = rng.randint(2, 5)
    return Q(r"$x>0$일 때, $x+\dfrac{%d}{x}$의 최솟값은?" % (k * k), A(2 * k),
             r"산술평균과 기하평균의 관계에서 $x+\dfrac{%d}{x}\geq2\sqrt{%d}=%d$." % (k * k, k * k, 2 * k))

def h1_q24(rng):
    a, b = rng.randint(1, 4), rng.randint(1, 4)
    s, t = a + b, -a + 2 * b
    return Q(r"등식 $a(x-1)+b(x+2)=%s$이 $x$에 대한 항등식일 때, $a$의 값은?" % poly_tex([s, t]),
             A(a),
             r"$(a+b)x+(-a+2b)=%s$에서 $a+b=%d$, $-a+2b=%d$이므로 $a=%d$, $b=%d$." % (poly_tex([s, t]), s, t, a, b))

def h1_q25(rng):
    n, ans = rng.choice([(5, 10), (6, 20), (7, 35)])
    return Q(r"$_{%d}\mathrm{C}_3$의 값은?" % n, A(ans),
             r"$\dfrac{%d\times%d\times%d}{3!}=%d$." % (n, n - 1, n - 2, ans))

def h1_q26(rng):
    x1, y1 = rng.randint(-3, 3), rng.randint(-3, 3)
    x2 = x1 + 2 * rng.randint(1, 3)
    y2 = y1 + 2 * rng.choice([-2, -1, 1, 2])
    mx, my = (x1 + x2) // 2, (y1 + y2) // 2
    return Q(r"두 점 $(%d,\,%d)$, $(%d,\,%d)$을 이은 선분의 중점의 좌표가 $(a,\,b)$일 때, $a+b$의 값은?"
             % (x1, y1, x2, y2),
             A(mx + my),
             r"중점은 $(%d,\,%d)$이므로 $a+b=%d$." % (mx, my, mx + my))

def h1_q27(rng):
    while True:
        x1, x2 = rng.randint(-4, 4), rng.randint(-4, 8)
        m, n = rng.choice([(1, 2), (2, 1), (1, 3), (3, 1)])
        if x1 != x2 and (m * x2 + n * x1) % (m + n) == 0:
            break
    ans = (m * x2 + n * x1) // (m + n)
    return Q(r"수직선 위의 두 점 $\mathrm{A}(%d)$, $\mathrm{B}(%d)$에 대하여 선분 $\mathrm{AB}$를 $%d:%d$로 내분하는 점의 좌표는?"
             % (x1, x2, m, n), A(ans),
             r"$\dfrac{%d\times%d+%d\times%d}{%d+%d}=%d$." % (m, x2, n, x1, m, n, ans))

def h1_q28(rng):
    mm = rng.choice([2, 3, -2, 4])
    ans = Fraction(-1, mm)
    return Q(r"직선 $y=%dx+1$에 수직인 직선의 기울기는?" % mm, A(ans),
             r"수직인 두 직선의 기울기의 곱은 $-1$이므로 $%s$." % S(ans))

def h1_q29(rng):
    r = rng.randint(2, 4)
    return Q(r"원 $x^2+y^2=%d$과 직선 $y=k$가 만나지 않도록 하는 자연수 $k$의 최솟값은?" % (r * r),
             A(r + 1), r"만나지 않으려면 $|k|>%d$이어야 하므로 자연수 $k$의 최솟값은 $%d$." % (r, r + 1))

def h1_q30(rng):
    n = rng.randint(3, 6)
    return Q("원소의 개수가 $%d$인 집합의 부분집합의 개수는?" % n, A(2 ** n),
             r"$2^{%d}=%d$." % (n, 2 ** n))

HIGH1 = [h1_q1, h1_q2, h1_q3, h1_q4, h1_q5, h1_q6, h1_q7, h1_q8, h1_q9, h1_q10,
         h1_q11, h1_q12, h1_q13, h1_q14, h1_q15, h1_q16, h1_q17, h1_q18, h1_q19, h1_q20,
         h1_q21, h1_q22, h1_q23, h1_q24, h1_q25, h1_q26, h1_q27, h1_q28, h1_q29, h1_q30]

# ==========================================================================
#  고등학교 2학년 (30문항 템플릿)
# ==========================================================================

def h2_q1(rng):
    if rng.random() < 0.5:
        p, q = rng.randint(2, 4), rng.randint(2, 4)
        return Q(r"$2^%d\times2^%d$의 값은?" % (p, q), A(2 ** (p + q)),
                 r"$2^{%d+%d}=2^{%d}=%d$." % (p, q, p + q, 2 ** (p + q)))
    p, q = rng.choice([(2, 3), (3, 2), (2, 4), (4, 2), (3, 3)])
    return Q(r"$\left(2^%d\right)^%d$의 값은?" % (p, q), A(2 ** (p * q)),
             r"$2^{%d\times%d}=2^{%d}=%d$." % (p, q, p * q, 2 ** (p * q)))

def h2_q2(rng):
    p, q = rng.randint(2, 5), rng.randint(2, 3)
    return Q(r"$\log_2 %d+\log_3 %d$의 값은?" % (2 ** p, 3 ** q), A(p + q),
             r"$\log_2 2^{%d}+\log_3 3^{%d}=%d+%d=%d$." % (p, q, p, q, p + q))

def h2_q3(rng):
    base, xt, yt, prod, k = rng.choice([
        (2, "6", r"\dfrac{2}{3}", 4, 2), (2, "12", r"\dfrac{4}{3}", 16, 4),
        (3, "6", r"\dfrac{9}{2}", 27, 3), (2, "10", r"\dfrac{8}{5}", 16, 4),
        (3, "12", r"\dfrac{9}{4}", 27, 3)])
    return Q(r"$\log_%d %s+\log_%d %s$의 값은?" % (base, xt, base, yt), A(k),
             r"$\log_%d\!\left(%s\times%s\right)=\log_%d %d=%d$." % (base, xt, yt, base, prod, k))

def h2_q4(rng):
    base = rng.choice([2, 3, 5])
    k = rng.randint(2, 4) if base != 5 else rng.randint(2, 3)
    return Q(r"방정식 $%d^{x-1}=%d$의 해 $x$의 값은?" % (base, base ** k), A(k + 1),
             r"$%d^{x-1}=%d^{%d}$에서 $x-1=%d$, $x=%d$." % (base, base, k, k, k + 1))

def h2_q5(rng):
    base = rng.choice([2, 3])
    b = rng.randint(1, 3)
    cc = rng.randint(2, 3)
    ans = b + base ** cc
    return Q(r"방정식 $\log_%d(x-%d)=%d$의 해 $x$의 값은?" % (base, b, cc), A(ans),
             r"$x-%d=%d^{%d}=%d$에서 $x=%d$." % (b, base, cc, base ** cc, ans))

def h2_q6(rng):
    expr, ans = rng.choice([
        (r"\sin\dfrac{\pi}{6}+\cos\dfrac{\pi}{3}", Fraction(1)),
        (r"\sin\dfrac{\pi}{4}\times\cos\dfrac{\pi}{4}", Fraction(1, 2)),
        (r"\tan\dfrac{\pi}{4}+\cos\dfrac{\pi}{3}", Fraction(3, 2)),
        (r"\sin\dfrac{\pi}{2}+\cos\pi", Fraction(0)),
        (r"\tan\dfrac{\pi}{4}-\sin\dfrac{\pi}{6}", Fraction(1, 2))])
    return Q("$%s$의 값은?" % expr, A(ans),
             r"특수각의 삼각함수 값에서 $%s=%s$." % (expr, S(ans)))

def h2_q7(rng):
    Aa = rng.randint(2, 4)
    B = rng.choice([1, 2, 3])
    cc = rng.randint(-1, 3)
    ans = cc - Aa
    bt = "" if B == 1 else str(B)
    return Q(r"함수 $y=%d\sin %sx%s$의 최솟값은?" % (Aa, bt, term(cc, "", False) if cc else ""),
             A(ans),
             r"$-1\leq\sin %sx\leq1$이므로 최솟값은 $%d%+d=%d$." % (bt, -Aa, cc, ans))

def h2_q8(rng):
    p, q, r = rng.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)])
    if rng.random() < 0.5:
        ans = Fraction(q, r)
        return Q(r"$\theta$가 예각이고 $\sin\theta=\dfrac{%d}{%d}$일 때, $\cos\theta$의 값은?" % (p, r),
                 A(ans), r"$\cos\theta=\sqrt{1-\left(\dfrac{%d}{%d}\right)^2}=%s$." % (p, r, S(ans)))
    ans = Fraction(p, q)
    return Q(r"$\theta$가 예각이고 $\sin\theta=\dfrac{%d}{%d}$일 때, $\tan\theta$의 값은?" % (p, r),
             A(ans), r"$\cos\theta=\dfrac{%d}{%d}$이므로 $\tan\theta=%s$." % (q, r, S(ans)))

def h2_q9(rng):
    a1, d, n = rng.randint(1, 5), rng.randint(2, 5), rng.randint(8, 12)
    ans = a1 + (n - 1) * d
    return Q(r"첫째항이 $%d$, 공차가 $%d$인 등차수열의 제$%d$항은?" % (a1, d, n), A(ans),
             r"$a_{%d}=%d+%d\times%d=%d$." % (n, a1, n - 1, d, ans))

def h2_q10(rng):
    n = rng.choice([10, 12, 15, 20])
    return Q(r"$1+2+3+\cdots+%d$의 값은?" % n, A(n * (n + 1) // 2),
             r"$\dfrac{%d\times%d}{2}=%d$." % (n, n + 1, n * (n + 1) // 2))

def h2_q11(rng):
    a1 = rng.choice([1, 2, 3]); r = rng.choice([2, 3]); n = rng.choice([4, 5])
    ans = a1 * r ** (n - 1)
    return Q(r"첫째항이 $%d$, 공비가 $%d$인 등비수열의 제$%d$항은?" % (a1, r, n), A(ans),
             r"$a_{%d}=%d\times%d^{%d}=%d$." % (n, a1, r, n - 1, ans))

def h2_q12(rng):
    if rng.random() < 0.5:
        k = rng.choice([5, 6])
        terms = "+".join(str(2 ** i) for i in range(1, k + 1))
        ans = 2 ** (k + 1) - 2
        return Q(r"$%s$의 값은?" % terms, A(ans),
                 r"공비 $2$인 등비수열의 합: $\dfrac{2(2^{%d}-1)}{2-1}=%d$." % (k, ans))
    return Q(r"$1+3+9+27+81$의 값은?", A(121),
             r"공비 $3$인 등비수열의 합: $\dfrac{3^5-1}{3-1}=121$.")

def h2_q13(rng):
    aa, b, n = rng.randint(2, 3), rng.randint(1, 3), rng.randint(5, 8)
    ans = aa * n * (n + 1) // 2 + b * n
    return Q(r"$\displaystyle\sum_{k=1}^{%d}(%dk%+d)$의 값은?" % (n, aa, b), A(ans),
             r"$%d\times\dfrac{%d\times%d}{2}+%d\times%d=%d$." % (aa, n, n + 1, b, n, ans))

def h2_q14(rng):
    aa = rng.randint(2, 6)
    return Q(r"$\displaystyle\lim_{x\to %d}\frac{x^2-%d}{x-%d}$의 값은?" % (aa, aa * aa, aa),
             A(2 * aa), r"$\displaystyle\lim_{x\to%d}(x+%d)=%d$." % (aa, aa, 2 * aa))

def h2_q15(rng):
    cc = rng.randint(2, 5)
    return Q(r"$\displaystyle\lim_{x\to\infty}\frac{%dx^2+x}{x^2+1}$의 값은?" % cc, A(cc),
             r"분모·분자를 $x^2$으로 나누면 극한값은 $%d$." % cc)

def h2_q16(rng):
    aa = rng.randint(1, 3); k = rng.randint(1, 3)
    ft = "x^3" if aa == 1 else "%dx^3" % aa
    return Q(r"함수 $f(x)=%s$에 대하여 $f'(%d)$의 값은?" % (ft, k), A(3 * aa * k * k),
             r"$f'(x)=%dx^2$이므로 $f'(%d)=%d$." % (3 * aa, k, 3 * aa * k * k))

def h2_q17(rng):
    b = rng.randint(2, 6); t = rng.randint(1, 3)
    ans = 2 * t - b
    return Q(r"곡선 $y=%s$ 위의 $x=%d$인 점에서의 접선의 기울기는?" % (poly_tex([1, -b, 0]), t),
             A(ans), r"$y'=%s$이므로 $x=%d$에서 기울기는 $%d$." % (poly_tex([2, -b]), t, ans))

def h2_q18(rng):
    aa = rng.randint(1, 2)
    ans = 2 * aa ** 3
    return Q(r"함수 $f(x)=%s$의 극댓값은?" % poly_tex([1, 0, -3 * aa * aa, 0]), A(ans),
             r"$f'(x)=3x^2-%d=0$에서 $x=\pm%d$, 극댓값은 $f(-%d)=%d$." % (3 * aa * aa, aa, aa, ans))

def h2_q19(rng):
    b = rng.randint(2, 3); cc = rng.randint(0, 3)
    ans = b ** 3 + cc * b
    integ = poly_tex([3, 0, cc]) if cc else "3x^2"
    return Q(r"$\displaystyle\int_0^%d (%s)\,dx$의 값은?" % (b, integ), A(ans),
             r"$\left[%s\right]_0^%d=%d$." % (poly_tex([1, 0, cc, 0]) if cc else "x^3", b, ans))

def h2_q20(rng):
    aa = rng.randint(0, 2); b = rng.randint(aa + 1, 4)
    ans = (b * b + b) - (aa * aa + aa)
    return Q(r"$\displaystyle\int_%d^%d (2x+1)\,dx$의 값은?" % (aa, b), A(ans),
             r"$\left[x^2+x\right]_%d^%d=%d-%d=%d$." % (aa, b, b * b + b, aa * aa + aa, ans))

def h2_q21(rng):
    n, N, ans = rng.choice([(3, 8, 2), (3, 27, 3), (4, 16, 2), (3, 64, 4), (4, 81, 3), (5, 32, 2)])
    return Q(r"$\sqrt[%d]{%d}$의 값은?" % (n, N), A(ans),
             r"$%d^%d=%d$이므로 $\sqrt[%d]{%d}=%d$." % (ans, n, N, n, N, ans))

def h2_q22(rng):
    N, ans = rng.choice([(20, "1.3010"), (200, "2.3010"), (2000, "3.3010")])
    k = len(str(N)) - 1
    return Q(r"$\log 2=0.3010$일 때, $\log %d$의 값은?" % N, "$%s$" % ans,
             r"$\log %d=\log 2+%d=%s$." % (N, k, ans))

def h2_q23(rng):
    aa = rng.randint(2, 4); b = rng.randint(-1, 3)
    return Q(r"함수 $y=%d\sin x%s$의 최댓값은?" % (aa, term(b, "", False) if b else ""),
             A(aa + b),
             r"$-1\leq\sin x\leq1$이므로 최댓값은 $%d%+d=%d$." % (aa, b, aa + b))

def h2_q24(rng):
    expr, ans, why = rng.choice([
        (r"\sin 150^\circ", r"$\frac{1}{2}$", r"\sin(180^\circ-30^\circ)=\sin 30^\circ"),
        (r"\cos 120^\circ", r"$-\frac{1}{2}$", r"\cos(180^\circ-60^\circ)=-\cos 60^\circ"),
        (r"\tan 135^\circ", "$-1$", r"\tan(180^\circ-45^\circ)=-\tan 45^\circ"),
        (r"\sin 210^\circ", r"$-\frac{1}{2}$", r"\sin(180^\circ+30^\circ)=-\sin 30^\circ"),
        (r"\cos 300^\circ", r"$\frac{1}{2}$", r"\cos(360^\circ-60^\circ)=\cos 60^\circ")])
    return Q("$%s$의 값은?" % expr, ans, r"$%s=%s$." % (why, ans.strip("$")))

def h2_q25(rng):
    a = rng.randint(1, 6)
    b = a + 2 * rng.randint(1, 5)
    return Q(r"세 수 $%d,\ x,\ %d$가 이 순서대로 등차수열을 이룰 때, $x$의 값은?" % (a, b),
             A((a + b) // 2),
             r"등차중항이므로 $x=\dfrac{%d+%d}{2}=%d$." % (a, b, (a + b) // 2))

def h2_q26(rng):
    a, b, ans = rng.choice([(2, 8, 4), (3, 12, 6), (4, 9, 6), (2, 18, 6), (5, 20, 10), (3, 48, 12)])
    return Q(r"세 양수 $%d,\ x,\ %d$가 이 순서대로 등비수열을 이룰 때, $x$의 값은?" % (a, b),
             A(ans), r"등비중항이므로 $x^2=%d\times%d=%d$, $x=%d$." % (a, b, a * b, ans))

def h2_q27(rng):
    p, q = rng.randint(3, 12), rng.randint(3, 12)
    c1, c2 = rng.randint(2, 3), rng.randint(2, 3)
    n = rng.choice([10, 20])
    ans = c1 * p + c2 * q
    qt = (r"두 수열 $\{a_n\}$, $\{b_n\}$이 다음 조건을 만족시킨다." + "\n"
          + r"\begin{conditionbox}" + "\n"
          + r"(가)\ $\displaystyle\sum_{k=1}^{%d}a_k=%d$\par" % (n, p) + "\n"
          + r"(나)\ $\displaystyle\sum_{k=1}^{%d}b_k=%d$" % (n, q) + "\n"
          + r"\end{conditionbox}" + "\n"
          + r"$\displaystyle\sum_{k=1}^{%d}(%da_k+%db_k)$의 값은?" % (n, c1, c2))
    return Q(qt, A(ans), r"$%d\times%d+%d\times%d=%d$." % (c1, p, c2, q, ans))

def h2_q28(rng):
    t = rng.randint(1, 2); mm = rng.randint(2, 3); cc = rng.randint(-2, 2)
    ans = mm * t + cc - t
    return Q(r"함수 $f(x)=\begin{cases} x+a & (x<%d) \\ %s & (x\geq%d) \end{cases}$가 "
             r"실수 전체의 집합에서 연속일 때, $a$의 값은?" % (t, poly_tex([mm, cc]), t),
             A(ans),
             r"$x=%d$에서 연속이려면 $%d+a=%d$이므로 $a=%d$." % (t, t, mm * t + cc, ans))

def h2_q29(rng):
    aa = rng.randint(0, 2); b = rng.randint(aa + 1, 4)
    return Q(r"함수 $f(x)=x^2$에서 $x$의 값이 $%d$에서 $%d$까지 변할 때의 평균변화율은?" % (aa, b),
             A(aa + b),
             r"$\dfrac{%d-%d}{%d-%d}=%d$." % (b * b, aa * aa, b, aa, aa + b))

def h2_q30(rng):
    p = rng.randint(1, 3)
    return Q(r"함수 $f(x)=%s$이 극소가 되는 $x$의 값은?" % poly_tex([1, -3 * p, 0, 0]),
             A(2 * p),
             r"$f'(x)=3x^2-%dx=3x(x-%d)$이므로 $x=%d$에서 극소." % (6 * p, 2 * p, 2 * p))

HIGH2 = [h2_q1, h2_q2, h2_q3, h2_q4, h2_q5, h2_q6, h2_q7, h2_q8, h2_q9, h2_q10,
         h2_q11, h2_q12, h2_q13, h2_q14, h2_q15, h2_q16, h2_q17, h2_q18, h2_q19, h2_q20,
         h2_q21, h2_q22, h2_q23, h2_q24, h2_q25, h2_q26, h2_q27, h2_q28, h2_q29, h2_q30]

# ==========================================================================
#  고등학교 3학년 (30문항 템플릿)
# ==========================================================================

def h3_q1(rng):
    base, rt, k = rng.choice([(2, 2, 2), (3, 2, 2), (2, 3, 3), (5, 2, 2), (3, 3, 3)])
    return Q(r"$\left(%d^{\sqrt{%d}}\right)^{\sqrt{%d}}$의 값은?" % (base, rt, rt), A(base ** k),
             r"$%d^{\sqrt{%d}\times\sqrt{%d}}=%d^{%d}=%d$." % (base, rt, rt, base, k, base ** k))

def h3_q2(rng):
    tex, ans, mid = rng.choice([
        (r"\log_2 3\times\log_3 4", 2, r"\log_2 4"),
        (r"\log_2 3\times\log_3 8", 3, r"\log_2 8"),
        (r"\log_3 5\times\log_5 9", 2, r"\log_3 9"),
        (r"\log_2 5\times\log_5 16", 4, r"\log_2 16"),
        (r"\log_5 2\times\log_2 25", 2, r"\log_5 25")])
    return Q("$%s$의 값은?" % tex, A(ans),
             r"로그의 밑 변환에 의하여 $%s=%s=%d$." % (tex, mid, ans))

def h3_q3(rng):
    n = rng.choice([2, 3, 4])
    ans = Fraction(1, n * n - 1)
    return Q(r"$\sin\theta=\dfrac{1}{%d}$일 때, $\tan^2\theta$의 값은?" % n, A(ans),
             r"$\cos^2\theta=\dfrac{%d}{%d}$이므로 $\tan^2\theta=%s$." % (n * n - 1, n * n, S(ans)))

def h3_q4(rng):
    Aang = rng.choice([30, 90])
    av = rng.choice([4, 6, 8])
    ans = av if Aang == 30 else av // 2
    return Q(r"삼각형 $\mathrm{ABC}$에서 $a=%d$, $A=%d^\circ$일 때, 외접원의 반지름의 길이 $R$는?"
             % (av, Aang), A(ans),
             r"사인법칙에서 $2R=\dfrac{%d}{\sin %d^\circ}=%d$, $R=%d$." % (av, Aang, 2 * ans, ans))

def h3_q5(rng):
    b, cc = rng.choice([(3, 5), (2, 3), (4, 5), (3, 8), (5, 8)])
    v = b * b + cc * cc - b * cc
    return Q(r"삼각형 $\mathrm{ABC}$에서 $b=%d$, $c=%d$, $A=60^\circ$일 때, $a^2$의 값은?" % (b, cc),
             A(v),
             r"코사인법칙에서 $a^2=%d+%d-2\times%d\times%d\times\dfrac{1}{2}=%d$."
             % (b * b, cc * cc, b, cc, v))

def h3_q6(rng):
    d = rng.randint(2, 4); a1 = rng.randint(1, 4)
    m = rng.choice([2, 3]); n = rng.choice([6, 7, 8]); k = rng.choice([10, 12])
    am, an = a1 + (m - 1) * d, a1 + (n - 1) * d
    ans = a1 + (k - 1) * d
    q = (r"등차수열 $\{a_n\}$이 다음 조건을 만족시킨다." + "\n"
         + r"\begin{conditionbox}" + "\n"
         + r"(가)\ $a_%d=%d$\par" % (m, am) + "\n"
         + r"(나)\ $a_%d=%d$" % (n, an) + "\n"
         + r"\end{conditionbox}" + "\n"
         + r"$a_{%d}$의 값은?" % k)
    return Q(q, A(ans),
             r"$%dd=%d$에서 $d=%d$, $a_1=%d$이므로 $a_{%d}=%d+%d\times%d=%d$."
             % (n - m, an - am, d, a1, k, a1, k - 1, d, ans))

def h3_q7(rng):
    n = rng.choice([5, 6, 7, 10])
    ans = n * (n + 1) * (2 * n + 1) // 6
    return Q(r"$\displaystyle\sum_{k=1}^{%d}k^2$의 값은?" % n, A(ans),
             r"$\dfrac{%d\times%d\times%d}{6}=%d$." % (n, n + 1, 2 * n + 1, ans))

def h3_q8(rng):
    a1 = rng.randint(1, 3); cc = rng.choice([1, 2, 3])
    k = rng.choice([4, 5])
    ans = a1 + cc * (k * (k - 1) // 2)
    q = (r"수열 $\{a_n\}$이 다음 조건을 만족시킨다." + "\n"
         + r"\begin{conditionbox}" + "\n"
         + r"(가)\ $a_1=%d$\par" % a1 + "\n"
         + r"(나)\ $a_{n+1}=a_n+%dn$ \ ($n\geq1$)" % cc + "\n"
         + r"\end{conditionbox}" + "\n"
         + r"$a_%d$의 값은?" % k)
    return Q(q, A(ans),
             r"$a_%d=%d+%d\times(%s)=%d$." % (k, a1, cc, "+".join(str(i) for i in range(1, k)), ans))

def h3_q9(rng):
    aa = rng.choice([1, 2, 3])
    return Q(r"$\displaystyle\lim_{x\to %d}\frac{x^3-%d}{x-%d}$의 값은?" % (aa, aa ** 3, aa),
             A(3 * aa * aa), r"$\displaystyle\lim_{x\to%d}(x^2+%dx+%d)=%d$." % (aa, aa, aa * aa, 3 * aa * aa))

def h3_q10(rng):
    p = rng.randint(2, 4)
    ans = p * p + 2 * p
    return Q(r"함수 $f(x)=\begin{cases}\dfrac{x^2-a}{x-%d} & (x\neq %d)\\[2mm] b & (x=%d)\end{cases}$가 "
             r"실수 전체의 집합에서 연속일 때, $a+b$의 값은?" % (p, p, p), A(ans),
             r"연속이려면 $a=%d$이고 $b=\displaystyle\lim_{x\to%d}(x+%d)=%d$이므로 $a+b=%d$."
             % (p * p, p, p, 2 * p, ans))

def h3_q11(rng):
    c2, c1, c0 = rng.randint(-4, 4), rng.randint(-4, 4), rng.randint(-3, 3)
    k = rng.randint(1, 2)
    ans = 3 * k * k + 2 * c2 * k + c1
    return Q(r"함수 $f(x)=%s$에 대하여 $f'(%d)$의 값은?" % (poly_tex([1, c2, c1, c0]), k),
             A(ans), r"$f'(x)=%s$이므로 $f'(%d)=%d$." % (poly_tex([3, 2 * c2, c1]), k, ans))

def h3_q12(rng):
    if rng.random() < 0.5:
        t = rng.choice([1, 2])
        ans = -2 * t ** 3
        return Q(r"곡선 $y=x^3$ 위의 점 $(%d,\,%d)$에서의 접선의 $y$절편은?" % (t, t ** 3),
                 A(ans),
                 r"기울기는 $3\times%d^2=%d$이므로 접선은 $y=%dx%+d$, $y$절편은 $%d$."
                 % (t, 3 * t * t, 3 * t * t, ans, ans))
    t = rng.choice([1, 2, 3])
    ans = -t * t
    return Q(r"곡선 $y=x^2$ 위의 점 $(%d,\,%d)$에서의 접선의 $y$절편은?" % (t, t * t),
             A(ans),
             r"기울기는 $2\times%d=%d$이므로 접선은 $y=%dx%+d$, $y$절편은 $%d$."
             % (t, 2 * t, 2 * t, ans, ans))

def h3_q13(rng):
    aa = rng.randint(1, 3)
    ans = -2 * aa ** 3
    return Q(r"함수 $f(x)=%s$의 극솟값은?" % poly_tex([1, 0, -3 * aa * aa, 0]), A(ans),
             r"$f'(x)=3x^2-%d=0$에서 $x=\pm%d$, $x=%d$에서 극소이고 $f(%d)=%d$."
             % (3 * aa * aa, aa, aa, aa, ans))

def h3_q14(rng):
    cc = rng.choice([3, 6, 9, 12]); t0 = rng.choice([2, 3])
    ans = 3 * t0 * t0 - cc
    return Q(r"수직선 위를 움직이는 점 $\mathrm{P}$의 시각 $t$에서의 위치가 $x=%s$일 때, "
             r"$t=%d$에서의 속도는?" % (poly_tex([1, 0, -cc, 0], "t"), t0), A(ans),
             r"$v=\dfrac{dx}{dt}=%s$이므로 $t=%d$에서 $v=%d$." % (poly_tex([3, 0, -cc], "t"), t0, ans))

def h3_q15(rng):
    cc = rng.randint(1, 4)
    return Q(r"$\displaystyle\int_0^1 (4x^3%+d)\,dx$의 값은?" % cc, A(1 + cc),
             r"$\left[x^4%+dx\right]_0^1=1%+d=%d$." % (cc, cc, 1 + cc))

def h3_q16(rng):
    if rng.random() < 0.5:
        return Q(r"곡선 $y=x^2$과 $x$축 및 직선 $x=3$으로 둘러싸인 부분의 넓이는?", A(9),
                 r"$\displaystyle\int_0^3 x^2\,dx=\left[\dfrac{x^3}{3}\right]_0^3=9$.")
    b = rng.choice([2, 3])
    return Q(r"곡선 $y=3x^2$과 $x$축 및 직선 $x=%d$로 둘러싸인 부분의 넓이는?" % b, A(b ** 3),
             r"$\displaystyle\int_0^%d 3x^2\,dx=\left[x^3\right]_0^%d=%d$." % (b, b, b ** 3))

def h3_q17(rng):
    mm = rng.choice([1, 2, 3]); nn = rng.choice([4, 5, 6])
    p, q = rng.randint(1, 8), rng.randint(1, 8)
    qt = (r"함수 $f(x)$가 다음 조건을 만족시킨다." + "\n"
          + r"\begin{conditionbox}" + "\n"
          + r"(가)\ $\displaystyle\int_0^%d f(x)\,dx=%d$\par" % (mm, p) + "\n"
          + r"(나)\ $\displaystyle\int_%d^%d f(x)\,dx=%d$" % (mm, nn, q) + "\n"
          + r"\end{conditionbox}" + "\n"
          + r"$\displaystyle\int_0^%d f(x)\,dx$의 값은?" % nn)
    return Q(qt, A(p + q),
             r"정적분의 성질에 의하여 $%d+%d=%d$." % (p, q, p + q))

def h3_q18(rng):
    p = rng.randint(1, 2)
    ans = 3 * p * p
    return Q(r"함수 $f(x)=x^3%+dx^2+ax$가 실수 전체의 집합에서 증가하도록 하는 실수 $a$의 최솟값은?"
             % (3 * p), A(ans),
             r"$f'(x)=3x^2%+dx+a\geq0$이 항상 성립하려면 판별식 $%d-3a\leq0$, 즉 $a\geq%d$."
             % (6 * p, 9 * p * p, ans))

def h3_q19(rng):
    base = rng.choice([2, 3]); cc = rng.randint(1, 4)
    d = rng.choice([0, 1]); e = rng.randint(1, 2)
    x0 = base ** (e + d) - cc
    ftex = r"y=\log_%d(x+%d)" % (base, cc) + ("" if d == 0 else "-1")
    return Q(r"곡선 $%s$이 점 $(a,\,%d)$을 지날 때, $a$의 값은?" % (ftex, e), A(x0),
             r"$\log_%d(a+%d)=%d$에서 $a+%d=%d^%d=%d$, $a=%d$."
             % (base, cc, e + d, cc, base, e + d, base ** (e + d), x0))

def h3_q20(rng):
    aa = rng.choice([2, 3])
    ans = -2 * aa ** 3
    return Q(r"함수 $f(x)=\displaystyle\int_0^x (3t^2-%d)\,dt$의 극솟값은?" % (3 * aa * aa),
             A(ans),
             r"$f(x)=x^3-%dx$, $f'(x)=3x^2-%d=0$에서 $x=\pm%d$. $x=%d$에서 극소이고 $f(%d)=%d$."
             % (3 * aa * aa, 3 * aa * aa, aa, aa, aa, ans))

def h3_q21(rng):
    k = rng.randint(2, 5)
    return Q(r"방정식 $4^x=2^{x+%d}$의 해 $x$의 값은?" % k, A(k),
             r"$2^{2x}=2^{x+%d}$에서 $2x=x+%d$, $x=%d$." % (k, k, k))

def h3_q22(rng):
    base, g, cc, x = rng.choice([(2, 2, 3, 4), (2, 7, 3, 8), (3, 2, 1, 3), (2, 6, 4, 8), (2, 3, 2, 4)])
    return Q(r"방정식 $\log_%d x+\log_%d(x-%d)=%d$의 해 $x$의 값은?" % (base, base, g, cc), A(x),
             r"$x(x-%d)=%d^%d=%d$에서 $x=%d$ (단, $x>%d$)." % (g, base, cc, base ** cc, x, g))

def h3_q23(rng):
    b, cc, ans = rng.choice([(4, 6, 6), (8, 5, 10), (6, 6, 9), (8, 7, 14), (4, 10, 10)])
    return Q(r"삼각형 $\mathrm{ABC}$에서 $b=%d$, $c=%d$, $A=30^\circ$일 때, 이 삼각형의 넓이는?"
             % (b, cc), A(ans),
             r"$S=\dfrac{1}{2}\times%d\times%d\times\sin 30^\circ=%d$." % (b, cc, ans))

def h3_q24(rng):
    a = rng.choice([1, 2, 3]); n = rng.choice([4, 5])
    ans = a * (2 ** n - 1)
    return Q(r"첫째항이 $%d$, 공비가 $2$인 등비수열의 첫째항부터 제$%d$항까지의 합은?" % (a, n),
             A(ans), r"$S_%d=\dfrac{%d(2^%d-1)}{2-1}=%d$." % (n, a, n, ans))

def h3_q25(rng):
    n, ans = rng.choice([(4, 40), (5, 70), (6, 112)])
    return Q(r"$\displaystyle\sum_{k=1}^{%d}k(k+1)$의 값은?" % n, A(ans),
             r"$\displaystyle\sum k^2+\sum k=\dfrac{%d\times%d\times%d}{6}+\dfrac{%d\times%d}{2}=%d$."
             % (n, n + 1, 2 * n + 1, n, n + 1, ans))

def h3_q26(rng):
    c = rng.choice([1, 2, 3])
    ans = Fraction(1, 2 * c)
    return Q(r"$\displaystyle\lim_{x\to 0}\frac{\sqrt{x+%d}-%d}{x}$의 값은?" % (c * c, c),
             A(ans),
             r"분자를 유리화하면 $\displaystyle\lim_{x\to0}\frac{1}{\sqrt{x+%d}+%d}=%s$." % (c * c, c, S(ans)))

def h3_q27(rng):
    c = rng.randint(3, 6)
    a, b = c - 2, -1
    return Q(r"함수 $f(x)=\begin{cases} x^2+ax & (x\leq1) \\ %dx+b & (x>1) \end{cases}$가 "
             r"$x=1$에서 미분가능할 때, $a+b$의 값은?" % c,
             A(a + b),
             r"미분가능: $2+a=%d$에서 $a=%d$. 연속: $1+%d=%d+b$에서 $b=%d$. 따라서 $a+b=%d$."
             % (c, a, a, c, b, a + b))

def h3_q28(rng):
    m = rng.choice([2, 4, 6, 8])
    return Q(r"곡선 $y=x^2$에 접하고 기울기가 $%d$인 접선의 접점의 $x$좌표는?" % m, A(m // 2),
             r"$y'=2x=%d$에서 $x=%d$." % (m, m // 2))

def h3_q29(rng):
    k = rng.choice([1, 2, 3])
    ans = Fraction(k ** 3, 6)
    return Q(r"곡선 $y=x^2$과 직선 $y=%sx$로 둘러싸인 부분의 넓이는?" % ("" if k == 1 else str(k)),
             A(ans),
             r"교점은 $x=0,\,%d$이므로 $\displaystyle\int_0^%d(%sx-x^2)\,dx=\dfrac{%d^3}{6}=%s$."
             % (k, k, "" if k == 1 else str(k), k, S(ans)))

def h3_q30(rng):
    a = rng.choice([2, 4, 6]); T = rng.choice([2, 3])
    ans = a * T * T // 2
    return Q(r"수직선 위를 움직이는 점 $\mathrm{P}$의 시각 $t$에서의 속도가 $v(t)=%dt$일 때, "
             r"$t=0$부터 $t=%d$까지 점 $\mathrm{P}$가 움직인 거리는?" % (a, T), A(ans),
             r"$\displaystyle\int_0^%d %dt\,dt=\left[%st^2\right]_0^%d=%d$."
             % (T, a, fmt_num(Fraction(a, 2)), T, ans))

HIGH3 = [h3_q1, h3_q2, h3_q3, h3_q4, h3_q5, h3_q6, h3_q7, h3_q8, h3_q9, h3_q10,
         h3_q11, h3_q12, h3_q13, h3_q14, h3_q15, h3_q16, h3_q17, h3_q18, h3_q19, h3_q20,
         h3_q21, h3_q22, h3_q23, h3_q24, h3_q25, h3_q26, h3_q27, h3_q28, h3_q29, h3_q30]

POOLS = {"mid1": MID1, "mid2": MID2, "mid3": MID3,
         "high1": HIGH1, "high2": HIGH2, "high3": HIGH3}

GRADE_LABEL = {"mid1": "중1", "mid2": "중2", "mid3": "중3",
               "high1": "고1", "high2": "고2", "high3": "고3"}

# 템플릿별 (출제 범위, 출제의도) — problem 인자(출처 태그)와 해설 머리에 쓰인다.
# 출처 태그는 시험지에 인쇄되지 않고 해설의 「출처 : 」 줄로만 나온다 (mogosa.sty 참고).
META = {
    "m1_q1": ("소인수분해", "자연수를 소인수분해할 수 있는가?"),
    "m1_q2": ("최대공약수", "두 수의 최대공약수를 구할 수 있는가?"),
    "m1_q3": ("정수의 계산", "정수의 덧셈과 뺄셈을 할 수 있는가?"),
    "m1_q4": ("거듭제곱의 계산", "거듭제곱이 포함된 식을 계산할 수 있는가?"),
    "m1_q5": ("식의 값", "문자에 수를 대입하여 식의 값을 구할 수 있는가?"),
    "m1_q6": ("일차방정식", "일차방정식을 풀 수 있는가?"),
    "m1_q7": ("일차방정식의 활용", "일차방정식을 활용하여 문제를 해결할 수 있는가?"),
    "m1_q8": ("좌표평면", "점이 속하는 사분면을 판별할 수 있는가?"),
    "m1_q9": ("정비례", "정비례 관계를 이해하고 활용할 수 있는가?"),
    "m1_q10": ("반비례", "반비례 관계를 이해하고 활용할 수 있는가?"),
    "m1_q11": ("보각과 여각", "보각과 여각의 크기를 구할 수 있는가?"),
    "m1_q12": ("다각형의 내각", "다각형의 내각의 크기의 합을 활용할 수 있는가?"),
    "m1_q13": ("정다각형의 외각", "정다각형의 한 외각의 크기를 구할 수 있는가?"),
    "m1_q14": ("원의 넓이", "원의 넓이를 구할 수 있는가?"),
    "m1_q15": ("부채꼴의 호", "부채꼴의 호의 길이를 구할 수 있는가?"),
    "m1_q16": ("원기둥의 부피", "원기둥의 부피를 구할 수 있는가?"),
    "m1_q17": ("정육면체의 겉넓이", "정육면체의 겉넓이를 구할 수 있는가?"),
    "m1_q18": ("구의 부피와 겉넓이", "구의 부피와 겉넓이를 구할 수 있는가?"),
    "m1_q19": ("평균", "자료의 평균을 구할 수 있는가?"),
    "m1_q20": ("상대도수", "상대도수를 구할 수 있는가?"),
    "m1_q21": ("최소공배수", "두 수의 최소공배수를 구할 수 있는가?"),
    "m1_q22": ("절댓값", "절댓값이 포함된 식을 계산할 수 있는가?"),
    "m1_q23": ("속력과 거리", "속력·시간·거리의 관계를 활용할 수 있는가?"),
    "m1_q24": ("소수", "소수를 판별할 수 있는가?"),
    "m1_q25": ("일차방정식의 활용", "나이 문제를 방정식으로 해결할 수 있는가?"),
    "m1_q26": ("부채꼴의 넓이", "부채꼴의 넓이를 구할 수 있는가?"),
    "m1_q27": ("다면체", "각기둥과 각뿔의 구성 요소를 셀 수 있는가?"),
    "m1_q28": ("도수분포표", "계급값을 구할 수 있는가?"),
    "m1_q29": ("정비례 관계식", "정비례 관계식에서 함숫값을 구할 수 있는가?"),
    "m1_q30": ("최빈값", "자료의 최빈값을 구할 수 있는가?"),
    "m2_q1": ("순환소수", "순환소수를 분수로 나타낼 수 있는가?"),
    "m2_q2": ("지수법칙", "지수법칙을 이용하여 식을 간단히 할 수 있는가?"),
    "m2_q3": ("단항식의 나눗셈", "단항식의 나눗셈을 할 수 있는가?"),
    "m2_q4": ("다항식의 뺄셈", "다항식의 뺄셈을 할 수 있는가?"),
    "m2_q5": ("일차부등식", "일차부등식을 풀 수 있는가?"),
    "m2_q6": ("연립방정식", "연립일차방정식을 풀 수 있는가?"),
    "m2_q7": ("연립방정식의 활용", "연립방정식을 활용하여 문제를 해결할 수 있는가?"),
    "m2_q8": ("일차함수", "일차함수의 기울기와 절편을 이해하는가?"),
    "m2_q9": ("직선의 기울기", "두 점을 지나는 직선의 기울기를 구할 수 있는가?"),
    "m2_q10": ("일차함수의 절편", "일차함수의 $x$절편을 구할 수 있는가?"),
    "m2_q11": ("이등변삼각형", "이등변삼각형의 성질을 활용할 수 있는가?"),
    "m2_q12": ("삼각형의 외각", "삼각형의 외각의 성질을 활용할 수 있는가?"),
    "m2_q13": ("평행사변형", "평행사변형의 성질을 활용할 수 있는가?"),
    "m2_q14": ("닮음과 넓이의 비", "닮은 도형의 넓이의 비를 구할 수 있는가?"),
    "m2_q15": ("중점연결정리", "삼각형의 중점연결정리를 활용할 수 있는가?"),
    "m2_q16": ("피타고라스 정리", "피타고라스 정리를 활용할 수 있는가?"),
    "m2_q17": ("확률", "간단한 사건의 확률을 구할 수 있는가?"),
    "m2_q18": ("확률의 곱셈", "독립적인 사건의 확률을 구할 수 있는가?"),
    "m2_q19": ("경우의 수", "경우의 수를 구할 수 있는가?"),
    "m2_q20": ("확률(두 주사위)", "두 주사위를 이용한 확률을 구할 수 있는가?"),
    "m2_q21": ("유한소수", "유한소수가 될 조건을 판별할 수 있는가?"),
    "m2_q22": ("식의 전개", "단항식과 다항식의 곱을 전개할 수 있는가?"),
    "m2_q23": ("지수법칙(나눗셈)", "지수법칙을 이해하는가?"),
    "m2_q24": ("평행한 직선", "두 직선이 평행할 조건을 아는가?"),
    "m2_q25": ("직선의 교점", "두 직선의 교점을 구할 수 있는가?"),
    "m2_q26": ("삼각형의 내각", "삼각형의 내각의 합을 활용할 수 있는가?"),
    "m2_q27": ("마름모의 넓이", "마름모의 넓이를 구할 수 있는가?"),
    "m2_q28": ("닮음비", "닮음비를 이용해 변의 길이를 구할 수 있는가?"),
    "m2_q29": ("여사건의 확률", "여사건을 이용하여 확률을 구할 수 있는가?"),
    "m2_q30": ("선분의 개수", "조합적 사고로 개수를 셀 수 있는가?"),
    "m3_q1": ("제곱근의 성질", "제곱근을 간단히 나타낼 수 있는가?"),
    "m3_q2": ("곱셈 공식(합차)", "합차 공식을 이용해 계산할 수 있는가?"),
    "m3_q3": ("다항식의 전개", "다항식의 곱을 전개할 수 있는가?"),
    "m3_q4": ("인수분해", "이차식을 인수분해할 수 있는가?"),
    "m3_q5": ("이차방정식의 근", "이차방정식의 근을 구할 수 있는가?"),
    "m3_q6": ("근의 공식", "근의 공식을 이용하여 해를 구할 수 있는가?"),
    "m3_q7": ("이차함수의 꼭짓점", "이차함수의 꼭짓점을 구할 수 있는가?"),
    "m3_q8": ("이차함수의 최솟값", "이차함수의 최솟값을 구할 수 있는가?"),
    "m3_q9": ("삼각비의 특수각", "특수각의 삼각비 값을 아는가?"),
    "m3_q10": ("삼각비의 활용", "삼각비를 이용해 변의 길이를 구할 수 있는가?"),
    "m3_q11": ("원주각", "원주각과 중심각의 관계를 활용할 수 있는가?"),
    "m3_q12": ("원과 사각형", "원에 내접하는 도형의 성질을 활용할 수 있는가?"),
    "m3_q13": ("원의 접선", "접선의 길이의 성질을 활용할 수 있는가?"),
    "m3_q14": ("현의 길이", "현의 길이를 구할 수 있는가?"),
    "m3_q15": ("중앙값", "자료의 중앙값을 구할 수 있는가?"),
    "m3_q16": ("분산", "자료의 분산을 구할 수 있는가?"),
    "m3_q17": ("표준편차", "분산과 표준편차의 관계를 아는가?"),
    "m3_q18": ("제곱근이 자연수가 될 조건", "제곱근이 자연수가 될 조건을 구할 수 있는가?"),
    "m3_q19": ("이차방정식의 활용", "이차방정식을 활용하여 문제를 해결할 수 있는가?"),
    "m3_q20": ("이차함수의 최댓값", "이차함수의 최댓값을 구할 수 있는가?"),
    "m3_q21": ("제곱근의 곱셈", "제곱근의 곱셈을 할 수 있는가?"),
    "m3_q22": ("곱셈 공식의 활용", "곱셈 공식을 수 계산에 활용할 수 있는가?"),
    "m3_q23": ("판별식", "판별식으로 실근의 개수를 판정할 수 있는가?"),
    "m3_q24": ("그래프의 평행이동", "이차함수 그래프의 평행이동을 이해하는가?"),
    "m3_q25": ("삼각비", "직각삼각형에서 삼각비를 구할 수 있는가?"),
    "m3_q26": ("접선의 길이", "피타고라스 정리로 접선의 길이를 구할 수 있는가?"),
    "m3_q27": ("평균의 활용", "평균을 이용해 미지의 자룟값을 구할 수 있는가?"),
    "m3_q28": ("무리수의 대소", "무리수의 대소를 비교할 수 있는가?"),
    "m3_q29": ("인수분해의 활용", "인수분해를 식의 값 계산에 활용할 수 있는가?"),
    "m3_q30": ("이차함수의 축", "이차함수 그래프의 축을 구할 수 있는가?"),
    "h1_q1": ("나머지정리", "나머지정리를 활용할 수 있는가?"),
    "h1_q2": ("곱셈 공식", "세제곱 전개식의 계수를 구할 수 있는가?"),
    "h1_q3": ("복소수", "허수단위 $i$의 거듭제곱을 계산할 수 있는가?"),
    "h1_q4": ("판별식", "중근 조건을 판별식으로 구할 수 있는가?"),
    "h1_q5": ("근과 계수의 관계", "근과 계수의 관계를 활용할 수 있는가?"),
    "h1_q6": ("이차부등식", "이차부등식의 해를 구할 수 있는가?"),
    "h1_q7": ("행렬의 덧셈", "행렬의 덧셈과 실수배를 할 수 있는가?"),
    "h1_q8": ("행렬의 곱셈", "행렬의 곱셈을 할 수 있는가?"),
    "h1_q9": ("순열", "순열의 수를 계산할 수 있는가?"),
    "h1_q10": ("조합", "조합의 수를 계산할 수 있는가?"),
    "h1_q11": ("집합의 연산", "교집합을 구할 수 있는가?"),
    "h1_q12": ("명제와 진리집합", "조건의 진리집합을 구할 수 있는가?"),
    "h1_q13": ("합성함수", "합성함수의 값을 구할 수 있는가?"),
    "h1_q14": ("역함수", "역함수의 값을 구할 수 있는가?"),
    "h1_q15": ("유리함수", "유리함수의 점근선을 구할 수 있는가?"),
    "h1_q16": ("무리함수", "무리함수의 정의역을 구할 수 있는가?"),
    "h1_q17": ("두 점 사이의 거리", "두 점 사이의 거리를 구할 수 있는가?"),
    "h1_q18": ("직선의 방정식", "직선의 방정식을 구할 수 있는가?"),
    "h1_q19": ("원의 방정식", "원의 방정식을 표준형으로 고칠 수 있는가?"),
    "h1_q20": ("대칭이동", "점의 대칭이동을 이해하는가?"),
    "h1_q21": ("인수정리", "인수정리를 활용할 수 있는가?"),
    "h1_q22": ("복소수의 곱셈", "복소수의 곱셈을 할 수 있는가?"),
    "h1_q23": ("산술·기하평균", "산술평균과 기하평균의 관계를 활용할 수 있는가?"),
    "h1_q24": ("항등식", "항등식에서 미정계수를 구할 수 있는가?"),
    "h1_q25": ("조합", "조합의 수를 계산할 수 있는가?"),
    "h1_q26": ("중점", "선분의 중점을 구할 수 있는가?"),
    "h1_q27": ("내분점", "선분의 내분점을 구할 수 있는가?"),
    "h1_q28": ("수직인 직선", "수직 조건을 활용할 수 있는가?"),
    "h1_q29": ("원과 직선", "원과 직선의 위치 관계를 판별할 수 있는가?"),
    "h1_q30": ("부분집합의 개수", "부분집합의 개수를 구할 수 있는가?"),
    "h2_q1": ("지수법칙", "지수법칙으로 값을 계산할 수 있는가?"),
    "h2_q2": ("로그의 계산", "로그의 정의로 값을 계산할 수 있는가?"),
    "h2_q3": ("로그의 성질", "로그의 성질을 활용할 수 있는가?"),
    "h2_q4": ("지수방정식", "지수방정식을 풀 수 있는가?"),
    "h2_q5": ("로그방정식", "로그방정식을 풀 수 있는가?"),
    "h2_q6": ("삼각함수의 특수각", "특수각의 삼각함수 값을 아는가?"),
    "h2_q7": ("삼각함수의 최소", "삼각함수의 최솟값을 구할 수 있는가?"),
    "h2_q8": ("삼각함수 사이의 관계", "삼각함수 사이의 관계를 활용할 수 있는가?"),
    "h2_q9": ("등차수열", "등차수열의 일반항을 구할 수 있는가?"),
    "h2_q10": ("자연수의 합", "등차수열의 합 공식을 활용할 수 있는가?"),
    "h2_q11": ("등비수열", "등비수열의 일반항을 구할 수 있는가?"),
    "h2_q12": ("등비수열의 합", "등비수열의 합을 구할 수 있는가?"),
    "h2_q13": ("합의 기호 $\\Sigma$", "$\\Sigma$의 성질을 활용할 수 있는가?"),
    "h2_q14": ("함수의 극한", "함수의 극한값을 구할 수 있는가?"),
    "h2_q15": ("무한대에서의 극한", "무한대에서의 극한값을 구할 수 있는가?"),
    "h2_q16": ("미분계수", "도함수를 이용해 미분계수를 구할 수 있는가?"),
    "h2_q17": ("접선의 기울기", "접선의 기울기를 구할 수 있는가?"),
    "h2_q18": ("극댓값", "함수의 극댓값을 구할 수 있는가?"),
    "h2_q19": ("정적분", "정적분을 계산할 수 있는가?"),
    "h2_q20": ("정적분", "정적분을 계산할 수 있는가?"),
    "h2_q21": ("거듭제곱근", "거듭제곱근의 값을 구할 수 있는가?"),
    "h2_q22": ("상용로그", "상용로그의 성질을 활용할 수 있는가?"),
    "h2_q23": ("삼각함수의 최대", "삼각함수의 최댓값을 구할 수 있는가?"),
    "h2_q24": ("일반각의 삼각함수", "일반각의 삼각함수 값을 구할 수 있는가?"),
    "h2_q25": ("등차중항", "등차중항을 활용할 수 있는가?"),
    "h2_q26": ("등비중항", "등비중항을 활용할 수 있는가?"),
    "h2_q27": ("$\\Sigma$의 성질", "$\\Sigma$의 선형성을 활용할 수 있는가?"),
    "h2_q28": ("함수의 연속", "연속 조건으로 미정계수를 구할 수 있는가?"),
    "h2_q29": ("평균변화율", "평균변화율을 구할 수 있는가?"),
    "h2_q30": ("극소", "함수가 극소가 되는 점을 찾을 수 있는가?"),
    "h3_q1": ("지수의 확장", "무리수 지수를 계산할 수 있는가?"),
    "h3_q2": ("로그의 밑 변환", "밑 변환 공식을 활용할 수 있는가?"),
    "h3_q3": ("삼각함수 사이의 관계", "삼각함수 사이의 관계를 활용할 수 있는가?"),
    "h3_q4": ("사인법칙", "사인법칙을 활용할 수 있는가?"),
    "h3_q5": ("코사인법칙", "코사인법칙을 활용할 수 있는가?"),
    "h3_q6": ("등차수열", "조건으로부터 등차수열을 결정할 수 있는가?"),
    "h3_q7": ("자연수 거듭제곱의 합", "$\\Sigma k^2$ 공식을 활용할 수 있는가?"),
    "h3_q8": ("수열의 귀납적 정의", "점화식으로 정의된 수열의 항을 구할 수 있는가?"),
    "h3_q9": ("함수의 극한", "인수분해를 이용해 극한값을 구할 수 있는가?"),
    "h3_q10": ("함수의 연속", "연속 조건으로 미정계수를 구할 수 있는가?"),
    "h3_q11": ("미분계수", "도함수를 이용해 미분계수를 구할 수 있는가?"),
    "h3_q12": ("접선의 방정식", "접선의 방정식을 구할 수 있는가?"),
    "h3_q13": ("극솟값", "함수의 극솟값을 구할 수 있는가?"),
    "h3_q14": ("속도", "위치를 미분하여 속도를 구할 수 있는가?"),
    "h3_q15": ("정적분", "정적분을 계산할 수 있는가?"),
    "h3_q16": ("넓이", "정적분으로 넓이를 구할 수 있는가?"),
    "h3_q17": ("정적분의 성질", "정적분의 구간 합의 성질을 활용할 수 있는가?"),
    "h3_q18": ("함수의 증가", "함수가 증가할 조건을 구할 수 있는가?"),
    "h3_q19": ("로그함수의 그래프", "로그함수의 그래프 위의 점을 다룰 수 있는가?"),
    "h3_q20": ("정적분으로 정의된 함수", "정적분으로 정의된 함수의 극값을 구할 수 있는가?"),
    "h3_q21": ("지수방정식", "밑을 통일하여 지수방정식을 풀 수 있는가?"),
    "h3_q22": ("로그방정식", "로그방정식을 풀 수 있는가?"),
    "h3_q23": ("삼각형의 넓이", "사인을 이용해 삼각형의 넓이를 구할 수 있는가?"),
    "h3_q24": ("등비수열의 합", "등비수열의 합 공식을 활용할 수 있는가?"),
    "h3_q25": ("$\\Sigma$의 활용", "$\\Sigma$ 공식을 조합하여 계산할 수 있는가?"),
    "h3_q26": ("극한(유리화)", "유리화를 이용해 극한값을 구할 수 있는가?"),
    "h3_q27": ("미분가능성", "미분가능 조건으로 미정계수를 구할 수 있는가?"),
    "h3_q28": ("접선의 기울기", "기울기 조건으로 접점을 구할 수 있는가?"),
    "h3_q29": ("두 곡선 사이의 넓이", "두 곡선 사이의 넓이를 구할 수 있는가?"),
    "h3_q30": ("속도와 거리", "속도를 적분하여 움직인 거리를 구할 수 있는가?"),
}

# 누적 범위 블루프린트: (출처 학년, 문항 수) — 앞쪽이 복습(이전 학년), 뒤쪽이 해당 학년
BLUEPRINT = {
    "mid1":  [("mid1", 30)],
    "mid2":  [("mid1", 10), ("mid2", 20)],
    "mid3":  [("mid1", 4), ("mid2", 6), ("mid3", 20)],
    "high1": [("mid1", 2), ("mid2", 3), ("mid3", 5), ("high1", 20)],
    "high2": [("mid3", 4), ("high1", 6), ("high2", 20)],
    "high3": [("high1", 4), ("high2", 6), ("high3", 20)],
}

# 손으로 작성·관리하는 회차 — 생성기가 절대 덮어쓰지 않는다
HAND_ROUNDS = {("mid1", 1)}  # mid1 제1회: KMC 2024 전기 제48회 기출로 구성

# 배점: 1~3번 2점, 4~17번 3점, 18~30번 4점 (합계 100점)
def points(idx):
    return 2 if idx < 3 else (3 if idx < 17 else 4)

# ==========================================================================
#  라운드 파일 쓰기
# ==========================================================================

DIFF = {2: "기본", 3: "표준", 4: "발전"}

def write_round(grade, rnd, questions):
    """실전N제 포맷: problem 환경 + [배점] + 풀이 여백 + \\Answer + \\Solution(출제의도/정답풀이/정답)."""
    path = os.path.join(ROOT, "contents", grade, "round%02d.tex" % rnd)
    L = []
    L.append("% " + "=" * 72)
    L.append("%%  contents/%s/round%02d.tex — 자동 생성: scripts/genexams.py (시드 고정)" % (grade, rnd))
    L.append("%  단답형 주관식 30문항, 누적 범위, 실전N제 포맷(problem/Answer/Solution).")
    L.append("%  직접 수정 가능하나 생성기를 다시 돌리면 덮어써진다.")
    L.append("% " + "=" * 72)
    for i, qd in enumerate(questions):
        pts = points(i)
        tag = r"<%s \textperiodcentered\ %s> (%s)" % (GRADE_LABEL[qd["src"]], qd["topic"], DIFF[pts])
        L.append("")
        L.append("%" * 54)
        L.append(r"\begin{problem}{%s}" % tag)
        L.append(qd["q"])
        L.append(r"\vfill")
        L.append(r"\answerline")
        L.append(r"\Answer{%s}" % qd["ans"])
        L.append(r"\Solution{%")
        L.append(r"\textbf{출제의도 : } %s\par" % qd["intent"])
        L.append(r"\textbf{정답풀이 : } %s\par" % qd["sol"])
        L.append(r"\begin{flushright}정답 %s\end{flushright}" % qd["ans"])
        L.append(r"}")
        L.append(r"\end{problem}")
    L.append("")
    L.append(r"\answersheetheader")
    L.append(r"\begin{center}{\large\bfseries 정답표}\end{center}")
    keys = [qd["ans"] for qd in questions]
    L.append(r"\answerkey{%s}%%" % " & ".join(keys[:10]))
    L.append("{%s}%%" % " & ".join(keys[10:20]))
    L.append("{%s}" % " & ".join(keys[20:]))
    L.append(r"\bigskip")
    L.append(r"\PrintSolutions")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")

def main():
    missing = [k for pool in POOLS.values() for t in pool if t.__name__ not in META for k in [t.__name__]]
    assert not missing, "META 누락: %s" % missing
    for grade in GRADES:
        os.makedirs(os.path.join(ROOT, "contents", grade), exist_ok=True)
        for rnd in range(1, ROUNDS + 1):
            if (grade, rnd) in HAND_ROUNDS:
                print("%s round%02d: 수작성 회차 — 건너뜀" % (grade, rnd))
                continue
            rng = random.Random("%s-r%02d-v3" % (grade, rnd))
            qs = []
            for src, cnt in BLUEPRINT[grade]:
                for tmpl in rng.sample(POOLS[src], cnt):
                    qd = tmpl(rng)
                    topic, intent = META[tmpl.__name__]
                    qd.update(src=src, topic=topic, intent=intent)
                    qs.append(qd)
            assert len(qs) == 30, (grade, rnd, len(qs))
            write_round(grade, rnd, qs)
        print("%s: round01~round%02d 생성 완료 (실전N제 포맷, 30문항 주관식, 누적범위)" % (grade, ROUNDS))

if __name__ == "__main__":
    main()
