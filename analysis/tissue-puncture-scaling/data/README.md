# 数据说明

`obaid2026_penetration_force.csv` 记录微丝穿刺脑组织的力，来源是 Obaid 等（PNAS 2026；bioRxiv 10.1101/2020.09.21.306498）。

| 列 | 含义 |
|---|---|
| `diameter_um` | 微丝直径，μm |
| `force_uN` | 穿刺力均值，μN |
| `force_sd_uN` | 标准差，μN |
| `condition` | 活体或离体、尖端形状 |
| `source` | 图号或正文位置 |

- 15 μm 和 100 μm 两行取自预印本正文，其余空格待从图中数字化。
- 预印本里 7.5 μm 的数据是离体测量（n = 3），填写时在 `condition` 中注明。
- 数字化完成后，对照 PNAS 正式版核对一遍数值。
