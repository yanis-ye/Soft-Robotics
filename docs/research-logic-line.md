<!-- 导出自 Claude 文档《研究逻辑线：我的研究 × Bertoldi · Suo · Wood》，2026-12-11。在线文档为正本。 -->

# 研究逻辑线：我的研究 × Bertoldi · Suo · Wood

Dec 11, 2026 · yanis

## 一句话主线

**身体给软器件的输入极少，往往只有一个外磁场或一次推进，所以它走哪条路、怎么动、对组织压多重，必须预先写进材料、几何和机器里。** Suo 管材料这一层，Bertoldi 管几何这一层，Wood 管机器这一层；你的位置是把三层连成一个能被实验否定的设计模型。

这条线来自你自己的结果：同一根固定磁化的纤维靠场输入切换三种步态，血管内探针靠预曲率和导管后退距离在分叉处选支，人工眼外肌的外展效果主要由力臂这一个几何量决定。它也接上你 Stanford SOP 修改稿开头的问题：软机器人压在剪切模量约 1 kPa 的脑组织上，多大的力才不造成伤害。

## 你的研究核心

你的五条研究线索回答的是同一个问题：软器件进入身体的狭窄空间后，能不能按设计的方式运动、受力和变形。贯穿其中的是同一套方法：先找可手推的闭式或标度律，再用独立数值复核，最后写成能被实验否定的判据。

| 方向 | 你做了什么 | 产出与状态 |
| --- | --- | --- |
| 磁控软纤维机器人（NSFC 青年学生基础研究项目，学生负责人） | C++ 三维离散弹性杆求解器，耦合弹性、磁驱动与阻力理论流体力学；神经网络引导的磁化优化；同一根固定磁化的纤维靠场输入切换摆动、滚动、爬行；12 月的预注册模拟中，外场不变，环形通道全间隙从 1.90 mm 收窄到 1.80 mm，纤维从离壁慢漂移变为持续贴壁的负向输运（1.75 mm 时转为正向，12-11 的续篇在两档时间步、两档罚刚度下确认） | 仿真与体外实验吻合；第一作者稿件（Extreme Mechanics Letters，修改中）；受限输运两轮共十个算例 12-11 跑完，数据已公开 |
| 低雷诺数微机器人（USTC Liu Wang 组） | Janus 水凝胶微球的磁取向阈值场与半径的关系，低雷诺数输运与布朗涨落 | Nature Communications 2025（方程推导）；Soft Science 2026（参与初稿） |
| 软体医疗器件（UCLA Ximin He 组） | 人工眼外肌的眼球–肌肉–肌腱耦合模型，指出力臂是主控变量；三段串联设计 J 形被动曲线；Ø18 mm 兔眼台架；双层溶胀补片的心脏短轴有限元 | 兔活体约 20 mT 外展 16.5°，与模型一致（团队测量）；补片使中度工况室间隔曲率半径降 46.6% |
| 水凝胶化学力学理论（UCLA） | 盐致溶胀统计力学模型：独立重写求解器，发现 6 个缺陷，找到推翻原机制结论的反例，用 Masuda 2001 的 69 个 PVA 数据点标定（χ²/自由度 1.20） | 第一作者修订稿（Ye, Liu, He\*）；预测二价硝酸盐在 2.1–2.7 M 发生体积塌缩 |
| 器件决策模型（神经接口、力传感） | 血管内超柔性探针：后退距离闭式 D\* = √(a(2R−a)) − d₀、导槽出口多倾 √(1.5g/R)、多级选支的线性规划命题、十倍台架的预先写定判据；植入式蜂窝弹性网络的力反演：非线性适用范围、可观测性、贝叶斯重建 | 进行中；台架判据 12-04 写定；蜂窝重建把单梁应力误差降 3–5 倍（合成数据） |

**方法签名**：结论先有闭式或标度律，再由独立算法复核（例如选支规则与完整接触求解 230/230 一致），负结果照实写。这套做法分别对上 Suo 组的连续介质与热力学理论、Bertoldi 组的几何驱动逆设计、Wood 组的设计–制造–测试闭环。

**缺口**：你在个人陈述里写过，最想补的是制备和实验（“Fabrication and testing are what I most want to deepen”）。在这条逻辑线里，这一块由 Wood 组承担。

依据：你此前的 SOP、个人陈述、UCLA 成果整理、盐致水凝胶总结、神经接口理论计划和 Honeycomb 研究笔记。Soft-Robotics 仓库现有组织穿刺标度分析（12-09）和磁纤维受限输运模拟（12-10）。

## 三位教授的研究坐标

三位的主要教学领域都是 Harvard SEAS 的 Materials Science & Mechanical Engineering（MSME），在你需要的链条上各管一层：Suo 管材料与组织本身，Bertoldi 管几何怎样把材料响应变成功能，Wood 管把功能做成能进身体的毫米级机器。

| 教授 | 在逻辑线里管的层 | 近两年代表工作（已打开原页核实） |
| --- | --- | --- |
| [Zhigang Suo](https://www.seas.harvard.edu/person/zhigang-suo)，Puckett Professor of Mechanics and Materials | 材料层：软材料与组织的热力学、强度、疲劳与粘附 | 2026 年 6 月报告 [Adhesion between Soft Materials and Tissues](https://www.polyu.edu.hk/pair/news-and-events/upcoming-events/2026/06/20260602-dl-by-prof-suo-zhigang/)（拓扑粘附、分子订书钉、水凝胶网片免缝合吻合）；2026 年 10 月预印本 [Elastic polymer networks of exceptional strength by deconcentrating tension](https://arxiv.org/abs/2610.11837)，水凝胶强度从约 0.05 MPa 提到约 10 MPa；[Sci. Adv. 2023](https://suo.seas.harvard.edu/resource/487pdf) 高强度、低滞后的相分离冻结水凝胶 |
| [Katia Bertoldi](https://www.seas.harvard.edu/person/katia-bertoldi)，Danoff Professor of Applied Mechanics | 几何层：用几何、失稳和多稳态把一个输入编程成多种行为 | [PNAS 2025（Kamp 等）](https://www.nanowerk.com/news2/robotics/newsid=67890.php)：单电机靠橡皮筋的能量排序驱动四个关节，改橡皮筋位置就改写动作顺序；[Nature 2026（Djellouli 等）](https://seas.harvard.edu/news/physics-squeak)：软–硬摩擦界面的开口滑移脉冲；[2026 预印本（Dalklint 等）](https://arxiv.org/pdf/2606.30800)：三维气动软执行器的伴随法形状优化；[2025（Risso 等）](https://archive.aps.org/smt/2025/mar-a63/3)：双螺旋手性杆在拉扭下的屈曲 |
| [Robert Wood](https://seas.harvard.edu/person/robert-wood)，Harry Lewis and Marlyn McGrath Professor | 机器层：毫米到微米尺度机器人的设计、制造与测试 | [Science Robotics 2025](https://micro.seas.harvard.edu/publications.html)：弹尾虫启发的行走–跳跃微机器人、扑翼微机器人安全着陆；[PNAS Nexus 2024](https://seas.harvard.edu/news/2024/12/tapeworm-inspired-tissue-anchoring-mechanism-medical-devices)：绦虫启发的毫米级组织锚定机构，层压折叠制造，展开不到 1 ms；[Science Robotics 2019](https://news.harvard.edu/gazette/story/2019/08/ultra-soft-underwater-grippers-reach-next-level-of-perfection)：超轻柔水下夹爪，每指约 0.0455 kPa |

Suo 组目前 9 人，其中 3 名是 2026 年入学的一年级博士生（[组员页](https://suo.seas.harvard.edu/people.md)）。完整近作见 [Bertoldi 论文页](https://bertoldi.seas.harvard.edu/publications) 和 [Wood 论文页](https://micro.seas.harvard.edu/publications.html)。

## 桥一：你 × Bertoldi，一个输入，让几何来做选择

你和 Bertoldi 共同的问题是：只给一个输入时，怎样让几何和失稳替器件做选择。你的三步态纤维和血管内选支，就是她近作里“物理智能”问题落在身体里的版本。

**你已有的**：同一根固定磁化的纤维只改外场，就在摆动、滚动、爬行之间切换。选支方面，你写出了后退距离闭式 D\* = √(a(2R−a)) − d₀，与完整接触求解 230/230 一致；两级路线的变号规则已有闭式，正在推广成 N 级线性规划命题。导槽间隙让出口多倾 √(1.5g/R)，说明接触和受限本身就在改写行为。12 月的预注册模拟把这一点做成了定量结果：同一根纤维、同一外场，只把环形通道全间隙从 1.90 mm 收窄到 1.80 mm，就从离壁慢漂移变成持续贴壁的负向输运，约 −124 至 −152 μm/周期（见下文“12 月新分析”）。

**她的近作怎么接上**：

- [Kamp 等，PNAS 2025](https://www.nanowerk.com/news2/robotics/newsid=67890.php)：单电机靠橡皮筋的能量排序驱动四个活动部件，改橡皮筋位置就改写动作顺序。你的纤维也是能量地形决定步态，磁化分布扮演橡皮筋的角色。
- [Farhadi、Pernigoni、Melancon、Bertoldi（arXiv 2024，论文页列为 2025）](https://arxiv.org/abs/2410.20818)：单个四度折纸顶点在单一输入下直行或转弯，由几何和驱动角范围决定。这与“推一次、靠曲率选支”同构。
- [Dalklint、Dahlberg、Bertoldi，2026 预印本](https://arxiv.org/pdf/2606.30800)：在非线性有限元上做伴随法形状优化，并用硅胶原型验证。你的降阶杆模型和闭式规则，可以给这类优化提供快速、可解释的内核。
- [Djellouli 等，Nature 2026](https://seas.harvard.edu/news/physics-squeak)：软–硬摩擦界面上的开口滑移脉冲。探针在导管和血管壁上滑动正是软–硬摩擦，而你的出口姿态模型目前只检验了唇口的库仑摩擦。

**交换**：你带去细长结构的降阶模型（离散弹性杆加接触）、可手推的决策规则和事先写定判据的台架方法；你学她组从概念到桌面原型的设计流程和伴随优化。

**桥上的问题**：只有一个输入时，能否用几何和多稳态，把“走哪条路、用哪种步态”做成有裕度、可重编程的离散开关？

## 桥二：你 × Suo，写进材料：溶胀、强度和组织能承受多少

你和 Suo 共用凝胶自由能这门语言：你的盐致溶胀模型在盐浓度趋于零时退回经典 Flory–Rehner 凝胶，这正是他凝胶理论的起点。桥的另一端是他 2026 年报告的主题，软材料与组织的粘附，它对应“软器件压在组织上多重才安全”。

**你已有的**：在刘子潇的框架上独立重写求解器，发现 6 个缺陷，用反例推翻了原稿“脱水与水合依赖结合缺一不可”的结论；用 Masuda 2001 的 69 个 PVA 数据点标定，χ²/自由度 = 1.20，并预测二价硝酸盐在约 2.1–2.7 M 塌缩。你还用差异溶胀设计了室间隔补片，并在眼外肌模型里找出肌腱截面是首要失效瓶颈。

**他的工作怎么接上**：

- [Hong、Zhao、Zhou、Suo，JMPS 2008](https://suo.seas.harvard.edu/publications/theory-coupled-diffusion-and-large-deformation-polymeric-gels)：凝胶中扩散与大变形的耦合理论。你的模型是平衡态；溶胀层“多久起作用”（τ = h²/D）需要这套瞬态理论。
- [Bai 等（含 Suo），APL 2014](https://suo.seas.harvard.edu/resource/334pdf)：加入强水合盐（如 LiCl）能让聚丙烯酰胺凝胶保水、变硬并改变导电性。你的模型把离子水合与结合写成了自由能项，可以把这类现象定量化。
- [Yang、Suo，Nature Reviews Materials 2018](https://www.nature.com/articles/s41578-018-0018-7)：水凝胶作为可拉伸离子导体。对神经接口而言，盐同时决定导电、溶胀和刚度，你的模型能算出三者之间的取舍。
- [Liu 等（含 Suo），Bioactive Materials（2021 年上线）](https://suo.seas.harvard.edu/resource/463pdf)：韧性可吸收水凝胶粘合剂配合磁环完成血管吻合，猪肝移植后存活 38 天。磁与水凝胶在血管里的结合，正是你两条线的交点。
- [2026 年 6 月报告](https://www.polyu.edu.hk/pair/news-and-events/upcoming-events/2026/06/20260602-dl-by-prof-suo-zhigang/) 与 [Zhou 等（含 Suo），arXiv 2026](https://arxiv.org/abs/2610.11837)：软材料–组织粘附，以及靠分散张力把水凝胶强度提到约 10 MPa。长期贴着组织反复受力的器件，正需要这类低滞后、高强度的网络和界面。

**交换**：你带去可审计的求解器验证（52 个参数点、51 项自动化测试）、带留出检验的标定和相变追踪；你学高分子网络的设计与合成，以及断裂、疲劳和粘附的测量。

**桥上的问题**：一个要长期贴着组织工作的软器件，能否从同一个自由能出发，同时预测它在体液里的溶胀、刚度、强度和界面损伤，并据此选材？

## 桥三：你 × Wood，写进机器：做出来、送进去、测得准

Wood 组补的是你自己写下的缺口：制备与测试。你在 Stanford SOP 里提出的问题，即模型里的理想几何、刚度和磁化能否在制造出的器件里忠实再现，正是他的组每天在毫米尺度上回答的问题。

**你已有的**：Ø18 mm 兔眼台架和参数化模具生成器（8 件 3D 打印模具，含 12:1 深宽比细梁槽的排气与脱模设计）；十倍释放台架的四个误差界、2000 次蒙特卡洛功效分析和 12-04 写定的判据；蜂窝弹性网络的力反演，从图像推回应力并给出误差棒（合成数据）。

**他的工作怎么接上**：

- [Sinatra 等（含 Wood），Science Robotics 2019](https://news.harvard.edu/gazette/story/2019/08/ultra-soft-underwater-grippers-reach-next-level-of-perfection)：超轻柔水下夹爪每指约 0.0455 kPa，不到眼睑压在眼球上的十分之一。这给“压多重”一个可比的量级，你要做的是把它和约 1 kPa 的脑组织模量放在同一张图上。
- [Maquignaz 等（含 Wood），PNAS Nexus 2024](https://seas.harvard.edu/news/2024/12/tapeworm-inspired-tissue-anchoring-mechanism-medical-devices)：绦虫启发的组织锚定机构碰到组织即触发，钩爪在 1 ms 内展开刺入。触碰即决策，和你的“接触决定选支”是同一类机械逻辑；钩爪刺入软组织的力学则回到 Suo 的断裂。
- [Becker 等（含 Mahadevan、Wood），PNAS 2022](https://www.arxiv.org/abs/2202.00761)：一束充液弹性细丝靠随机缠绕抓取，不需要反馈。你的离散弹性杆加接触求解器可以直接算缠绕概率，是进入 Wood 组最快的理论切入口。
- [Ramirez Serrano 等（含 Wood），Science Robotics 2025](https://micro.seas.harvard.edu/publications.html)：弹尾虫启发的行走–跳跃微机器人。它和你的三步态纤维一样是多模态运动，只是靠机构而不是磁场切换；同一作者 2024 年还总结了 pop-up MEMS 的设计与快速制造（Adv. Mater. Technol.）。

**交换**：你带去让小尺度机器“先算对再去做”的降阶模型、带功效分析的测试设计和图像力反演；你学层压与软材料的微尺度制造、传感集成，以及快速的设计–制造–测试迭代。

**桥上的问题**：一个毫米级软探针能否在制造后保住设计的曲率和磁化，并在接触组织时自己报告压力，让“压多重”从估算变成测量？

## 统一故事线

三位教授的工作在你需要的链条上首尾相接。材料层决定器件在体液里多软、多强，以及组织能承受多重；几何层在这些约束里决定一个输入下走哪条路、用哪种步态；机器层把设计做成毫米级器件送进身体，并测出它实际压了多重。你的设计模型不是第四层，而是贯穿三层的轴：闭式规则、独立复核和事先写定的判据，这套方法在每一层都用得上。

*（图：三层逻辑链 · 材料、几何、机器与贯穿的设计模型。图只在在线文档里，导出时未保留。）*

每一层向下交出一样具体的东西，测量结果沿右侧回到模型。每条规则都在实验前写定判据，所以任何一层的结论都可以被实验否定。

**每一层交给下一层什么**

- **材料 → 几何**：几何只能在材料划定的范围里找解。溶胀能写入多少曲率、组织能承受多大的接触，都先由材料层定下来。你的筛选已经给出一个例子：要靠溶胀直接选支，曲率半径需要 R ≤ 0.29 mm，而参数扫描最好只做到 0.476 mm。
- **几何 → 机器**：几何层交出的不只是一个设计，还有它的裕度。D\* 和出口姿态容差说明曲率和出口姿态可以偏多少而选择不变，这就是毫米级制造要守住的公差。
- **机器 → 模型**：做出来的器件交回两样测量。制造后的实际曲率和磁化检验几何规则，接触时的实际压力检验材料层给出的组织界限。

**为什么三位缺一不可**：少了材料层，设计没有安全边界；少了几何层，一个输入只能带来一种行为，选不出路；少了机器层，规则只停在仿真和桌面上。这条链上三位各管一段，你的模型负责把三段接起来。

**每一层都有一个能被否定的命题**

- 材料层：细长器件对软组织的损伤方式由 Γ/(μR) 控制（课题 A；目前只是量纲推断的假设）。
- 几何层：探针在分叉处走哪条支路，由后退距离闭式 D\* 预测（十倍台架的判据已在 12-04 写定）。
- 机器层：毫米级探针制造后的曲率仍落在出口姿态容差之内，并能从形变报告接触压力（课题 D）。

**一个器件把三层串起来**：博士阶段可以围绕一根毫米级软探针展开。材料层定它在体液里的刚度和组织能承受的压力，几何层让它只靠一次推进就在分叉处选对支路，机器层把它做出来，并让它报告自己压了多重。对应到下面的课题，C 是几何核心，A 给出界限，D 负责测量。

**英文版主线**（AI 写的；面试开场可参考，Harvard SOP 不能用）：

> In the body, a soft device gets very few inputs, often one magnetic field or one push, so where it goes, how it moves and how hard it presses on tissue must be built into its material, its geometry and its construction. I build the models that connect these three layers, and the tests that could prove them wrong.

## 具体课题

五个课题按“材料 → 几何 → 机器”排列，每个都从你已有的结果出发。建议博士主线是 C：A 给出不能越过的组织界限，D 负责在真实器件上测出来，B 和 E 是进组后最快能上手的支线。

| 课题（对应教授） | 要回答的问题 | 你的起点 | 第一步 |
| --- | --- | --- | --- |
| A. 类脑组织的接触安全包络（Suo 主，Wood 测试） | 细长软器件以不同尖端半径和速度压、滑过剪切模量约 1 kPa 的软组织时，何时从可逆变形进入裂纹、刺入或疲劳损伤？ | 盐调控 PVA 的自由能模型，可设计模量与韧性可调的组织仿体（贺组前期工作中，盐的种类使同一 PVA 凝胶韧性差约 9000 倍、模量差约 100 倍）；眼外肌模型里的失效瓶颈分析 | 用断裂力学做量纲分析，预期损伤方式由尖端半径与断裂能/模量之比 Γ/(μR) 控制；在仿体上用压头实验检验这条临界线 |
| B. 溶胀写入的曲率（Suo × Bertoldi） | 递送后能否用溶胀在体内补回或改写探针曲率？可达曲率和时间尺度的上限是什么？ | 你的筛选负结果：溶胀要直接选支需 R ≤ 0.29 mm，参数扫描最好只到 0.476 mm；但补偿导管内 7–19% 的黏弹曲率损失可能可行（计划中标为粗估） | 把黏弹损失模型和凝胶扩散–大变形耦合理论联立，画出“凝胶厚度–模量–恢复时间”的可行区；自由溶胀应变用你的盐致模型给出 |
| C. 接触与受限决定的模式选择（Bertoldi 主） | 一个输入下，接触和受限怎样决定步态与选支？能否用几何和多稳态把选择做成有裕度的离散开关？ | 三步态纤维；受限输运模拟（全间隙 1.75–1.90 mm 内贴壁状态变一次、输运方向变两次）；选支闭式 D\* 与出口姿态容差；两级变号规则；十倍台架的事先写定判据 | 画模式相图（场强 × 频率 × 通道宽度；曲率 × 后退距离 × 分叉几何），把最坏情况裕度写成优化问题；在探针上加一段双稳态，用缩比桌面模型检验选择是否变得离散、对出口误差不敏感 |
| D. 知道自己压多重的毫米级软探针（Wood 主，Bertoldi 格栅） | 能否在毫米级探针里集成柔性格栅，从形变反推接触应力，并在课题 A 的仿体里检验安全包络？ | 蜂窝网络力反演（非线性适用范围、可观测性、贝叶斯重建）；你在同一笔记里提出的磁贴片标定 | 先在桌面尺度做带格栅的软探针，用已知力和磁贴片标定，再用 Wood 组的层压工艺缩到毫米级 |
| E. 细丝缠绕锚定（Wood × Bertoldi，理论切入口） | 充液细丝阵列的缠绕成功率如何由丝长、自然曲率和驱动决定？能否在软管腔里不刺穿组织地临时锚定？ | 离散弹性杆加接触求解器，已在纤维和选支问题上验证 | 复现 Becker 等的缠绕统计，再把目标换成软管腔，与钩爪刺入式锚定对照 |

课题 A 的 Γ/(μR) 现在有文献支撑：刺入力学模型里的穿刺力由这个无量纲数决定，见下文“截止前的小研究”。分区边界和系数还需要你自己推一遍，再写进 SOP。

## 怎么用

这条线最直接的用处是 Harvard SEAS 的 MSME 博士申请：[GSAS 页面](https://gsas.harvard.edu/program/materials-science-and-mechanical-engineering)写的截止时间是 Dec 15, 2026 下午 5:00（美东时间，SEAS 申请页注明），距今 4 天。三位的主要教学领域都是 MSME，一份申请可以同时写到三位。

**Harvard 的 AI 规定**（12-10 查到）：GSAS 要求 SOP 和 CV 由申请人本人撰写，生成式 AI 只能提小修改、查语法。本文里 AI 写的英文段落，即英文版主线、Why Harvard 草稿和穿刺研究的 SOP 示例，只说明内容能讲到哪一步，Harvard SOP 不能照用，句子要你自己写。规定原文和哪些事可以请 AI 做，见 [Harvard SOP 资料](https://claude.ai/artifact/6GPdu4XC9C271s6nh2g2Mb)。

**建议的主次：Bertoldi 主位，Suo 第二，Wood 第三。**

- Bertoldi：你的证据（杆模型、逆设计、接触决定行为）和她的方向重合最多，她的组理论与桌面实验并重，你能立刻贡献，同时补实验。
- Suo：你唯一的第一作者理论稿在他的领域，他 2026 年的报告主题正好接上组织安全问题。
- Wood：承担“做出来、测得准”，写成你想学的东西，而不是你已经会的。
- 如果你更想以水凝胶与组织界面为博士主线，就把 Suo 放主位，课题 A 升为主线、C 作支撑。

**SOP 结构**：第一段用一个问题开头（脑组织的安全接触，或“一个输入如何决定行为”）；中间按材料、几何、机器三层各写一段证据，每段只用一个可核实的数字；然后是 Why Harvard；最后一句长期目标。

**Why Harvard 英文草稿**（约 170 词，AI 写于查到 Harvard 规定之前；Harvard SOP 不能照用）：

> In the body, a soft device receives very few inputs: one magnetic field, or one push from a catheter. What it does, and how hard it presses on tissue, must therefore be written in advance into its material, its geometry, and its construction. Harvard is where these three layers meet. Professor Bertoldi's work on physically intelligent underactuated robots shows how a single input can be sequenced into many behaviors by design. I would extend this logic to slender devices, whose branch selection I have captured in a closed-form rule and whose gait switching I have simulated and seen in vitro. Professor Suo's theory of gels rests on the same Flory–Rehner free energy that my salt-swelling model recovers when salt vanishes, and his recent work on adhesion between soft materials and tissues would help me define what tissue can safely bear. Professor Wood's millimeter-scale fabrication would let me test whether a fabricated device keeps its designed geometry and can report the force it applies. I would bring models checked against independent numerics and judged by criteria fixed before each experiment.

**套磁**：你 10 月的套磁记录把 Wood、Bertoldi 列在 Harvard 的 9 位老师里，Suo 不在其中。只剩 4 天，SOP 比新邮件更重要；如果要给 Suo 发，写一段就够：盐致溶胀模型加一个具体问题（例如课题 A）。

**面试**：准备三件可以当场推的东西：D\* 的矢高推导、出口多倾 √(1.5g/R) 的四点接触推导、盐致模型里推翻原结论的那个反例。

**措辞红线**（沿用你在套磁和计划里定的口径）：

- 写“同一根固定磁化的纤维靠场输入切换三种步态，仿真与体外实验吻合”；不写一条磁化同时最优，不写已在活体脑脊液中导航。
- 人工眼外肌是硅橡胶体系，活体测量由团队完成；水凝胶写 helped fabricate。不用 7.7 倍；NSFC 写 150 项之一。
- 盐致理论写清分工：框架由刘子潇建立，你做独立重实现、纠错、反例、标定和第一作者修订。
- 神经接口部分写成对已发表器件的力学分析，不写“论文有误”；蜂窝笔记注明全是合成数据，原文是未经同行评审的预印本。
- 受限输运写成“预注册模拟”，附上罚刚度和摩擦系数是暂定值；不写实验观测，摩擦只写到“去掉后负向输运至少减半”，不写成摩擦必需；1.75 mm 按续篇的登记结论写，1.85 mm 只当观察写。不写成“收窄就会反向输运”，因为 1.75 mm 时方向相反；写之前先亲手复算一个算例。

## 截止前的小研究：组织安全的标度分析

**为什么选这一项**：两天内能出结论，直接回答你 SOP 开头的问题（软器件压在剪切模量约 1 kPa 的脑组织上，多大的力才不造成伤害），也把课题 A 里的 Γ/(μR) 落到文献和数据上。它同时连着 Suo 的软材料断裂和 Wood 的毫米级轻柔器件。

**结果（12-09）**：预注册主检验判为无法判断，因为正式版缺 7.5 和 35 μm 两组活体数据。五组描述性拟合里，100 μm 处二次项占比的 95% 区间是 −0.43 到 1.58。功效模拟显示，即使真规律严格线性，按图中各组的 SD 和样本数，这套判据在七组齐全时也只有约 10% 的机会判为支持（12-11 用仓库里的 power.py 复算后更正，原写约 20%）。所以这组公开数据检验不了这条标度，下一步要靠能自己设计直径范围的实验。

**已经查到的支撑**（来源在本节末尾）：

- 刺入力学模型都把穿刺力写成两项：撑开裂纹的弹性功，加上造新裂纹的断裂功。Montanari 等（Soft Matter 2023）写成 F\_p = πμa₁² + 2aG\_c；Fregonese 等（arXiv 2023）写成 F\_p/(μR²) = 2(G\_c/μR)(a/R) + S\_p/(μR²)，并指出 G\_c/(μR) 大时，F\_p/(μR²) 与 G\_c/(μR) 成正比，即 F\_p ∝ G\_c·R。文中的 G\_c 就是这里的 Γ。
- 脑组织的参数：断裂能 Γ ≈ 1.5–8.9 J/m²（Dougan 等，Biophysical Journal 2022，针致空化测量）；剪切模量 μ ≈ 0.4–1.4 kPa（Budday 等，Acta Biomaterialia 2017）。两者之比 Γ/μ 约 1–22 mm。
- 活体数据：Obaid 等（PNAS 2026）的正文说穿刺力随直径线性增长。但正式版图 2E 只有 15、25、50、80、100 μm 五组活体均值，12-09 的复核拟合区分不了线性和二次（[results.md](https://github.com/yanis-ye/Soft-Robotics/blob/main/analysis/tissue-puncture-scaling/results.md)），所以这组数据不能算作支持。

**你要自己做的三步**：

1. **推导**：从两项能量平衡推出两个极限：Γ/(μR) ≫ 1 时 F ∝ ΓR，Γ/(μR) ≪ 1 时 F ∝ μR²，交界半径约为 Γ/μ。Montanari 等另给了 I 型裂纹的条件 G\_c/(μR) ≤ π，要和 Fregonese 等的分区对照着读，弄清脑组织落在哪种机制里。这里的 R 是尖端半径，不是 D\* 里的曲率半径。
2. **检验**：先写判据，再拟合。把 Obaid 等七个直径的穿刺力数字化，拟合 F = αD + βD²。阈值由你定，但要在拟合前写下，例如：100 μm 处 βD² 不到总力的 20%，且 α 落在 Γ 到 10Γ 之间，就支持断裂主导；若力主要随 D² 增长，就否定。微丝半径 3.75–50 μm 对应 Γ/(μR) 约 20 到 6000，理论预期是线性。
3. **推论**：在 Γ/(μR) 轴上画出交界。微米级探针远在断裂主导区，预期安全力由韧性和直径决定；毫米级软机器人和导管落在交界附近，模量和韧性都得算，单一的“安全压强”不够用。可以在同一张图上标出 Wood 组水下夹爪每指约 0.0455 kPa 的压强和你的探针尺寸。

**注意**：Obaid 等的活体力包含穿透软脑膜（pia），Dougan 等的 Γ 测的是脑实质，所以两者只能比量级。上面的力值取自预印本，引用前对一遍 PNAS 正式版。

**和 Suo 的另一个接口**：Chen、Wang、Suo（Extreme Mechanics Letters 2017）用断裂能与断裂功之比 Γ/W\* 定义了一个材料长度，裂口比它短时，材料的可拉伸性几乎不受影响。Γ/μ 也是断裂能除以单位体积的能量，属于同一类长度，面试时可以顺着这条线谈。

**SOP 里怎么写**（AI 写的示例，只说明这项结果能讲到哪一步；Harvard SOP 不能照用，要你自己写）：

> This winter I set up a preregistered test of how the force needed to break through brain tissue should scale with probe size, using published in vivo measurements. The five available diameters could not separate a fracture-controlled law from a stiffness-controlled one, and a power check showed that a dataset of that size rarely could. That is the experiment I want to design at Harvard: probes spanning the millimeter-scale crossover set by tissue toughness over modulus, tested in gels of known toughness, joining Professor Suo's work on soft fracture with Professor Wood's on gentle millimeter-scale devices.

**排期**：12-09 的复核判为无法判断（缺 7.5、35 μm 两组活体数据），12-10 起改做下一节的纤维受限模拟。

**本节来源**

- Dougan、Song、Fu、Crosby、Cai、Peyton，Cavitation induced fracture of intact brain tissue，Biophysical Journal 2022（[PubMed](https://pubmed.ncbi.nlm.nih.gov/35711142/)）
- Budday 等，Mechanical characterization of human brain tissue，Acta Biomaterialia 2017（[摘要页](https://cris.fau.de/publications/121788744/)）
- Obaid 等，Ultrasensitive measurement of brain penetration mechanics and blood vessel rupture with microscale probes，PNAS 2026（[Stanford 页面](https://neuroscience.stanford.edu/node/5325)；[预印本](https://www.biorxiv.org/content/10.1101/2020.09.21.306498.full.pdf)）
- Fregonese、Tong、Wang、Bacca，Theoretical puncture mechanics of soft compressible solids，arXiv 2023（[预印本](https://arxiv.org/pdf/2304.13838)）
- Montanari、Brighenti、Terzano、Spagnoli，Puncturing of soft tissues: experimental and fracture mechanics-based study，Soft Matter 2023（[原文](https://doi.org/10.1039/d3sm00011g)）
- Fakhouri、Hutchens、Crosby，Puncture mechanics of soft solids，Soft Matter 2015（[原文](https://pubs.rsc.org/en/content/articlelanding/2015/sm/c5sm00230c)）：区分应力控制和能量控制两种破坏
- Chen、Wang、Suo，Flaw sensitivity of highly stretchable materials，Extreme Mechanics Letters 2017（[作者稿](https://dash.harvard.edu/bitstream/1/33373175/1/flaw_sensitivity_of_highly_stretchable_materials_-_author_final.pdf)）

## 12 月新分析：通道收窄改写磁纤维的输运

同一根两段磁化纤维（基端到尖端 0.55、0.95）、同一 18 mT、3.5 Hz 往复场，只把环形通道全间隙从 1.90 mm 收窄到 1.80 mm，纤维就从离壁慢漂移（+1.29 μm/周期）变成持续贴壁的负向输运（−124.2 至 −152.5 μm/周期）。这个方向和量级在三档时间步、两档罚刚度下一致。六个算例的判据在运行前登记，12-10 全部跑完；12-11 又按新的登记跑完四个续篇算例，见下。

这是桥一问题的一个定量实例：输入不变，受限几何本身决定纤维走哪种模式、往哪个方向走。它也是课题 C 模式相图里“通道宽度”这一轴的第一组数据。

| 全间隙 | 算例与数值设置 | 贴壁情况 | 平均位移（μm/周期，95% 区间） | 最大重叠（μm） |
| --- | --- | --- | --- | --- |
| 1.90 mm | R1，2.18 μs，2 倍罚刚度 | 第 5 周期起加载占比为 0 | +0.4 ± 1.9 | 2.79 |
| 1.85 mm | R5，同上 | 第 1–2 周期贴壁，第 3 周期起离壁 | +6.9 ± 17.5（离壁后 +1.29） | 3.16 |
| 1.80 mm | 已有算例，2.18 μs | 每周期加载约 12.7% | −124.2 ± 41.0 | 4.67 |
| 1.80 mm | 已有算例，1.09 μs | 每周期加载约 12.5% | −152.5 ± 35.5 | 4.49 |
| 1.80 mm | R3，0.545 μs | 每周期加载 11.1–14.1% | −128.6 ± 38.5 | 4.91 |
| 1.80 mm | R2，4 倍罚刚度 | 每周期加载约 12.1% | −146.0 ± 25.5 | 3.21 |
| 1.80 mm | R4，壁面无摩擦 | 第 10 周期重叠超过 5 μm，求解器硬停止，未通过验收 | 不足 10 周期 | 4.96（前 9 周期） |
| 1.75 mm | R6，2.18 μs，2 倍罚刚度 | 全程贴壁，加载约 21.9% | +174.4 ± 8.5 | 4.32 |

**判据**：方向判据 C1 成立（1.80 mm 四个算例的 95% 区间都在零以下）；量级判据 C2 成立（最大与最小幅值之比 1.23，上限 2）；宽间隙对照 C3 成立。按登记规则，结论等级为“方向、量级和对照都成立”。

**按登记措辞的结论**：同一离散下，全间隙从 1.90 mm 收窄到 1.80 mm，纤维由第 5 周期起不贴壁的慢漂移（+1.29 μm/周期），变为持续贴壁的负向输运（−124.2 至 −152.5 μm/周期）；方向和量级在 3 档时间步、两档罚刚度下一致。接触罚刚度和摩擦系数为暂定值，未经实验标定，也没有台架实验。

**描述性观察**（登记时定为只报告、不下结论）：1.75 mm 时纤维仍全程贴壁，但输运转为正向，约 +174 μm/周期；1.85 mm 时纤维两周期后离壁，回到与 1.90 mm 相同的慢漂移。也就是说，在 0.15 mm 的间隙范围内，贴壁状态变了一次（1.85 到 1.80 mm），输运方向变了两次（慢的正向漂移、负向、正向）。

**续篇（12-11 跑完）**：为回答壁面摩擦的作用、检验 1.75 mm 的正向输运是否稳健，又在运行前登记了四个算例。

| 全间隙 | 算例与数值设置 | 贴壁情况 | 平均位移（μm/周期，95% 区间） | 最大重叠（μm） |
| --- | --- | --- | --- | --- |
| 1.80 mm | R7，壁面无摩擦，4 倍罚刚度 | 每周期都贴壁，加载 11.8–29.7% | +5.0 ± 50.2 | 3.86 |
| 1.80 mm | R8，壁面无摩擦，8 倍罚刚度 | 每周期都贴壁，加载 10.3–19.1% | +3.3 ± 5.6 | 2.27 |
| 1.75 mm | R9，1.09 μs，2 倍罚刚度 | 全程贴壁，加载 21.7–22.4% | +172.8 ± 7.5 | 4.67 |
| 1.75 mm | R10，2.18 μs，4 倍罚刚度 | 全程贴壁，加载 22.0–22.4% | +152.5 ± 4.7 | 3.11 |

**续篇按登记措辞的结论**：

- 全间隙 1.80 mm 时，去掉壁面摩擦后，纤维仍持续贴壁，负向输运至少减弱一半（无摩擦时 4 倍罚刚度 +5.0 ± 50.2 μm/周期、8 倍罚刚度 +3.3 ± 5.6 μm/周期，有摩擦 −124.2 至 −152.5 μm/周期）。
- 全间隙 1.75 mm 时，纤维持续贴壁并正向输运（+152.5 至 +174.4 μm/周期），方向和量级在 2 档时间步、2 档罚刚度下一致。结合第一轮，从 1.80 mm 再收窄 0.05 mm，输运方向反转。

两条都附同一句说明：接触罚刚度和摩擦系数为暂定值，未经实验标定，也没有台架实验。摩擦一项没有判为“摩擦必需”：R8 的区间在 ±31.1 μm/周期以内，但 R7 最后五个周期大幅来回跳动，区间下界到了 −45.2。

**能说和不能说的**

- 只是模拟：刚性、光滑的直环形通道，零背景流，一种剩磁分布、一种驱动频率和幅值。
- 罚刚度和摩擦系数是暂定值，没有台架实验。
- 摩擦只能说到“去掉后负向输运至少减半”：第一轮的无摩擦对照 R4 超过重叠上限，续篇改用 4 倍和 8 倍罚刚度另行登记，结果没有达到“摩擦必需”的判据。
- 量级判据检验的是“量级一致”，不是时间步收敛，识别不出 1.5 倍以内的差别。
- 1.85 mm 的结果只能当观察写。1.75 mm 的正向输运可以按续篇的登记结论写，但没有定位反转点，也没有解释原因。

**下一步**：在 1.75 和 1.85 mm 之间加密间隙，找出输运方向翻转的位置（桥一：同一输入，几何选择行为）。罚刚度和摩擦系数要靠台架标定，正是 Wood 组的制备与测试能补的缺口（桥三）。本轮壁面是刚性的，换成水凝胶或接近组织模量的软壁，就接到 Suo 的软材料与组织接触（桥二）。

**写进 SOP 时**：句子要你自己写（Harvard 规定 SOP 须本人撰写，AI 只能提小修改、查语法）。能写到的范围：预注册模拟中全间隙 1.90 对 1.80 mm 的比较，方向和量级在三档时间步、两档罚刚度下一致；同时写明罚刚度和摩擦系数是暂定值、没有台架实验，不写机理。续篇能写的两条：去掉壁面摩擦后负向输运至少减半，不能写成摩擦必需；1.75 mm 时转为正向，方向和量级在两档时间步、两档罚刚度下一致。写之前按复算指南亲手复算。

**数据与复算**：结果页、判据、输入和逐周期数据都在 [PR 1](https://github.com/yanis-ye/Soft-Robotics/pull/1) 的分支上，见[结果页](https://github.com/yanis-ye/Soft-Robotics/blob/claude/project-thread-m53hfm/analysis/fiber-confinement-transport/README.md)、[PREREGISTRATION.md](https://github.com/yanis-ye/Soft-Robotics/blob/claude/project-thread-m53hfm/analysis/fiber-confinement-transport/PREREGISTRATION.md)和[数据目录](https://github.com/yanis-ye/Soft-Robotics/tree/claude/project-thread-m53hfm/analysis/fiber-confinement-transport)。逐步诊断和求解器日志留在本机，只公开哈希。复现检查中，新跑的第 1 周期与归档结果逐字节一致。

## 参考文献

链接都已打开核对；括号里注明是原文、预印本、组内 PDF 还是新闻稿。你自己的数字取自你此前的 SOP、个人陈述和研究笔记。

**Zhigang Suo**

- [Harvard SEAS 主页](https://www.seas.harvard.edu/person/zhigang-suo)；[组员页](https://suo.seas.harvard.edu/people.md)
- Hong、Zhao、Zhou、Suo，A theory of coupled diffusion and large deformation in polymeric gels，JMPS 2008（[论文页](https://suo.seas.harvard.edu/publications/theory-coupled-diffusion-and-large-deformation-polymeric-gels)）
- Bai 等，强水合盐对聚丙烯酰胺凝胶保水、刚度与导电性的影响，Applied Physics Letters 2014（[组内 PDF](https://suo.seas.harvard.edu/resource/334pdf)）
- Yang、Suo，Hydrogel ionotronics，Nature Reviews Materials 2018（[原文](https://www.nature.com/articles/s41578-018-0018-7)）
- Liu 等，韧性可吸收水凝胶粘合剂配合磁环的血管吻合，Bioactive Materials，2021 年上线（[组内 PDF](https://suo.seas.harvard.edu/resource/463pdf)）
- Zhang 等，相分离冻结得到的高强度、低滞后水凝胶，Science Advances 2023（[组内 PDF](https://suo.seas.harvard.edu/resource/487pdf)）
- Zhou、Li、Chen、Bao、Suo，Elastic polymer networks of exceptional strength by deconcentrating tension，arXiv 2610.11837，2026（[预印本](https://arxiv.org/abs/2610.11837)）
- Suo，Adhesion between Soft Materials and Tissues，香港理工大学报告，2026 年 6 月 2 日（[活动页](https://www.polyu.edu.hk/pair/news-and-events/upcoming-events/2026/06/20260602-dl-by-prof-suo-zhigang/)）

**Katia Bertoldi**

- [Harvard SEAS 主页](https://www.seas.harvard.edu/person/katia-bertoldi)；[论文页](https://bertoldi.seas.harvard.edu/publications)
- Kamp 等，Reprogrammable sequencing for physically intelligent underactuated robots，PNAS 2025（[新闻稿](https://www.nanowerk.com/news2/robotics/newsid=67890.php)）
- Djellouli 等，软–硬摩擦界面的开口滑移脉冲，Nature 2026（[SEAS 新闻稿](https://seas.harvard.edu/news/physics-squeak)）
- Dalklint、Dahlberg、Bertoldi，三维气动软执行器的伴随法形状优化，arXiv 2606.30800，2026（[预印本](https://arxiv.org/pdf/2606.30800)）
- Farhadi、Pernigoni、Melancon、Bertoldi，单个四度折纸顶点在单一输入下直行或转弯，arXiv 2410.20818（[预印本](https://arxiv.org/abs/2410.20818)）
- Risso、Isbled、Bertoldi，双螺旋手性杆在拉扭下的屈曲，APS March Meeting 2025（[摘要](https://archive.aps.org/smt/2025/mar-a63/3)）

**Robert Wood**

- [Harvard SEAS 主页](https://seas.harvard.edu/person/robert-wood)；[论文页](https://micro.seas.harvard.edu/publications.html)
- Ramirez Serrano 等，弹尾虫启发的行走–跳跃微机器人，Science Robotics 2025；Hyun 等，扑翼微机器人的安全着陆，Science Robotics 2025（均见论文页）
- Ramirez Serrano 等，pop-up MEMS 的设计与快速制造，Advanced Materials Technologies 2024（见论文页）
- Maquignaz 等，绦虫启发的毫米级组织锚定机构，PNAS Nexus 2024（[SEAS 新闻稿](https://seas.harvard.edu/news/2024/12/tapeworm-inspired-tissue-anchoring-mechanism-medical-devices)）
- Becker 等（含 Mahadevan、Wood），充液弹性细丝靠随机缠绕抓取，PNAS 2022（[预印本](https://www.arxiv.org/abs/2202.00761)）
- Sinatra 等（含 Wood），超轻柔水下夹爪，Science Robotics 2019（[Harvard Gazette 报道](https://news.harvard.edu/gazette/story/2019/08/ultra-soft-underwater-grippers-reach-next-level-of-perfection)）

**申请**

- [Harvard GSAS：Materials Science and Mechanical Engineering](https://gsas.harvard.edu/program/materials-science-and-mechanical-engineering)
