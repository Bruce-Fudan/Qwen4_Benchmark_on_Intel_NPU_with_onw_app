from mpmath import mp, mpf, exp, re, I, E1, nstr
from fractions import Fraction
import math

mp.dps = 80

z = mpf(1) - 2*I
r = mpf(-1) + 2*I
s = mpf(-1) - 2*I

# Partial-fraction coefficients, included as an independent check.
A = -2*r*s/(r - s)**3
B = r*r/(r - s)**2

def H(a):
    a = mpf(a)
    return exp(a*z) * E1(a*z)

def F_formula(a):
    a = mpf(a)
    K = 6*a + (5 + 8*a)*I
    return mpf(-1)/8 - re(K * H(a))/16

def F_partial_check(a):
    a = mpf(a)
    I1 = exp(-a*r) * E1(-a*r)
    I2 = -1/r - a*I1
    return 2*re(A*I1 + B*I2)

for a in (1, 2):
    val = F_formula(a)
    print(f"F({a}) = {nstr(val, 50, strip_zeros=False)}")
    print(f"  partial-fraction check difference = {nstr(val - F_partial_check(a), 30, strip_zeros=False)}")

# Exact asymptotic coefficients.
D = [Fraction(25), Fraction(20), Fraction(14), Fraction(4), Fraction(1)]  # coefficients of (5+2x+x^2)^2
b = [Fraction(0)] * 6
for n in range(2, 6):
    val = Fraction(1) if n == 2 else Fraction(0)
    for k in range(1, min(4, n) + 1):
        val -= D[k] * b[n - k]
    b[n] = val / D[0]

for n in range(2, 6):
    c = math.factorial(n) * b[n]
    print(f"c_{n+1} = {c}")
