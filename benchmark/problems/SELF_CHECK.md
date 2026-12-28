# 题目自检记录

自检日期：2026-12-28（未调用任何模型端点；仅本地静态检查、参考解运行与数值核验）。

## 题量与结构

| 类别 | 题号 | 题目 | runs |
|---|---|---|---|
| 数学物理 | MP1 | 有限群上同调零化（抽象代数证明） | pure, tool |
| 数学物理 | MP2 | 理论物理广度与深度：Stark / Schwarzschild ISCO / 2D Ising / Berry 相位 | pure, tool |
| 数学物理 | MP3 | 长 arXiv 摘要精读与批判性分析（合成长摘要） | pure, tool |
| 数学物理 | MP4 | 精确积分、高精度数值与渐近展开 | pure, tool |
| 数学物理 | MP5 | 横场 Ising 链精确对角化（N=10，hz=0 与 0.3） | pure, tool |
| 科学推理 | S1 | 电化学热力学与 Nernst 方程 | default |
| 科学推理 | S2 | 双组传染病下一代矩阵与最优疫苗分配 | default |
| 科学推理 | S3 | 随机鼓励设计、工具变量与 LATE | default |
| 项目级编程 | C1 | 快照隔离 MVCC 键值存储 | default |
| 项目级编程 | C2 | 迷你 SQL 查询引擎 | default |
| 项目级编程 | C3 | 确定性 DAG 工作流调度器 | default |
| Agent | A1 | 修复 interval_tools 多个 bug | default |
| Agent | A2 | 损坏日志清洗、去重与汇总 | default |
| Agent | A3 | Todo CLI 增加持久化 undo/redo 与原子写入 | default |

共 14 个题目组，19 个 run（数学物理 5 题 × 2 设置 = 10，其余 9）。

## 自检结果

1. `manifest.json` 通过 `json.tool` 校验。
2. 答案关键数值核对（`scripts/check_values.py`）：S1/S2/S3/MP2 全部通过。
3. MP4 参考脚本 `math_physics/reference/mp4_check.py`：
   - 闭式表达式与 80 位高精度数值积分差为 0；
   - `I = 0.01107533970867194505263427310845259571941...`
   - `F(2) = 0.003157680292918414668868720064176200232828...`
   - 渐近系数 `c3=2/25, c4=-24/125, c5=48/625, c6=672/625` 核对无误。
4. MP5 参考脚本 `math_physics/reference/mp5_ed.py`：稀疏 `eigsh` 与稠密 `eigvalsh` 的 `E0/E1/gap` 一致；残差 ~1e-14；输出与答案表一致。
5. 编程参考解 + 隐藏测试（使用 `.qwen4_bench/venv/bin/python -m pytest`）：
   - C1：18 passed
   - C2：24 passed
   - C3：46 passed（含参数化校验）
6. Agent 参考解 + 可见/隐藏测试：
   - A1：可见 10 passed；隐藏 13 passed（初始工作区可见测试 6 failed / 4 passed，非平凡）
   - A2：隐藏 3 passed（初始工作区 2 failed / 1 passed）
   - A3：隐藏 11 passed（初始工作区 10 failed / 1 passed）
7. 文件中未发现占位性错误、条件恒假代码或未清理的草稿标记；各题 prompt 与隐藏测试语义一致。
8. 未调用 `http://127.0.0.1:8000/v1`，未执行任何待测模型输出；测试环境仅位于 `.qwen4_bench/` 内，未安装软件、未修改外部文件或系统设置。

## 补充：符号验证与联网核对（2026-12-28 补做）

- `scripts/verify_symbolic.py`（SymPy）通过：Stark 矩阵元 \(-3a_0\)、Schwarzschild 有效势/ISCO 的 \(L^2,E,L/M,\Omega\)、Ising \(K_c\) 与 \(u_c=-\sqrt2 J\)、Berry 相位 \(\gamma=-\Omega/2\)（spin-1/2）、S2 的 \(M\) 与 \(M_{\rm eff}\) 特征值。
- 联网检索核对的关键外部事实：
  - 氢原子 \(n=2\) 线性 Stark 矩阵元量值 \(3a_0\)、分裂 \(\pm3eEa_0\)；
  - Schwarzschild ISCO：\(r=6M\)，\(E=\sqrt{8/9}\)，\(L=2\sqrt3M\)；
  - 2D 方格 Ising：\(k_BT_c/J=2/\ln(1+\sqrt2)\)，临界指数 \((\alpha,\beta,\gamma,\delta,\nu,\eta)=(0_{\log},1/8,7/4,15,1,1/4)\)，Kramers–Wannier 对偶关系 \(\sinh(2K)\sinh(2K^*)=1\)；
  - Ag/AgCl 标准电极电位约 \(0.22233\ \mathrm V\)；由标准熵估算该电池 \(\Delta_rS^\circ\approx-124.98\ \mathrm{J\,mol^{-1}K^{-1}}\)，对应 \(\partial E^\circ/\partial T\approx-6.48\times10^{-4}\ \mathrm{V\,K^{-1}}\)，与题设 \(-6.45\times10^{-4}\ \mathrm{V\,K^{-1}}\) 自洽；
  - Berry 相位自旋 \(1/2\) 为立体角一半（带负号约定），自旋 \(s\) 为 \(-s\Omega\pmod{2\pi}\) 的相干态结果一致。
- MP3 的“arXiv 摘要”为基准测试合成的匿名文本，明确标注为合成，不依赖真实文献；S2/S3 为自包含定量推理题，答案由给定参数推导并由脚本验证。
