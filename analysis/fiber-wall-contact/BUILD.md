# 摆动求解器的构建

使用本次已核对的 MSF 源码快照 `3a5d646440f2fe62e1f5c88a45ffd178571476a3`（分支 `agent/p0-aligned-three-mode-protocol`）。构建需要能读取这份源码。数值对照复用其中的 P0 运行器、场律、接触和时间积分。

**Linux**　在该快照的临时副本中应用本目录的 `swing-wall-diagnostics.patch`，使用项目自带构建器执行 `bash sim/build.sh --out /absolute/path/to/bin Swing`。依赖见 `sim/build.sh`，包括 Eigen、LAPACK、BLAS、GLUT、GL 和 GLU。此次实跑采用下述 Windows 构建。

**Windows**　已使用 32 位 MinGW-w64 GCC/GFortran 8.1.0（i686-posix-dwarf-rev0）、Eigen 3.3.4、Netlib Reference LAPACK v3.9.1 和 Python 3.13。下载 LAPACK 后解压。本次使用的 v3.9.1 源代码 tar.gz 的 SHA-256 为 `d0085d2caf997ff39299c05d4bacb6f3d27001d25a4cc613d48c1f352b73e7e0`。[LAPACK v3.9.1](https://github.com/Reference-LAPACK/lapack/releases/tag/v3.9.1)

在本目录执行以下命令，将参数替换为实际路径。`--eigen` 指向包含 `Eigen/Dense` 的目录，`--work` 为一个新目录。为兼容旧 MinGW，建议工作目录与 Eigen、LAPACK 的路径使用 ASCII 字符。源码副本会应用同一诊断补丁。启用渲染时 Windows 程序直接退出，非渲染路径沿用原时间步循环。Windows 平台另外使用幂等的目录创建命令，关闭 Eigen 对齐和矢量化。保留二进制浮点的 SSE2 运算并关闭 FMA 收缩、fast-math。线性方程由 LAPACK 的带状矩阵求解例程 DGBSV 处理。

```powershell
python build_windows.py --source D:/src/MSF --work D:/tmp/msf-build --mingw D:/mingw/bin --eigen D:/deps/eigen3 --lapack D:/deps/lapack-3.9.1
```

脚本输出二进制绝对路径及 SHA-256。2026-12-08 正式运行的 Windows 二进制 SHA-256 为 `c1de7669de8516e83034420564d0b46f5f17fd6c36460ecec728967434e9ad0b`。PE 链接时间及链接顺序等因素可使重新构建得到不同的二进制哈希；应比较相同配置下的数值输出及运行器检查。

原始 P0 基线使用随快照附带的公共配置，外加 `--mode swing --gap-m 0.005 --flow-peak-m-s 0`。100 个节点、0.0001 s 时间步运行到 5 s，运行器报告 `complete`，17 个完整周期的最大绝对轴向位移为 1.12 × 10⁻¹⁵ m。此项是原始配置的复现检查。独立重建验证使用此脚本从干净的源码快照生成了第二个二进制。将同一宽间隙配置截取到 0.286 s 后，其首个完整周期和 2861 行逐步诊断（含表头及初态）与正式构建的对应文件前缀逐行相同。

**磁化极性对照**　增加 `--reverse-polarity` 并选用另一个新的 `--work` 目录可单独构建反向切向剩磁的求解器。Linux 临时源码另应用 `reverse-tangential-polarity.patch` 再编译。该补丁只改变切向磁化分支的有向幅值，输入磁场、杆、接触律和积分过程均沿用原设置。对照二进制的 SHA-256 为 `930d11600d5920ed6311fdd47d4bba2a6450898ee9a842be27a149095e21469b`。
