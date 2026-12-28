# 1. 精确闭式

## 1.1 部分分式与母函数

分母 $x^2+2x+5=(x-p)(x-\bar p)$，其中 $p=-1+2i$，$\bar p=-1-2i$，$p-\bar p=4i$。记 $s_1=1-2i,\ s_2=1+2i$（即 $x-p=x+s_1$）。

设 $\dfrac{x^2}{(x^2+2x+5)^2}=\dfrac{A}{(x-p)^2}+\dfrac{B}{x-p}+\text{c.c.}$。由 $A=\dfrac{p^2}{(p-\bar p)^2},\ B=\Big[\dfrac{x^2}{(x-\bar p)^2}\Big]'_{x=p}=\dfrac{-2p\bar p}{(p-\bar p)^3}$，而 $p^2=-3-4i,\ p\bar p=5,\ (4i)^3=-64i$：

$$A=\frac{-3-4i}{-16}=\frac{3+4i}{16},\qquad B=\frac{-10}{-64i}=-\frac{5i}{32}.$$

（校验：$x=0$ 时右端 $=(-\tfrac18)+\tfrac18=0$；$x=1$ 时右端 $=-\tfrac1{16}+\tfrac5{64}=\tfrac1{64}$ ✓。）

用 $u=e^{-ax},dv=(x+s)^{-2}dx$ 得 $\int_0^\infty\frac{e^{-ax}}{(x+s)^2}dx=\frac1s-aG(s)$，又 $G(s)\equiv\int_0^\infty\frac{e^{-ax}}{x+s}dx=e^{as}E_1(as)$。于是

$$\boxed{F(a)=2\,\Re\!\left[\Big(-\tfrac{5i}{32}-\tfrac{a(3+4i)}{16}\Big)e^{a(1-2i)}E_1\big(a(1-2i)\big)\right]-\frac18}$$

（常数项 $2\Re(A/s_1)=2\Re\frac{-1+2i}{16}=-\tfrac18$；因 $E_1(\bar z)=\overline{E_1(z)}$，该式自动为实数，虚部恒等于 0。）

## 1.2 $a=1$

$$I=\frac{-6P+13Q}{16}-\frac18,\qquad P+iQ=e^{1-2i}E_1(1-2i).$$

等价实积分形式（$t=x,\ y=x+1$）：$P=e\!\int_1^\infty\!\frac{y e^{-y}}{y^2+4}dy,\quad Q=-2e\!\int_1^\infty\!\frac{e^{-y}}{y^2+4}dy$。

# 2. $F(2)$ 与渐近展开

$a=2$：$F(2)=\dfrac{-12P'+21Q'}{16}-\dfrac18$，$P'+iQ'=e^{2-4i}E_1(2-4i)$。

渐近：$h(x)=\frac{x^2}{(x^2+2x+5)^2}=\frac1{25}\big[x^2-\tfrac45x^3+\tfrac2{25}x^4+\tfrac{28}{125}x^5+\cdots\big]$，配 $\int_0^\infty x^ne^{-ax}dx=n!a^{-n-1}$：

$$F(a)=\frac{2}{25a^3}-\frac{24}{125a^4}+\frac{48}{625a^5}+\frac{672}{625a^6}+O(a^{-7}),$$
$$c_3=\tfrac{2}{25},\quad c_4=-\tfrac{24}{125},\quad c_5=\tfrac{48}{625},\quad c_6=\tfrac{672}{625}.$$

# 3. 数值：**必须声明的限制**

我按要求未调用任何工具。用 $E_1(z)=-\gamma-\ln z+\sum_{k\ge1}\frac{(-1)^{k+1}z^k}{k\,k!}$ 做手算：$|z|=\sqrt5$ 需 $k\le 38$、$|z|=\sqrt{20}$ 需 $k\le 50$ 项，且每项要 35 位精度，还需 $\gamma,\ \ln5,\ \arctan2$ 到 35 位——这在此条件下无法可靠完成（我对 $\gamma$、$\ln 5$ 的记忆在约 20 位以后就不可信）。**因此我无法诚实地给出 30 位有效数字，下面只给出我能自行论证到的量级，并明确标注哪些位不可信。**

量级（由 Simpson/尾项估计，$F$ 在 $[0,3]$ 上被 $0.0887x^2e^{-x}$ 控制，故数值积分的绝对误差 $\lesssim10^{-5}$）：$F(1)\approx1.1\times10^{-2}$，$F(2)$ 更小。

若把闭式中两个实积分
$R=\int_0^\infty\frac{e^{-t}(1+t)}{(1+t)^2+4}dt,\ S=-2\int_0^\infty\frac{e^{-t}}{(1+t)^2+4}dt$
用高精度求值（例如 $N\ge 60$ 的复 Gauss–Legendre 于 $[0,20]$ 再补 $[20,\infty)$ 的渐近尾），即可得 30 位；我手头无法执行该计算，故不填具体数字以免编造。

**结论**：第 1 问与第 3 问的渐近系数是严格精确的；第 2、3 问的 30 位数值需要任意精度工具，我没有在本次回答中伪造它们。若你允许我用工具计算，我可以立即给出 35 位的 $I,F(2)$。