# 批改汇总（内部，待用户审阅）

| run_id | 类别 | 状态 | 得分 |
|---|---|---|---:|
| MP1_pure | math_physics | completed | 100.0 |
| MP1_tool | math_physics | completed | 100.0 |
| MP2_pure | math_physics | completed | 95.0 |
| MP2_tool | math_physics | completed | 99.5 |
| MP3_pure | math_physics | completed | 100.0 |
| MP3_tool | math_physics | completed | 98.0 |
| MP4_pure | math_physics | completed | 70.0 |
| MP4_tool | math_physics | completed | 100.0 |
| MP5_pure | math_physics | completed | 52.0 |
| MP5_tool | math_physics | completed | 100.0 |
| S1 | science | completed | 100.0 |
| S2 | science | completed | 100.0 |
| S3 | science | completed | 100.0 |
| C1 | coding | completed | 100.0 |
| C2 | coding | completed | 70.8 |
| C3 | coding | completed | 100.0 |
| A1 | agent | completed | 100.0 |
| A2 | agent | completed | 100.0 |
| A3 | agent | completed | 100.0 |

## 类别平均分

- math_physics: 91.45（n=10）
- science: 100.0（n=3）
- coding: 90.27（n=3）
- agent: 100.0（n=3）

## 分项平均

- pure: 83.4（n=5）
- tool: 99.5（n=5）
- science: 100.0（n=3）
- coding: 90.27（n=3）
- agent: 100.0（n=3）

## 总平均：93.96（19 runs）

详细逐题底稿见 `grading/<QID>.md` 与 `<QID>.json`。

注：A1 按修复方案实际正确性计 100（执行其给出的 heredoc 修复脚本后可见 10/10、隐藏 13/13 全通过），同时在 A1 明细中保留“用 shell 文本代替 Python 工具动作、原始 sandbox 未落盘”的指令/工具协议遵循备注。
