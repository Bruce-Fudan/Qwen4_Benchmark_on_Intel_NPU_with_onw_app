"""Reference checks for MP4 (run with the test venv; no network, no writes outside project)."""
import mpmath as mp
import sympy as sp

mp.mp.dps = 80

x = sp.symbols("x", positive=True)
a = sp.symbols("a", positive=True)

# Derive F(a) from partial fractions and special-function antiderivatives.
coeffs = [
    (sp.I * sp.Rational(5, 32), 1 + 2 * sp.I, 1),
    (sp.Rational(3, 16) - sp.I * sp.Rational(1, 4), 1 + 2 * sp.I, 2),
    (-sp.I * sp.Rational(5, 32), 1 - 2 * sp.I, 1),
    (sp.Rational(3, 16) + sp.I * sp.Rational(1, 4), 1 - 2 * sp.I, 2),
]
F_a = 0
for c, A, p in coeffs:
    if p == 1:
        F_a += c * sp.exp(a * A) * sp.expint(1, a * A)
    else:
        F_a += c * (1 / A - a * sp.exp(a * A) * sp.expint(1, a * A))
F_a = sp.simplify(F_a)
I_exact2 = sp.simplify(F_a.subs(a, 1))

print("I exact =", I_exact2)
print("I numeric 50 =", sp.N(I_exact2, 50))
print("F(2) numeric 50 =", sp.N(F_a.subs(a, 2), 50))

num_I = mp.quad(lambda t: t**2 * mp.e ** (-t) / (t**2 + 2 * t + 5) ** 2, [0, mp.inf])
num_F2 = mp.quad(lambda t: t**2 * mp.e ** (-2 * t) / (t**2 + 2 * t + 5) ** 2, [0, mp.inf])
print("quad I =", num_I)
print("quad F2 =", num_F2)
print("diff I =", mp.nstr(abs(complex(sp.N(I_exact2, 60)) - complex(num_I)), 8))
print("diff F2 =", mp.nstr(abs(complex(sp.N(F_a.subs(a, 2), 60)) - complex(num_F2)), 8))

# asymptotic series coefficients c3..c6
ser = sp.series(1 / (x**2 + 2 * x + 5) ** 2, x, 0, 8).removeO()
coeffs_asy = []
for n in range(2, 8):
    cn = sp.expand(x**2 * ser).coeff(x, n)
    if cn != 0:
        coeffs_asy.append((n, sp.simplify(cn * sp.factorial(n))))
print("asymptotic coeffs (power, numerator):", coeffs_asy)
