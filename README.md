# Knit A20 · 安装孔对位复核 / Check four PCB mounting holes

[下载完整工程 / Download ZIP](https://github.com/knitpcb/a20-mounting-hole-check/blob/main/a20-mounting-hole-check.zip?raw=true)　·　[Knit](https://knitpcb.com)

同一套原理图，工程师用 Knit 做的布局，四个安装孔能和人工板对齐吗？

Can a PCB laid out with Knit match the four mounting holes on a manual layout made from the same schematic?

主对照是同一个 A20 工程包中的 manual 与 replay。两块板的 205 个器件都能逐一对应到六页原理图。Knit 从原理图导入网表与封装，工程师给出板框尺寸，并在布局过程中提供位置参考图，先用于端子等器件，再用于整板重排。软件报告按图估位，接口朝向有待核验。四个孔在电源页接地。孔心要落在机壳的哪个位置，还需结构尺寸。以 J105 为例，工程变更记录添加了 MH D6mm H3mm 封装，并把 1 脚接入 GND。板上的孔心坐标请查 PCB 文件。

The manual and replay boards come from one A20 project. All 205 components on each board match the six schematic sheets. Knit imported the netlist and footprints from the schematic. The engineer gave the board dimensions and added an image for placement, first for terminals and other parts, then for a full-board pass. Knit reported estimates and flagged connector orientation for review. The power sheet shows four grounded holes. The enclosure determines where their centers need to be. For J105, the change log adds the MH D6mm H3mm footprint and connects pin 1 to ground. Check the PCB files for the actual coordinates.

在本地解压仓库中的 ZIP。打开 **compare.html**，不需要联网。默认看右上角的 J105。左侧是参考，右侧是待检查的板。先选 J102，再点“切到按位号”，观察左下对应点为何跑到上排。切回“按位置”后看右上。手边有 Knit 和支持的 AD 时，复制 replay 目录，用 **prompt-zh.txt** 做一次只读核查。问题和答案分开，勿把下面的答案发给工具。

Extract the project ZIP and open **compare.html** offline. Pick J102 and switch to “Match by name” to see the label swap. Switch back to location matching for J105. To repeat the check in Knit, work on a copy of replay. Send only **prompt-en.txt**. The recorded check uses Chinese. The English prompt is provided for your own trial.

| 目录 Folder | 内容 Board | 用途 What to check |
|---|---|---|
| manual | 已有走线的手工布局 / Routed manual layout | 孔位对照 / Reference coordinates |
| replay | 基于原理图的 Knit 辅助布局 / Schematic-based layout with Knit | 与参考孔心的偏移 / Hole offsets |
| fixed | 同款板另一次布局 / Separate session | 开始时已定位 4 孔和 7 个连接器 / Four holes and seven connectors placed at the start |

三份保存板各有 205 个器件、772 个焊盘，161 个网络的引脚归属相同。板框名义尺寸为 197 × 100 mm，圆角细节不同。人工板有 4 个底层器件，另两板器件在顶层。fixed 来自另一次操作，电源及主控页文件与主对照有别。布线和约束有别，不作同条件优劣判断。

Each file has 205 components, 772 pads and matching pin assignments across 161 nets. The boards are nominally 197 × 100 mm with different corner details. The manual board has four parts on the bottom. The other boards have all parts on top. The power and controller sheet files in fixed differ from the primary pair. The sessions used different instructions.

**对位 / Hole matching**

四个接地孔都用 3 mm 钻孔与 6 mm 焊盘。用左下板框基准，不拉伸、不翻面。按几何位置配对，枚举 24 种一一配对并取孔心直线距离总和最小的方案。J102 和 J103 在 replay 上下互换。相同 J102 位号相差约 88.98 mm，按位置比较左下实际差约 0.336 mm。孔位只说明孔心坐标差。是否能安装还需要机壳柱位、螺钉规格和装配公差。

The four grounded holes have 3 mm drills and 6 mm pads. The viewer uses the pairing with the smallest sum of center distances across all 24 permutations, with no scaling, mirroring or registration. J102 and J103 switch positions on replay. Matching J102 by name yields about 88.98 mm. Matching the lower-left location gives about 0.336 mm. Fit depends on the enclosure, hardware and tolerances.

**另查焊盘 / Check pad spacing separately**

在对照页选择焊盘对，切换右板 replay 和 fixed，对照 W5500_CLK 的 R204.1 与 U302.33。表中含 115 个三版共有的双焊盘网络，仅保留焊盘标识唯一、分属不同顶层器件的配对。间距为焊盘中心直线距离。三板分别约 8.75、9.17、32.46 mm。孔位匹配不能代替走线检查，三者的间距差不能归因于先固定孔位。

Choose English in the viewer. Select a pad pair, then switch the right board between replay and fixed. The 115 shared two-pad nets have uniquely identified pins on different top-side components. On W5500_CLK the distance from R204.1 to U302.33 is about 8.75, 9.17 and 32.46 mm across the three boards. These are straight-line pad distances. Route length, electrical performance and the cause of a difference require separate checks.


## 在副本试一次 / Try it on a copy

解压后，先用 compare.html 选 manual 和 replay 对照 J105。第一次不用接入软件。实机示范版本为 Altium Designer 18，界面、功能和结果可能随版本而变，原始材料为中文。

复制 replay 文件夹，在 Altium Designer 打开副本的 A20-Replay.PrjPcb、Replay.PcbDoc。在 Knit 新对话里选副本，只发 prompt-zh.txt 里的问题。遇到写入就停。

[核对支持版本与插件](https://knitpcb.com/compatibility.html)　[下载 Knit](https://knitpcb.com/download.html)

只发 prompt-zh.txt 内文字，不附答案。登录并确认插件匹配、工程副本正确，禁止写入。问题如下。

仅检查当前 A20-Replay 工程的 Replay.PcbDoc。全程只读，不改编辑器原点，不移动、不写入、不保存。请从当前板文件读出 J105 钻孔中心。顶视，单位毫米，右和上为正，仅计算时减掉板框最小 X 和最小 Y。用这组板框相对坐标减去参考孔心 (192.8000, 95.3000)。请简要报告孔心 X、Y，带方向的两轴差和中心间直线距离，保留四位小数。不能读取就说明，别估算。

对照文件读数 (192.2526, 93.9800) mm。ΔX −0.5474 mm，ΔY −1.3200 mm，直线距离约 1.4290 mm。不符先检查单位、板框基准与位号。

Unzip and open compare.html. Select manual and replay to compare J105. This offline preview works without the software. The live check uses the Chinese interface with Altium Designer 18. Features, results and controls may differ by version.

[Check compatibility](https://knitpcb.com/compatibility.html)　[Get Knit](https://knitpcb.com/download.html)

Sign in and enable the matching plugin. Copy the replay folder. Open A20-Replay.PrjPcb and Replay.PcbDoc from that copy in Altium Designer. Select the copy in a new Knit chat. Paste just the question in prompt-en.txt. Stop if it proposes an edit. Use prompt-en.txt for a separate English trial. The live check uses Chinese. Do not supply the expected result.

Check only Replay.PcbDoc in the current A20-Replay project. Read only. Do not move, write or save anything. Do not change the editor origin. Read the J105 drill center in top view, in mm, positive right and up. For the calculation only, subtract the minimum X and Y of the board outline. From those board-relative coordinates subtract the reference center (192.8000, 95.3000). Give center X and Y, signed offsets with directions, and straight-line center distance to four decimal places. If unavailable, say so without estimating.

File result (192.2526, 93.9800) mm. ΔX −0.5474 mm, ΔY −1.3200 mm. Distance about 1.4290 mm. Check the file, units, datum and label if the answer differs.

## 离线复核 / Local verification

- 解压后双击 compare.html，按位号选择两个工程。可看全板、局部与底视。焊盘和板框按文件数据简化重画，只表示位姿，实际间隙与连线请在 AD 核实。
- data 文件夹包含逐件坐标、焊盘及本期复核表。顶视，原点取板框最小 X、Y，X 向右、Y 向上，单位 mm。角度为封装绝对角，AD 自定义原点可能不同。用位置差消除平移。
- Each folder has its own .PrjPcb and .PcbDoc. The offline viewer compare.html shows simplified pad shapes and placement only. Top view, X right and Y up in millimeters relative to minimum outline X and Y. Angles refer to the footprint. Check the origin in your CAD editor.
- Python 3.9+，无须额外依赖。脚本只读，直接从配套二进制 PcbDoc 读取器件、焊盘及网络，核对 CSV 和工程内文档引用。支持在解压目录或含 ZIP 及外部摘要的仓库目录运行。保持原件不变。第二行的路径换成你自己的工作副本。
- Run the first command in the extracted directory or cloned repository. The second command accepts a saved working copy. Replace the example path. The reader only covers the case file format. It cannot run AD's DRC.

    python verify.py
    python verify.py "path/to/work/Replay.PcbDoc"

## 来源和使用边界 / Source and scope

Knit 教学案例提供的 A20 工程快照。随包内含每个阶段的工程文件、六页原理图和板文件。清除了本机路径和临时文件，仅附原素材中可用的项目库。外部模板、全局库、器件模型及输出配置可能需要在本机重新关联。程序不修改原文件。第三方器件和库权利保留，未另授商业许可。

A20 snapshots supplied for this Knit tutorial. Each includes the project, six schematic sheets and a PCB document. Temporary files and local paths were removed. Reconnect any unavailable external libraries, templates, output jobs or models locally. No new license for third-party content is granted. Verify the schematic, polarity, spacing, routing, rules and mechanical details in your environment before any fabrication. No manufacturing sign-off or bench test is claimed.
