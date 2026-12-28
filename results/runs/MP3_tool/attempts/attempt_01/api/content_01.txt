1. **核心概括**  
研究用矩阵–向量乘积估计 PSD 矩阵的迹。NHS 先以高斯随机 Nyström 捕获主谱，再对残差作方差缩减 Hutchinson。已证 \(m\ge C\varepsilon^{-2}r_s(A)\log(1/\delta)\) 时相对误差 \(\le\varepsilon\)，并给 rank 版；实验仅在指定合成设置下显示优于 Hutch++/Hutchinson。

2. **数值代入与证据边界**  
按概率界中常用的自然对数计算 Theorem 1.1 的充分样本量阈值：
\[
m\ge C\varepsilon^{-2}r_s(A)\log(1/\delta)
=4\cdot (0.05)^{-2}\cdot 25\cdot \log(100).
\]
其中
\[
(0.05)^{-2}=400,\qquad 4\cdot 400\cdot 25=40000,
\]
\[
40000\log(100)=40000\times 4.605170186\approx 184206.8.
\]
因此若取整数，\(m\ge \lceil 184206.8\rceil=184207\)。

摘要实验中 \(m=200\)，所以
\[
\frac{184207}{200}\approx 921.0,
\]
即实验用的 \(m\) 约为该阈值千分之一；同时 \(200/n=200/10^4=2\%\)。这不能支持“实际中 \(m=200\) 已经足够”的一般结论。原因：定理只给出充分条件，不证明更小的 \(m\) 必然失败；但也不能由它推出 \(200\) 充分。实验没有说明对应的 \(\varepsilon,\delta\)，50 次试验的“平均相对误差”也不是高概率保证，且只是单一合成谱设置。

3. **定理 1.2 是否构成实质改进？**  
对 PSD 矩阵，设正特征值为 \(\lambda_1\ge\cdots\ge\lambda_r>0\)，则
\[
r_s(A)=\frac{\operatorname{tr}(A)}{\|A\|_2}
=\frac{\sum_{i=1}^r\lambda_i}{\lambda_1}.
\]
因为 \(\lambda_i\le\lambda_1\)，有
\[
r_s(A)\le r=\operatorname{rank}(A);
\]
又 \(\sum_i\lambda_i\ge\lambda_1\)，所以 \(r_s(A)\ge 1\)。因此
\[
1\le r_s(A)\le \operatorname{rank}(A).
\]

所以 Theorem 1.2 用 \(r\) 替换 Theorem 1.1 的 \(r_s(A)\)，在谱相关因子上不可能一致更优：当 \(r_s(A)<r\) 时 Theorem 1.1 更好；当所有非零特征值相等，即 \(r_s(A)=r\) 时二者同阶，只剩常数差别。若低秩矩阵的非零谱相差很大，则 \(r_s(A)\ll r\)，Theorem 1.1 明显更优。因此，除非补充假设如非零特征值同量级使 \(r_s(A)=\Theta(r)\)，或 \(C'\) 有显著优势，Theorem 1.2 并不是相对 Theorem 1.1 的一致实质改进；它更像是给出 rank 参数版本及 rank 线性最优性讨论。

4. **“Dimension-free” 的含义与边界**  
这里的 “dimension-free” 按摘要定义是：界中没有显式因子 \(n\)，也没有显式 \(\kappa(A)\)。但这不等于对 \(n\) 完全无依赖，因为界仍依赖矩阵量 \(r_s(A)\)，而
\[
r_s(A)\le \operatorname{rank}(A)\le n.
\]
例如取
\[
A_n=\operatorname{diag}(1,1,\ldots,1,1/n)\in\mathbb R^{n\times n}.
\]
则 \(\|A_n\|_2=1\)，\(\operatorname{tr}(A_n)=n-1+1/n\)，故
\[
r_s(A_n)=n-1+\frac1n=\Theta(n),
\]
且 \(\kappa(A_n)=n\)。于是对固定 \(\varepsilon,\delta\)，Theorem 1.1 给出的充分样本量为
\[
m\ge C\varepsilon^{-2}\Theta(n)\log(1/\delta)=\Theta(n).
\]
所以最坏情况下样本量仍与 \(n\) 同阶。

“不显式依赖 \(\kappa(A)\)”也不等于“对任意病态矩阵都容易估计”。该界把病态谱的影响部分转移到了 \(r_s(A)\) 中：若许多小特征值共同贡献迹，\(r_s(A)\) 可以很大，样本量仍可能很大；若只有一个主导特征值、其余很小，则相对迹误差可能 insensitive to tiny eigenvalues。并且定理只保证相对迹误差，不保证能分辨最小特征值或处理其他目标如 log-det。

5. **实验与外推的批判**  
仅凭摘要至少有以下问题：

- \(C,C'\) 未给出，实验也未说明对应的 \(\varepsilon,\delta\)。在 \(r_s=25,\varepsilon=0.05,\delta=0.01,C=4\) 下，理论阈值为 \(1.84\times 10^5\)，远大于实验 \(m=200\)，因此实验不能验证该高概率保证。
- 只报告 50 次试验的平均相对误差及“标准差降低 3.2 倍”，没有置信区间、尾概率、失败率或误差随 \(m\) 的 scaling，难以判断稳健性。
- 谱细节不足：幂律指数、planted outlier 强度、\(\lambda_{\min}\)、以及 \(r_s=25\) 与 \(\kappa=10^6\) 如何同时实现都未给出。
- Theorem 1.2 的 rank 依赖和“最优性”没有对应实验；有限精度、streaming、indefinite 也明确未检验。

一个对照实验可这样设计：

- **矩阵谱**：取 \(n=10^4\)。对给定 \(\kappa\) 与目标稳定秩 \(s\)，构造对角 PSD 特征值
  \[
  \lambda_i=i^{-\alpha}\quad(i\le p),\qquad
  \lambda_i=\kappa^{-1}\quad(i>p),
  \]
  其中 \(\lambda_1=1\) 为 planted outlier，并强制 \(p^{-\alpha}\ge\kappa^{-1}\)。实际稳定秩为
  \[
  r_s=\sum_{i=1}^p i^{-\alpha}+(n-p)/\kappa,
  \]
  数值调节 \(p,\alpha\) 使 \(r_s\) 接近目标 \(s\)。同时检查可行性 \(s\gtrsim n/\kappa\)。可再乘以随机正交矩阵 \(Q\Lambda Q^T\) 以去除对角基偏好。
- **参数网格**：例如 \(\kappa\in\{10^6,10^9\}\)，\(s\in\{5,25,100,500\}\)，并记录每个矩阵实际 \(r_s,\kappa,\operatorname{rank}\)。
- **对比算法**：NHS、Hutch++、标准 Hutchinson；另加 Nyström-only 与 residual-only 消融。各算法使用相同总 \(m\)，Hutch++ 按其标准比例分配 \(m_1,m_2\)。
- **\(m\) 取值**：固定 \(s\) 时，对不同的 \(\kappa\) 使用同一组 \(m\)，避免混淆。可取
  \[
  m\in\{200,\ 2\times10^3,\ 2\times10^4,\ 1.84\times10^5\},
  \]
  其中 \(1.84\times10^5\) 对应 \(s=25,\varepsilon=0.05,\delta=0.01,C=4\) 的 Theorem 1.1 阈值；若 \(m^3\) 开销过大，则用 \(m=q\cdot 4\varepsilon^{-2}s\log(1/\delta)\)，\(q\in\{10^{-3},10^{-2},10^{-1}\}\) 并报告常数。
- **评价指标**：用精确特征值求 \(\operatorname{tr}(A)\)；每次试验报告
  \[
  \frac{|\widehat{\operatorname{tr}}(A)-\operatorname{tr}(A)|}{\operatorname{tr}(A)}.
  \]
  至少 1000 次独立试验，报告均值、中位数、标准差、95/99 分位数、超过 \(0.05\) 的概率、bootstrap 置信区间；并画误差随 \(\log m\) 与 \(\log\kappa\) 的曲线，比较 NHS 相对 Hutch++/Hutchinson 的改善是否随 \(\kappa\) 增大而消失。