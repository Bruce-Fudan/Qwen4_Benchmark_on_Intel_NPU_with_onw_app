下面分四题给出关键推导与结果。

---

## (a) 氢原子 \(n=2\) 的线性 Stark 效应

基矢取
\[
\{|2s\rangle,|2p_0\rangle,|2p_{+1}\rangle,|2p_{-1}\rangle\}.
\]
微扰
\[
H'=e\mathcal E z,\qquad z=r\cos\theta .
\]

\(z\) 是奇宇称算符，且只对应球张量分量 \(q=0\)，所以矩阵元满足选择定则
\[
\Delta \ell=\pm1,\qquad \Delta m=0.
\]
因此在 \(n=2\) 子空间中：

- \(\langle 2s|z|2s\rangle=\langle 2p_m|z|2p_m\rangle=0\)：奇宇称算符的对角元为零。
- \(z\) 不连接 \(|2p_{\pm1}\rangle\) 与子空间中其他 \(m=\pm1\) 态；唯一同 \(m\) 的是自身，仍为零。
- 唯一非零非对角元是
  \[
  \langle 2s|z|2p_0\rangle=-3a_0.
  \]

于是
\[
H'=
\begin{pmatrix}
0&-3ea_0\mathcal E&0&0\\
-3ea_0\mathcal E&0&0&0\\
0&0&0&0\\
0&0&0&0
\end{pmatrix}.
\]
记
\[
\Delta:=3ea_0\mathcal E>0.
\]
则 \(H'\) 在 \(|2s\rangle,|2p_0\rangle\) 子块中本征值为 \(\pm\Delta\)，对应零级好本征态
\[
\boxed{
|+\rangle=\frac{|2s\rangle-|2p_0\rangle}{\sqrt2},\quad
|-\rangle=\frac{|2s\rangle+|2p_0\rangle}{\sqrt2}
}
\]
对应一阶能量修正分别为 \(+\Delta,-\Delta\)。而 \(|2p_{\pm1}\rangle\) 不被混合，能量修正为 \(0\)。

因此一阶修正后的总能量为
\[
\boxed{
E_2^{(0)}+\Delta,\quad E_2^{(0)}-\Delta,\quad E_2^{(0)},\quad E_2^{(0)}
}
\]
其中
\[
E_2^{(0)}=-\frac{13.6\ \mathrm{eV}}{4}=-3.40\ \mathrm{eV},\qquad
\Delta=3ea_0\mathcal E.
\]
即能级劈裂为一条移动 \(-\Delta\)、一条移动 \(+\Delta\)，以及仍二重简并的两条 \(m=\pm1\) 态。

---

## (b) Schwarzschild 圆轨道与 ISCO

取赤道面 \(\theta=\pi/2\)，用单位质量守恒量
\[
e=E/m,\qquad \ell=L/m .
\]
径向测地线方程可写为
\[
\left(\frac{dr}{d\tau}\right)^2=e^2-V_{\rm eff}(r),
\qquad
V_{\rm eff}(r)=\left(1-\frac{2M}{r}\right)\left(1+\frac{\ell^2}{r^2}\right).
\]

圆轨道要求
\[
V_{\rm eff}(r)=e^2,\qquad V_{\rm eff}'(r)=0.
\]
由
\[
V_{\rm eff}'(r)=0
\]
得到
\[
\boxed{
\ell^2=\frac{Mr^2}{r-3M}
}
\]
以及
\[
\boxed{
e^2=\left(1-\frac{2M}{r}\right)\left(1+\frac{\ell^2}{r^2}\right)
=\frac{(r-2M)^2}{r(r-3M)}.
}
\]

要有有限实数比角动量，必须
\[
\ell^2>0\quad\Longleftrightarrow\quad r>3M.
\]
所以有质量粒子的圆轨道存在当且仅当
\[
\boxed{r>3M.}
\]
\(r=3M\) 是光子圆轨道极限，有质量粒子需要发散的 \(e,\ell\)。

稳定性由 \(V_{\rm eff}''(r)\) 判定。代入圆轨道条件得
\[
V_{\rm eff}''(r)
=
\frac{2M(r-6M)}{r^3(r-3M)}.
\]
在 \(r>3M\) 上分母为正，因此
\[
V_{\rm eff}''>0
\quad\Longleftrightarrow\quad
\boxed{r>6M}.
\]
故稳定圆轨道要求 \(r>6M\)，最内稳定圆轨道 ISCO 在
\[
\boxed{r_{\rm ISCO}=6M.}
\]

在 \(r=6M\) 处：
\[
e=\sqrt{\frac{(6M-2M)^2}{6M(6M-3M)}}
=\sqrt{\frac{16M^2}{18M^2}}
=\boxed{\frac{2\sqrt2}{3}},
\]
\[
\ell^2=\frac{M(36M^2)}{6M-3M}=12M^2
\quad\Rightarrow\quad
\boxed{\frac{L}{M}=\frac{\ell}{M}=2\sqrt3.}
\]

坐标角速度
\[
\Omega=\frac{d\phi}{dt}
=
\frac{d\phi/d\tau}{dt/d\tau}
=
\sqrt{\frac{M}{r^3}}.
\]
因此
\[
\boxed{
\Omega_{r=6M}=\sqrt{\frac{M}{(6M)^3}}
=\frac{1}{6\sqrt6\,M}.
}
\]

---

## (c) 二维方格 Ising 模型的临界温度与临界指数

对偶关系为
\[
\sinh(2K)\sinh(2K^*)=1.
\]
正方格点在 \(K\leftrightarrow K^*\) 下自对偶，临界点满足 \(K_c=K_c^*\)，故
\[
\sinh^2(2K_c)=1.
\]
取正值得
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
和
\[
\boxed{
T_c=\frac{J}{k_BK_c}
=
\frac{2J}{k_B\ln(1+\sqrt2)}
\approx
2.269185\,\frac{J}{k_B}.
}
\]

临界点每自旋内能需要完整 Onsager 精确解；仅由题中给定的对偶关系只能推出 \(K_c\)。采用标准结果，对本哈密顿量归一化，
\[
\boxed{
u_c=\frac{\langle H\rangle_c}{N}=-\sqrt2\,J.
}
\]

二维 Ising 普适类的精确临界指数为
\[
\boxed{
\alpha=0,\qquad
\beta=\frac18,\qquad
\gamma=\frac74,\qquad
\delta=15,\qquad
\nu=1,\qquad
\eta=\frac14.
}
\]
其中 \(\eta=1/4\) 可由
\[
2\beta=\nu(d-2+\eta),\qquad d=2
\]
核对：\(2(1/8)=1/4=\eta\)。

\(\alpha=0\) 在本题的二维 Ising 情形中对应的是比热的**对数发散**：
\[
C\sim -A\ln |T-T_c|
\]
型奇性，而不是比热有限跳变。等价地，自由能奇异部分含 \( |t|\ln|t| \) 项，\(t=(T-T_c)/T_c\)。

---

## (d) 自旋 \(s\) 的 Berry 相位

固定 \(\theta\)，让
\[
\mathbf n(\phi)=(\sin\theta\cos\phi,\sin\theta\sin\phi,\cos\theta),
\qquad
\phi:0\to2\pi.
\]
该闭合回路包围的有向立体角为
\[
\Omega=\int_0^{2\pi}d\phi\int_0^\theta\sin\theta'\,d\theta'
=
\boxed{2\pi(1-\cos\theta)}.
\]

对沿 \(\mathbf n\) 极化的自旋相干态 \(|s,\mathbf n\rangle\)，取规范
\[
|s,\mathbf n\rangle=e^{-i\phi S_z/\hbar}\cdots |s,s\rangle ,
\]
Berry 连接为
\[
A_\phi
=
i\left\langle s,\mathbf n\left|\frac{\partial}{\partial\phi}\right|s,\mathbf n\right\rangle
=
-s(1-\cos\theta).
\]
因此 Berry 相位
\[
\gamma_B
=
\oint A_\phi\,d\phi
=
-2\pi s(1-\cos\theta)
=
\boxed{-\,s\,\Omega\quad(\mathrm{mod}\ 2\pi)}.
\]

当 \(s=1/2\)、\(\theta=\pi/2\) 时，
\[
\Omega=2\pi,
\qquad
\gamma_B=-\frac12\Omega=-\pi
\equiv \pi \quad(\mathrm{mod}\ 2\pi).
\]
所以
\[
\boxed{\gamma_B=-\pi\equiv\pi\pmod{2\pi}.}
\]
与 \(\Omega\) 的比较为
\[
\boxed{\gamma_B=-\Omega/2}
\]
对 \(s=1/2\) 成立；即相位大小等于半个包围立体角，自旋量子化界面态获得符号 \(e^{i\gamma_B}=-1\)。若只取模 \(2\pi\)，\(-\pi\) 与 \(+\pi\) 等价。