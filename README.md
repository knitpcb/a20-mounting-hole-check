# A20  ·  人工布局与 Knit 辅助布局对比
## One schematic, two PCB layouts

[下载布局对比工程 / Download both layouts](https://github.com/knitpcb/a20-mounting-hole-check/raw/refs/heads/main/A20-layout-comparison.zip)　·　[Knit](https://knitpcb.com)

同一套原理图，人工和 Knit 辅助布局差多少？下载并解压 **A20-layout-comparison.zip**。打开 **compare.html**，先点底排第 6 路，再点上排第 16 路。看继电器 1 脚和电阻的相对位置。正面朝上，左为人工，右为协作。两板对齐板框左下角，隐藏走线，按原尺寸等比例比较。距离指焊盘中心的平面直线间距。

Extract **A20-layout-comparison.zip**. Open **compare.html** offline. Compare channels 6 and 16. Which way does pin 1 face? Manual placement stays on the left. The layout made with Knit stays on the right. Both share the same scale and board datum. Traces are hidden. Distances are straight-line pad spans in the board plane.

| 工程 · Project | 内容 · What’s inside |
|---|---|
| manual/A20-Manual.PrjPcb | 原人工板，已布线，4 个器件在底面 · Routed manual board, four parts on the bottom |
| replay/A20-Replay.PrjPcb | 由原理图导入，工程师给出板框、位置参考图和多轮调整，未布线 · Schematic import with dimensions, placement images and multiple requests from an engineer. All parts on top, unrouted. |

练习副本 trial/A20-Trial.PrjPcb 来自 replay。两份 PCB 在试验前相同。仅在 trial 里试改。要重做，解压到另一个新目录。

The practice project trial/A20-Trial.PrjPcb starts with a copy of replay. Work only in trial. Extract the archive into another folder to repeat the test.

### 比较结果 · Results

两版从相同六张原理图核到 205 个器件、161 个网络。名义板框 197 × 100 mm，圆角细节、局部约束、布线与用面不同。协作版两排继电器的旋转经过工程师明确指示。结果仅限两份保存的布局。原理图给出器件与连接。图像辅助估计位置。没有自动一次完成或节省工时的结论。

Both boards match the same six sheets, 205 parts and 161 nets. The nominal outline is 197 × 100 mm. Corner shapes, local constraints, routing and use of the back differ. The engineer explicitly requested both relay rotations. No independent speed test or unattended comparison was made.

| 范围 · Scope | 人工 · Manual (mm) | Knit 辅助 · With Knit (mm) |
|---|---:|---:|
| 全部 115 个双焊盘网 · All 115 two-pad nets | 3067.38 | 3293.32 |
| 主控到缓冲器 20 对 · Controller to buffers | 2374.07 | 2352.98 |
| 上排电阻到继电器 10 对 · Top-row resistors to relays | 41.90 | 120.54 |
| 涉及以太网页的 27 对 · Any endpoint on sheet 3 | 195.90 | 306.87 |
| 另查，未计入 115 对 · Separate +24V check, U102.3 to C107.2 | 2.05 | 20.19 |

这批 115 对的两端都在两个不同的顶面器件上。协作版 28 对近、87 对远。合计多 225.93 mm，约 7.4%。按未取整距离计算。另有 46 个多焊盘网未纳入总和，单查电源输入端见 [TI LMR51430 9.4.1](https://www.ti.com/lit/ds/symlink/lmr51430.pdf#page=21)。这是位置复查建议，不代表布线、DRC、信号、工时或量产结论。

All 115 measured pairs connect distinct top-side parts. With Knit, 28 were closer and 87 farther apart. The sum rose 225.93 mm or about 7.4%, calculated before rounding. We excluded 46 multi-pad nets. See [TI’s layout guidelines, section 9.4.1](https://www.ti.com/lit/ds/symlink/lmr51430.pdf#page=21) for the separate input bypass check. No routing, DRC, electrical or manufacturing claim follows.

### 用 Knit 复做 · Try the change

1. 在安装了适配插件的 Altium Designer 中打开 trial/A20-Trial.PrjPcb 和 Trial.PcbDoc。Knit 选择同一个 A20-Trial 项目，确认无误再发 prompt-zh.txt。只让它转上排 K511–K520。  
   Open trial/A20-Trial.PrjPcb and Trial.PcbDoc in Altium Designer with a compatible plugin. Select A20-Trial in Knit before sending prompt-en.txt. The recording uses the Chinese request.
2. 核实 K516 的 1 脚是否转向 R516。量 R516.2 到 K516.1。原协作版约 12.05 mm，人工约 4.19 mm。只转继电器并保持六焊盘中心不动时，几何预期约 4.73 mm。核对实际保存结果。  
   Check whether K516 pin 1 now faces R516. Measure R516 pad 2 to K516 pin 1. Expect 12.05 mm on the original replay and 4.19 mm on manual. A centered half-turn alone predicts about 4.73 mm. Verify what was actually saved.
3. 在解压目录用 Python 3.9 或更新版本运行 `python verify.py`。另用 `python verify.py "trial/Trial.PcbDoc"` 复查副本，核对十颗方向和中心、其他器件、引脚接网以及 115 对合计。仅支持本包的 AD 文件格式。  
   Run the first command to check the reference. Pass your saved PCB copy as the second command shows to compare changed parts, pad assignments, relay centers and the total. The included reader is specific to this Altium format.

data 文件夹内的 pairs.csv 提供逐对坐标和距离，totals.csv 内有完整分组、例外和剔除分析。origins.csv 是按位号比较的封装原点，不能用于识别同规格孔之间交换编号后的实际机械偏移。separate.csv 为多焊盘网取点，未计入总数。板框左下角为参考，单位毫米，X 向右、Y 向上。检查换面时按原坐标显示。  

See data/pairs.csv for endpoints and totals.csv for groups and sensitivity checks. origins.csv compares designators, so swapped labels on equivalent holes do not establish physical hole errors. separate.csv is outside the aggregate. Coordinates in mm from lower left, X right, Y up.

本包为教学用工程副本。工程引用和本地路径按公开副本整理，含六张原理图及符号、封装库。保留原有署名和权利。未随附软件、账号、回放文件、生产输出和外部环境，个别库、字体或模板可能需要本地配置。请勿未经工程复核直接投产。

Teaching copies with project references adjusted for local use. Both include six schematic sheets and the symbol and footprint libraries. Original rights and credits remain. No software, accounts, session recordings or fabrication outputs included. External templates, fonts or library setup may vary. Review before manufacture.

### 文件校验与历史资料 · Verification and previous material

下载主工程包和同目录的 [SHA256SUMS.txt](SHA256SUMS.txt) 与 [verify-layout.py](verify-layout.py)。在下载目录运行 `python verify-layout.py`，也可直接用解压包内的 `verify.py`。建议在核对原始文件后再用练习副本。

Place [verify-layout.py](verify-layout.py) and [SHA256SUMS.txt](SHA256SUMS.txt) next to the new ZIP and run `python verify-layout.py`. The extracted folder also has its own `verify.py`.

[历史安装孔检查包](a20-mounting-hole-check.zip)与[对应脚本](verify.py)仅供查阅旧版。For the current comparison use **A20-layout-comparison.zip** above.
