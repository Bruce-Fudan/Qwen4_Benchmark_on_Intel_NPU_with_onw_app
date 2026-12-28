下面给出完整结果。数值部分来自上面的独立双路计算（闭式 vs. 原积分直接求积，二者相符到 $\sim 10^{-83}$ 绝对误差，故所列数字在给出的位数内可靠）。

## 1. $I=F(1)$ 的精确闭式

设 $r=-1+2i,\ s=-1-2i$，则 $x^2+2x+5=(x-r)(x-s)$。部分分式给出
$$
\frac{x^2}{(x^2+2x+5)^2}=\frac{A}{x-r}+\frac{B}{(x-r)^2}+\frac{\bar A}{x-s}+\frac{\bar B}{(x-s)^2},
\qquad A=-\frac{5i}{32},\quad B=\frac{3+4i}{16}.
$$
利用
$$
\int_0^\infty\frac{e^{-ax}}{x-r}\,dx=e^{-ar}E_1(-ar)=H_a,\qquad
\int_0^\infty\frac{e^{-ax}}{(x-r)^2}\,dx=-\frac1r-aH_a,
$$
其中 $H_a=e^{a(1-2i)}E_1\big(a(1-2i)\big)$（注意 $-ar=a(1-2i)$ 位于右半平面）。合并共轭项，$A-aB=-\tfrac1{32}\big(6a+(5+8a)i\big)$，$\,2\Re(B/r)=-2\Re\!\big(\tfrac{3+4i}{16(-1+2i)}\big)=-\tfrac18$，得

$$
\boxed{\;F(a)=-\frac18-\frac1{16}\,\Re\!\Big(\big[6a+(5+8a)i\big]\,H_a\Big),\qquad H_a=e^{a(1-2i)}E_1\big(a(1-2i)\big).\;}
$$

显式取实部，结果自动为实数；等价地可用纯实积分表示
$$
H_r(a)=\int_0^\infty\frac{(a+v)e^{-v}}{(a+v)^2+4a^2}dv,\quad
H_i(a)=\int_0^\infty\frac{2a\,e^{-v}}{(a+v)^2+4a^2}dv,
$$
则 $F(a)=-\frac18-\frac1{16}\big[6aH_r-(5+8a)H_i\big]$。特别地
$$
\boxed{\;I=F(1)=-\frac18-\frac1{16}\,\Re\!\Big((6+13i)\,e^{1-2i}E_1(1-2i)\Big).\;}
$$
（一致性检验：$a\to\infty$ 时 $H_a\sim 1/(a(1-2i))$，上式常数项 $-\tfrac18+\tfrac18=0$，与 $F(a)\to0$ 相符。）

## 2. $I=F(1)$ 的数值

$$
\boxed{\;I=0.0110753397086719450526342731084525957194103437199926659871933\ldots\;}
$$
即前 30 位有效数字为
$$
I\approx 0.0110753397086719450526342731084\ldots
$$
（上面打印了约 60 位；闭式与直接求积之差约 $8\times10^{-83}$，故所示位数可信。）

## 3. $F(2)$ 的数值与 $a\to\infty$ 渐近展开

$$
\boxed{\;F(2)=-\frac18-\frac1{16}\Re\!\Big((12+21i)\,e^{2-4i}E_1(2-4i)\Big)
=0.00315768029291841466886872006417620023282768860639155601344140\ldots\;}
$$

**渐近展开。** 在 $x=0$ 处展开 $g(x)=\dfrac{x^2}{(x^2+2x+5)^2}=\sum_{n\ge0}b_nx^n$。由 $(x^2+2x+5)^2=25+20x+14x^2+4x^3+x^4$ 得递推
$$
25b_n+20b_{n-1}+14b_{n-2}+4b_{n-3}+b_{n-4}=\delta_{n,2},
$$
解出
$$
b_2=\frac1{25},\quad b_3=-\frac4{125},\quad b_4=\frac2{625},\quad b_5=\frac{28}{3125}.
$$
$g$ 在 $|x|<\sqrt5$ 解析（最近极点 $-1\pm2i$），由 Watson 引理（或直接带余项的 Taylor 展开）：
$$
F(a)=\sum_{n\ge0}\frac{n!\,b_n}{a^{n+1}},
$$
于是
$$
\boxed{\;F(a)=\frac{2}{25a^3}-\frac{24}{125a^4}+\frac{48}{625a^5}+\frac{672}{625a^6}+O(a^{-7}),\;}
$$
即
$$
c_3=\frac{2}{25},\qquad c_4=-\frac{24}{125},\qquad c_5=\frac{48}{625},\qquad c_6=\frac{672}{625}.
$$
（$b_0=b_1=0$，故展开从 $a^{-3}$ 开始；$c_6=120\cdot\tfrac{28}{3125}=\tfrac{672}{625}$。）