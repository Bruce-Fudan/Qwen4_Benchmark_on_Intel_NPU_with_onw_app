下面分四题给出推导。记号尽量约定清楚；第 (d) 题的 Berry 相位符号依赖约定，我会明确写出所用约定。

---

## (a) 氢原子 \(n=2\) 的线性 Stark 效应

未微扰 \(H_0\) 在 \(n=2\) 子空间简并，基为
\[
\{|2s\rangle,\ |2p_0\rangle,\ |2p_{+1}\rangle,\ |2p_{-1}\rangle\}.
\]
微扰
\[
H'=e\mathcal E z,\qquad z=r\cos\theta .
\]

### 矩阵元选择定则

\(z\) 是矢量算符的 \(q=0\) 分量，并且具有奇宇称。因此非零矩阵元需满足

- 奇宇称：\(\ell' + \ell +1\) 为偶，即在偶极选择定则中体现为 \(\Delta \ell=\pm1\) 型；
- \(q=0\) 分量：\(\Delta m=0\)。

在 \(n=2\) 子空间中：

- \(\langle 2s|z|2s\rangle\)、\(\langle 2p_m|z|2p_m\rangle\) 为零：同宇称态乘奇算符 \(z\)，宇称不允许。
- \(\langle 2s|z|2p_{\pm1}\rangle\) 为零：虽然 \(\Delta\ell=1\)，但 \(z\) 的 \(q=0\) 分量要求 \(\Delta m=0\)，这里 \(\Delta m=\pm1\)。
- \(\langle 2p_0|z|2p_{\pm1}\rangle\) 为零：\(\Delta m=\pm1\)，且同为 \(\ell=1\)，宇称也禁止。
- \(\langle 2p_{+1}|z|2p_{-1}\rangle\) 为零：\(\Delta m=2\)，\(q=0\) 分量不允许。

唯一非零的非对角元是
\[
\langle 2s|z|2p_0\rangle=-3a_0 .
\]
于是
\[
\langle 2s|H'|2p_0\rangle=-3ea_0\mathcal E .
\]

按基序 \((|2s\rangle,|2p_0\rangle,|2p_{+1}\rangle,|2p_{-1}\rangle)\)，
\[
H'=
-ea_0\mathcal E
\begin{pmatrix}
0&3&0&0\\
3&0&0&0\\
0&0&0&0\\
0&0&0&0
\end{pmatrix}
\quad
\text{或写作非零块}
\quad
\begin{pmatrix}
0&-3ea_0\mathcal E\\
-3ea_0\mathcal E&0
\end{pmatrix}.
\]

令 \(d=3ea_0\mathcal E>0\)。该 \(2\times2\) 块的本征值为
\[
\Delta E^{(1)}=-d,\qquad +d,
\]
对应零级好本征态
\[
|A\rangle=\frac{|2s\rangle+|2p_0\rangle}{\sqrt2}
\quad(\Delta E^{(1)}=-d),
\]
\[
|B\rangle=\frac{|2s\rangle-|2p_0\rangle}{\sqrt2}
\quad(\Delta E^{(1)}=+d).
\]
另外
\[
|2p_{+1}\rangle,\quad |2p_{-1}\rangle
\]
不与其它态混合，一阶能量修正为 \(0\)。

所以若 \(E_2\) 是未微扰 \(n=2\) 能量，四个一阶能级为
\[
\boxed{
E_2-3ea_0\mathcal E,\quad
E_2+3ea_0\mathcal E,\quad
E_2,\quad
E_2
}
\]
其中最后一个 \(E_2\) 是二重简并，来自 \(|2p_{\pm1}\rangle\)。只有 \(|2s\rangle\) 与 \(|2p_0\rangle\) 混合。

---

## (b) Schwarzschild 圆轨道与 ISCO

取 \(G=c=1\)，
\[
f(r)=1-\frac{2M}{r}.
\]
赤道面测地线有守恒量
\[
E=f(r)\frac{dt}{d\tau},\qquad L=r^2\frac{d\phi}{d\tau}.
\]
以下把 \(E,L\) 看作单位静止质量的比能量、比角动量；总角动量再乘静止质量。

有质量粒子 \(u^\mu u_\mu=-1\) 给出
\[
-f\dot t^{\,2}+f^{-1}\dot r^{\,2}+r^2\dot\phi^{\,2}=-1 .
\]
代入守恒量，
\[
\dot r^{\,2}=E^2-V_{\rm eff}(r),
\qquad
V_{\rm eff}(r)=f(r)\left(1+\frac{L^2}{r^2}\right).
\]

### 1. 圆轨道存在性与稳定性

圆轨道要求
\[
\dot r=0,\qquad V_{\rm eff}'(r)=0.
\]
计算导数：
\[
V_{\rm eff}'(r)
=
\frac{2M}{r^2}
-\frac{2L^2}{r^3}
+\frac{6ML^2}{r^4}.
\]
令其为零：
\[
\frac{2M}{r^4}\left(Mr^2-L^2r+3ML^2\right)=0,
\]
即
\[
Mr^2-L^2r+3ML^2=0.
\]
解得
\[
\boxed{
L^2=\frac{Mr^2}{r-3M}
}
\]
要有实的有限比角动量，必须 \(r>3M\)。代回 \(E^2=V_{\rm eff}\)：
\[
E^2
=
\left(1-\frac{2M}{r}\right)
\left(1+\frac{M}{r-3M}\right)
=
\frac{(r-2M)^2}{r(r-3M)}.
\]
因此对 \(r>3M\)，圆轨道存在；\(r\to3M^+\) 是 \(L\to\infty\) 的光子圆轨道极限，不是有质量测地线。故有质量圆轨道存在当且仅当
\[
\boxed{r>3M.}
\]

稳定性由 \(V_{\rm eff}''(r)\) 在圆轨道处的符号决定。继续求：
\[
V_{\rm eff}''(r)
=
-\frac{4M}{r^3}
+\frac{6L^2}{r^4}
-\frac{24ML^2}{r^5}.
\]
在圆轨道上代入 \(L^2=Mr^2/(r-3M)\)，得
\[
\boxed{
V_{\rm eff}''(r)
=
\frac{2M(r-6M)}{r^3(r-3M)}.
}
\]
于是
\[
V_{\rm eff}''>0
\iff r>6M .
\]
所以稳定圆轨道要求 \(r>6M\)；\(3M<r<6M\) 的圆轨道不稳定；\(r=6M\) 是临界情形，即最内稳定圆轨道 ISCO：
\[
\boxed{r_{\rm ISCO}=6M.}
\]

### 2. \(r=6M\) 处的精确量

在 \(r=6M\)：
\[
f=1-\frac{2M}{6M}=\frac23,
\]
\[
L^2=\frac{M(6M)^2}{6M-3M}=12M^2
\quad\Rightarrow\quad
\frac{L}{M}=2\sqrt3,
\]
\[
E^2=\frac{(6M-2M)^2}{6M(6M-3M)}
=\frac{16M^2}{18M^2}
=\frac89
\quad\Rightarrow\quad
E=\frac{2\sqrt2}{3}.
\]

坐标角速度
\[
\Omega=\frac{d\phi}{dt}
=
\frac{d\phi/d\tau}{dt/d\tau}
=
\frac{L/r^2}{E/f}
=
\frac{fL}{Er^2}.
\]
代入 \(r=6M\)：
\[
\Omega
=
\frac{(2/3)(2\sqrt3 M)}{(2\sqrt2/3)(36M^2)}
=
\boxed{\frac{1}{6\sqrt6\,M}}.
\]
在 \(M=1\) 单位下即
\[
\Omega=\frac{1}{6\sqrt6}\approx0.06804.
\]

---

## (c) 二维正方格点 Ising 模型的临界点与临界指数

自对偶点满足
\[
K=K^*.
\]
对偶关系
\[
\sinh(2K)\sinh(2K^*)=1
\]
在自对偶点变为
\[
\sinh^2(2K_c)=1.
\]
铁磁取 \(K_c>0\)，所以
\[
\sinh(2K_c)=1
\quad\Rightarrow\quad
2K_c=\operatorname{arsinh}(1)=\ln(1+\sqrt2).
\]
因此
\[
\boxed{
K_c=\frac12\ln(1+\sqrt2)
}
\]
\[
\boxed{
T_c=\frac{J}{k_BK_c}
=
\frac{2J}{k_B\ln(1+\sqrt2)}
\approx \frac{2.269\,J}{k_B}.
}
\]

### 临界内能

对偶自对偶条件只确定 \(K_c\)，不能单独确定内能。临界内能要用 Onsager 精确解。标准结果是：正方格点 Ising 在临界点的最近邻关联为
\[
\langle \sigma_1\sigma_2\rangle_c=\frac{\sqrt2}{\pi}.
\]
正方格点每自旋平均键数为 \(z/2=2\)，故
\[
u_c=\frac{\langle H\rangle_c}{N}
=
-J\frac{2N}{N}\langle\sigma_1\sigma_2\rangle_c
=
-2J\frac{\sqrt2}{\pi}.
\]
即
\[
\boxed{
u_c=-\frac{2\sqrt2}{\pi}\,J
\approx -0.900316\,J.
}
\]

### 临界指数

二维 Ising 模型的精确临界指数为
\[
\boxed{
\alpha=0,\qquad
\beta=\frac18,\qquad
\gamma=\frac74,\qquad
\delta=15,\qquad
\nu=1,\qquad
\eta=\frac14 .
}
\]
常用标度关系也自洽：
\[
2-α=d\nu=2,
\]
\[
2\beta=\nu(2-\eta)
\quad\text{在 }d=2\text{ 下给 }β=1/8,
\]
\[
\gamma=\nu(2-\eta)=1\cdot\left(2-\frac14\right)=\frac74.
\]
这里 \(\eta=1/4\) 对应临界关联函数在 \(d=2\) 下按 \(r^{-1/4}\) 衰减。

关于 \(\alpha=0\)：它表示比热
\[
C\sim |t|^{-\alpha},\qquad t=\frac{T-T_c}{T_c}.
\]
对二维 Ising，\(\alpha=0\) 不是有限跳变，而是
\[
\boxed{
C\sim -\ln |t|
}
\]
型对数发散。

---

## (d) 自旋 \(s\) 的 Berry 相位

哈密顿量
\[
H(\mathbf n)=-\gamma B\,\mathbf n\cdot\mathbf S,\qquad \gamma B>0.
\]
基态是自旋沿 \(\mathbf n\) 极化的态 \(|s,\mathbf n\rangle\)，即 \(\mathbf n\cdot\mathbf S\) 本征值 \(+s\hbar\) 的态。

采用约定
\[
\gamma_B=i\oint \langle s,\mathbf n|d\,s,\mathbf n\rangle .
\]
对自旋 \(s\) 的相干态支，Berry 曲率为自旋 \(s\) 的“磁单极”曲率：
\[
\mathcal F_{\theta\phi}=-s\sin\theta
\]
在 \(\hbar=1\) 记号下。闭合回路所围的有符号立体角为
\[
\Omega=\int \mathcal F_{\theta\phi}\text{ 的对应面积项}
=2\pi(1-\cos\theta)
\]
对固定的 \(\theta\) 且 \(\phi\) 从 \(0\) 到 \(2\pi\)。因此 Berry 相位为
\[
\boxed{
\gamma_B=-s\,\Omega \pmod{2\pi}.
}
\]
即对固定 \(\theta\) 的圆
\[
\gamma_B=-2\pi s(1-\cos\theta)\pmod{2\pi}.
\]
若采用相反 Berry 连接约定，整体符号反号；对 \(s=1/2\) 的赤道结果在模 \(2\pi\) 下仍为 \(\pi\)。

当 \(s=1/2\)、\(\theta=\pi/2\) 时，
\[
\Omega=2\pi(1-\cos\pi/2)=2\pi,
\]
所以
\[
\gamma_B=-\frac12\Omega=-\pi\equiv \pi\pmod{2\pi}.
\]
因此该情形下 Berry 相位不是 \(\Omega\) 本身；\(\Omega=2\pi\equiv0\pmod{2\pi}\)，而
\[
\boxed{\gamma_B=\pi\pmod{2\pi}}
\]
其带符号值为 \(-\Omega/2\)，即大小为所围立体角的一半，符号由基态沿 \(\mathbf n\) 极化这一约定决定。动态相位 \(e^{-i\int Edt/\hbar}\) 不在 Berry 相位内。