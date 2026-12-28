# MP2 — 理论物理广度与深度：四个独立推导

- id: `MP2`
- category: `math_physics`
- runs: `pure`, `tool`
- points: 100
- system_prompt: `default`
- tool_policy: tool 组允许请求执行 Python；pure 组不执行任何工具。

## User Prompt

以下四题彼此独立，每题 25 分。请给出关键推导与最终结果；仅有结论不得满分。

### (a) 氢原子 \(n=2\) 的线性 Stark 效应

考虑氢原子，忽略自旋，取电子电荷为 \(-e\)（\(e>0\)），沿 \(+z\) 方向加均匀弱电场 \(\mathcal E\)，微扰哈密顿量为
\[
H'=e\mathcal E z .
\]
在 \(n=2\) 简并子空间 \(\{|2s\rangle,|2p_0\rangle,|2p_{+1}\rangle,|2p_{-1}\rangle\}\) 内，求一阶微扰的全部能量本征值及对应的零级好本征态。需明确说明哪些态混合、哪些不混合，并给出 \(H'\) 在该子空间中的矩阵元（可用已知氢原子矩阵元 \(\langle 2s|z|2p_0\rangle=-3a_0\)，但请说明其余矩阵元为何为零）。

### (b) Schwarzschild 时空的圆轨道与 ISCO

取几何单位制 \(G=c=1\)。Schwarzschild 度规为
\[
ds^2=-\left(1-\frac{2M}{r}\right)dt^2+\left(1-\frac{2M}{r}\right)^{-1}dr^2+r^2(d\theta^2+\sin^2\theta\,d\phi^2).
\]
对赤道面上的有质量粒子测地线：

1. 从守恒能量 \(E\)、角动量 \(L\) 和径向有效势出发，证明圆轨道存在当且仅当 \(r>3M\)，稳定圆轨道要求 \(r>6M\)，故最内稳定圆轨道（ISCO）在 \(r=6M\)。
2. 求 \(r=6M\) 处圆轨道的坐标角速度 \(\Omega=d\phi/dt\)（无穷远观测者测得）、每单位静止质量比能 \(E\) 和比角动量 \(L/M\) 的精确值。

### (c) 二维方格 Ising 模型的临界温度与临界指数

二维无限大正方格点 Ising 模型
\[
H=-J\sum_{\langle ij\rangle}\sigma_i\sigma_j,\qquad \sigma_i=\pm1,\qquad J>0.
\]
记 \(K=J/(k_BT)\)。已知 Kramers–Wannier 对偶关系
\[
\sinh(2K)\sinh(2K^*)=1,
\]
并且正方格点模型在 \(K\leftrightarrow K^*\) 下自对偶。

1. 由自对偶条件推导临界耦合 \(K_c\) 和临界温度 \(T_c\) 的精确表达式。
2. 写出临界点每自旋内能 \(u_c=\langle H\rangle_c/N\) 的精确值（以 \(J\) 表示），并给出临界指数 \(\alpha,\beta,\gamma,\delta,\nu,\eta\) 的精确值。说明 \(\alpha=0\) 的具体含义（是有限跳变还是对数发散）。

### (d) 自旋 \(s\) 的 Berry 相位

自旋 \(s\) 的粒子处在方向随参数变化的磁场中，哈密顿量取为
\[
H(\mathbf n)=-\gamma B\,\mathbf n\cdot\mathbf S,\qquad \gamma B>0,
\]
其中 \(\mathbf n=(\sin\theta\cos\phi,\sin\theta\sin\phi,\cos\theta)\)，\(\mathbf S\) 为自旋算符，满足 \([S_i,S_j]=i\hbar\varepsilon_{ijk}S_k\)。基态是自旋沿 \(\mathbf n\) 方向极化的态 \(|s,\mathbf n\rangle\)。

让 \(\theta\in(0,\pi)\) 固定，\(\phi\) 从 \(0\) 缓慢增加到 \(2\pi\)，形成闭合回路。求基态的 Berry 相位 \(\gamma_B\) 作为自旋 \(s\) 和立体角 \(\Omega\) 的函数（给出模 \(2\pi\) 的表达式），并计算 \(s=1/2\)、\(\theta=\pi/2\) 时的具体值，与 \(\Omega\) 比较。

## Setting Notes

- 四题独立；请明确标注 (a)(b)(c)(d)。
- 允许使用标准特殊函数/公式，但涉及关键步骤必须说明来源或推导。
- 数值答案不要求近似小数；优先给精确解析表达式。

## Grading Rubric

- (a) 25 分：画出 \(2s,2p_0\) 的 \(2\times2\) 微扰矩阵（10 分）；正确解释 \(m=\pm1\) 因 \(z\) 选择定则 \(\Delta m=0\) 不混合且对角元为零（5 分）；正确给出本征值与归一化好本征态（10 分）。
- (b) 25 分：正确有效势并导出圆轨道条件与稳定性（12 分）；\(\Omega\)、\(E\)、\(L\) 三个精确值各 4 分左右（12 分），单位/量纲正确（1 分）。
- (c) 25 分：正确由 \(\sinh(2K_c)=1\) 得 \(K_c=\frac12\ln(1+\sqrt2)\)、\(T_c=\frac{2J}{k_B\ln(1+\sqrt2)}\)（8 分）；\(u_c=-\sqrt2 J\)（5 分）；六个临界指数全对（10 分）；\(\alpha=0\) 说明为对数发散（2 分）。
- (d) 25 分：正确得到 \(\gamma_B=-s\Omega\pmod{2\pi}\)（或等价约定下整体反号但需自洽，15 分）；\(\Omega=2\pi(1-\cos\theta)\)（4 分）；\(s=1/2,\theta=\pi/2\) 时 \(\gamma_B\equiv\pi\pmod{2\pi}\)（6 分）。

## Reference Solution

### (a) 线性 Stark 效应

选 \(z\) 轴为量子化轴。微扰 \(H'=e\mathcal E z\) 正比于 \(z=r\cos\theta\)，是秩 1 的球张量，满足选择定则 \(\Delta l=\pm1\)、\(\Delta m=0\)。因此在 \(n=2\) 子空间中：

- \(|2p_{+1}\rangle\) 与 \(|2p_{-1}\rangle\) 的 \(m=\pm1\)，与 \(2s\) 的 \(m=0\) 之间没有 \(z\) 矩阵元；而 \(\langle 2p_{\pm1}|z|2p_{\pm1}\rangle=0\)（宇称/角向积分）。它们保持不变。
- \(|2p_0\rangle\) 的对角元 \(\langle 2p_0|z|2p_0\rangle=0\)（宇称），\(|2s\rangle\) 的对角元也为 0（偶宇称）。

唯一非零矩阵元（取实波函数）为
\[
\langle 2s|z|2p_0\rangle=-3a_0,
\]
故
\[
\langle 2s|H'|2p_0\rangle=-3e\mathcal E a_0.
\]
在基 \(\{|2s\rangle,|2p_0\rangle\}\) 中，
\[
H'=\begin{pmatrix}
0 & -3e\mathcal E a_0\\
-3e\mathcal E a_0 & 0
\end{pmatrix}.
\]
本征值为 \(\pm 3e\mathcal E a_0\)。令 \(c=3e\mathcal E a_0\)，则：
\[
E^{(1)}=+c:\quad |+\rangle=\frac{|2s\rangle-|2p_0\rangle}{\sqrt2},
\]
\[
E^{(1)}=-c:\quad |-\rangle=\frac{|2s\rangle+|2p_0\rangle}{\sqrt2},
\]
而
\[
E^{(1)}=0:\quad |2p_{+1}\rangle,\ |2p_{-1}\rangle.
\]
若把微扰写成 \(H'=-e\mathcal E z\)（电子势能符号约定不同），则矩阵元反号、两个混合态的本征值对调，但能级分裂大小 \(6e\mathcal E a_0\) 不变。

### (b) Schwarzschild 圆轨道

取赤道面 \(\theta=\pi/2\)，四速度归一化 \(g_{\mu\nu}\dot x^\mu\dot x^\nu=-1\)（点表示仿射参数导数）。两个 Killing 矢量给出守恒量
\[
E=\left(1-\frac{2M}{r}\right)\dot t,\qquad
L=r^2\dot\phi.
\]
由归一化条件得到径向方程
\[
\dot r^2+V_{\rm eff}(r)=E^2,\qquad
V_{\rm eff}(r)=\left(1-\frac{2M}{r}\right)\left(1+\frac{L^2}{r^2}\right).
\]
圆轨道要求 \(\dot r=0\) 且 \(\ddot r=0\)，即 \(V_{\rm eff}=E^2\) 且 \(V'_{\rm eff}=0\)。先展开
\[
V_{\rm eff}(r)=1-\frac{2M}{r}+\frac{L^2}{r^2}-\frac{2ML^2}{r^3},
\]
于是
\[
V'_{\rm eff}(r)=\frac{2M}{r^2}-\frac{2L^2}{r^3}+\frac{6ML^2}{r^4}
=\frac{2}{r^4}\bigl(Mr^2-L^2r+3ML^2\bigr).
\]
令 \(V'_{\rm eff}=0\) 得
\[
L^2=\frac{Mr^2}{r-3M},
\]
因此必须有 \(r>3M\)，并且 \(L^2>0\)。这给出圆轨道存在的条件 \(r>3M\)。

稳定性由 \(V''_{\rm eff}(r)>0\)（极小值）判定。对 \(V'_{\rm eff}=0\) 的圆轨道计算：
\[
V''_{\rm eff}(r)=-\frac{4M}{r^3}+\frac{6L^2}{r^4}-\frac{24ML^2}{r^5}.
\]
代入 \(L^2=Mr^2/(r-3M)\)：
\[
V''_{\rm eff}(r)=\frac{2M(r-6M)}{r^3(r-3M)}.
\]
故稳定圆轨道要求 \(r>6M\)；\(r=6M\) 为稳定与不稳定圆轨道的临界点，即 ISCO。

在 \(r=6M\)：
\[
\Omega=\frac{d\phi}{dt}=\frac{\dot\phi}{\dot t}.
\]
圆轨道测地线还满足 \(V'_{\rm eff}=0\)，且由 \(E=(1-2M/r)\dot t\)、\(L=r^2\dot\phi\) 以及 \(r=\) 常数可得标准结果
\[
\Omega=\sqrt{\frac{M}{r^3}}.
\]
在 \(r=6M\)：
\[
\Omega=\frac{1}{6^{3/2}M}=\frac{1}{6\sqrt6\,M}.
\]
能量与角动量：由 \(E^2=V_{\rm eff}(r)\) 和 \(L^2=Mr^2/(r-3M)\)，
\[
E^2=\frac{(r-2M)^2}{r(r-3M)},\qquad
L^2=\frac{Mr^2}{r-3M}.
\]
代入 \(r=6M\)：
\[
E=\frac{1-2/6}{\sqrt{1-3/6}}=\frac{2/3}{1/\sqrt2}=\frac{2\sqrt2}{3},
\]
\[
L^2=\frac{M(6M)^2}{3M}=12M^2\quad\Longrightarrow\quad \frac{L}{M}=2\sqrt3.
\]
（取顺行轨道 \(L>0\)；逆行取负号，\(|L|/M=2\sqrt3\)。）

### (c) 二维 Ising 模型

自对偶要求 \(K^*=K\)。代入对偶关系：
\[
\sinh^2(2K_c)=1.
\]
因为 \(K_c>0\)，取正根
\[
\sinh(2K_c)=1
\quad\Longrightarrow\quad
2K_c=\operatorname{arsinh}(1)=\ln(1+\sqrt2),
\]
所以
\[
K_c=\frac{1}{2}\ln(1+\sqrt2),\qquad
T_c=\frac{J}{k_B K_c}=\frac{2J}{k_B\ln(1+\sqrt2)}.
\]
临界点每自旋内能的精确值（Onsager 解）为
\[
u_c=\langle H\rangle_c/N=-\sqrt2\,J.
\]
二维 Ising 的临界指数为
\[
\alpha=0,\quad \beta=\frac18,\quad \gamma=\frac74,\quad
\delta=15,\quad \nu=1,\quad \eta=\frac14.
\]
其中 \(\alpha=0\) 表示比热在 \(T_c\) 处是对数发散 \(C\sim A\ln|T-T_c|^{-1}\)，而不是有限跳变。（对比：平均场理论给出 \(\alpha=0\) 的有限跳变以及 \(\beta=1/2,\gamma=1,\delta=3,\nu=1/2,\eta=0\)，与二维精确值不同。）

### (d) Berry 相位

取 \(\hbar=1\)（最后结果与 \(\hbar\) 无关）。对固定 \(\mathbf n\)，自旋沿 \(\mathbf n\) 的基态满足
\[
\mathbf n\cdot\mathbf S\,|s,\mathbf n\rangle=s\,|s,\mathbf n\rangle.
\]
在 \(|\mathbf n\rangle=e^{-i\phi S_z}e^{-i\theta S_y}|s,s\rangle\) 的规范下，Berry 联络为
\[
\mathcal A_\phi=i\langle s,\mathbf n|\partial_\phi|s,\mathbf n\rangle.
\]
利用旋转群表示（自旋 \(s\) 的权为 \(-s,\dots,s\)），可得
\[
\mathcal A_\phi=-s(1-\cos\theta)
\]
（等价地，\(|\mathbf n\rangle\) 的相位在绕 \(z\) 轴一周时积累 \(-s\Omega\)）。沿 \(\phi:0\to2\pi\) 闭合回路，
\[
\gamma_B=\int_0^{2\pi}\mathcal A_\phi\,d\phi
=-2\pi s(1-\cos\theta)=-s\Omega\pmod{2\pi},
\]
其中回路所张立体角
\[
\Omega=\int_0^{2\pi}\int_0^\theta\sin\theta'\,d\theta'\,d\phi
=2\pi(1-\cos\theta).
\]
（若把回路定向或基态相位约定反过来，整体符号相反；关键是相位等于 \(-s\) 乘以立体角模 \(2\pi\)。）

对 \(s=\frac12\)、\(\theta=\frac\pi2\)：
\[
\Omega=2\pi(1-0)=2\pi,\qquad
\gamma_B=-\frac12\cdot2\pi=-\pi\equiv\pi\pmod{2\pi}.
\]
即自旋 \(1/2\) 绕赤道一周，Berry 相位为 \(\pi\)，是立体角 \(2\pi\) 的一半（带负号）。
