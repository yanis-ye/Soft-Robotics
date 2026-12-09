# 软组织刺入的标度分析

状态：2026-12-08 已执行。七组活体主检验因缺两组而无法判断，已完成五组描述性拟合。见[分析结果和复算方法](../analysis/tissue-puncture-scaling/results.md)。

## 问题

细长器件压在脑组织上（剪切模量约 1 kPa），多大的力会刺穿组织？这个临界力怎样随尖端半径 R 变化？

## 假设

刺穿方式和临界力由无量纲数 Λ = Γ/(μR) 控制，其中 Γ 是断裂能，μ 是剪切模量，R 是尖端半径。

- Λ ≫ 1：断裂功主导，F ∝ ΓR，穿刺力随直径线性增长。
- Λ ≪ 1：弹性功主导，F ∝ μR²，穿刺力随截面积增长。
- 两区的交界半径约为 Γ/μ。

## 已有依据

| 内容 | 来源 |
|---|---|
| 穿刺力写成弹性功与断裂功两项：F_p = πμa₁² + 2aG_c；并给出 I 型裂纹条件 G_c/(μR) ≤ π | Montanari 等，Soft Matter 2023 |
| F_p/(μR²) = 2(G_c/μR)(a/R) + S_p/(μR²)；G_c/(μR) 大时 F_p ∝ G_c·R | Fregonese 等，arXiv 2304.13838 |
| 软固体穿刺存在应力控制和能量控制两种破坏 | Fakhouri 等，Soft Matter 2015 |
| 脑组织断裂能 Γ ≈ 1.5–8.9 J/m²（针致空化测量） | Dougan 等，Biophysical Journal 2022 |
| 人脑组织剪切模量 μ ≈ 0.4–1.4 kPa | Budday 等，Acta Biomaterialia 2017 |
| 7.5–100 μm 微丝活体穿刺，穿刺力随直径线性增长；预印本中 15 μm 约 185 μN，100 μm 约 1610 μN | Obaid 等，PNAS 2026 |
| 用 Γ/W* 定义材料长度，裂口短于它时可拉伸性几乎不受影响 | Chen、Wang、Suo，Extreme Mechanics Letters 2017 |

文献中的 G_c 即本文的 Γ。

由此得到 Γ/μ ≈ 1–22 mm。半径 3.75–50 μm 的微丝对应 Λ ≈ 20–6000，理论预期穿刺力随直径线性增长。

## 步骤

### 第 1 天（12-08）：推导

1. 从两项能量平衡出发，推出 Λ ≫ 1 和 Λ ≪ 1 两个极限，以及交界半径。
2. 对照 Montanari 等的 I 型裂纹条件和 Fregonese 等的分区，判断脑组织和微丝落在哪种机制里。
3. 把推导写成一页笔记，放在 `analysis/tissue-puncture-scaling/derivation.md`。

### 第 2 天（12-09）：检验与推论

1. 先填写 [`PREREGISTRATION.md`](../analysis/tissue-puncture-scaling/PREREGISTRATION.md) 并提交，再看数据。这次提交的时间，就是判据先于拟合写定的记录。
2. 从 Obaid 等的图中数字化七个直径的穿刺力，填入 [`obaid2026_penetration_force.csv`](../analysis/tissue-puncture-scaling/data/obaid2026_penetration_force.csv)。
3. 拟合 F = αD + βD²，按预注册判据给出支持、否定或无法判断。
4. 画一张 Λ 轴上的分区图，标出微丝数据、交界半径和毫米级器件所在的范围。可对照的压强量级：超轻柔水下夹爪每指约 0.0455 kPa（Sinatra 等，Science Robotics 2019）。
5. 写一段结论，负结果照实写。

## 注意

- 活体穿刺力包含穿透软脑膜（pia）的部分，而 Γ 测的是脑实质；Γ、μ 和穿刺力还来自不同研究和测量方式。三者只能比量级。
- 穿刺力数值取自 bioRxiv 预印本，引用前对照 PNAS 正式版。
- R 指尖端半径。

## 产出

- `derivation.md`：推导笔记
- `PREREGISTRATION.md`：拟合前写定的判据
- `data/`：数字化数据和来源说明
- 一张分区图和一段结论

## 来源

- Montanari M, Brighenti R, Terzano M, Spagnoli A. Puncturing of soft tissues: experimental and fracture mechanics-based study. Soft Matter (2023). https://doi.org/10.1039/d3sm00011g
- Fregonese S, Tong Z, Wang S, Bacca M. Theoretical puncture mechanics of soft compressible solids. arXiv:2304.13838 (2023). https://arxiv.org/pdf/2304.13838
- Fakhouri S, Hutchens SB, Crosby AJ. Puncture mechanics of soft solids. Soft Matter (2015). https://pubs.rsc.org/en/content/articlelanding/2015/sm/c5sm00230c
- Dougan CE, Song Z, Fu H, Crosby AJ, Cai S, Peyton SR. Cavitation induced fracture of intact brain tissue. Biophysical Journal 121(14):2721–2729 (2022). https://pubmed.ncbi.nlm.nih.gov/35711142/
- Budday S, et al. Mechanical characterization of human brain tissue. Acta Biomaterialia 48:319–340 (2017). https://doi.org/10.1016/j.actbio.2016.10.036
- Obaid A, Hanna M-E, Huang S-W, Hu Y-T, Jáidar O, Nix W, Ding JB, Melosh NA, Wu Y-W. Ultrasensitive measurement of brain penetration mechanics and blood vessel rupture with microscale probes. PNAS (2026). https://doi.org/10.1073/pnas.2529147123 ；预印本：https://www.biorxiv.org/content/10.1101/2020.09.21.306498.full.pdf
- Chen C, Wang Z, Suo Z. Flaw sensitivity of highly stretchable materials. Extreme Mechanics Letters 10:50–57 (2017). https://dash.harvard.edu/bitstream/1/33373175/1/flaw_sensitivity_of_highly_stretchable_materials_-_author_final.pdf
- Sinatra NR, et al. Science Robotics (2019)，超轻柔水下夹爪。报道：https://news.harvard.edu/gazette/story/2019/08/ultra-soft-underwater-grippers-reach-next-level-of-perfection
