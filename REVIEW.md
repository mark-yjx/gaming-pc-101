# 公开前审稿记录

2026-12-02。读者设定为熟悉游戏、首次系统学习 PC 硬件的玩家。核对范围包括 14 章正文、图表和引用、离线网页、源码与许可。

**结论**　这一版可以作为首个公开版本。上一版最容易误导读者的三处是帧率计数的位置、CPU 写入何时抵达 DRAM、QPC 的计数单位。三处均已修改。全书首次阅读可以从一局游戏的三个动作进入，细分参数保留在相应章节。

## 审稿意见与处理

| 优先级 | 上一版的问题 | 建议与已完成的修改 |
| --- | --- | --- |
| 高 | 显示器章把 FPS 写成“显卡每秒交出多少张画面”，在开启帧生成时会混淆引擎帧、显示画面和面板刷新。 | 统一了第一章、图形、显示器和延迟章的口径。用 60 个引擎帧、约 120 张不同画面、固定 240 次刷新讲清同一秒里的三种计数，并列出 PresentMon 的采样位置。[帧数示例](index.html#frame-counts) · [PresentMon 指标定义](https://raw.githubusercontent.com/GameTechDev/PresentMon/d6dd0710d7fa1217c0105f71d5d93e5334d62a20/README-CaptureApplication.md) |
| 高 | 存储程序动画写“从主存取出”“写回完成”，图中的数立刻变化，容易读成每次都要等内存条完成一次读写。 | 图中显示这个线程能读到的地址值。切换读数、相加和存回后，说明分别指出寄存器、缓存命中和稍后写回 DRAM 的位置。[冯·诺依曼架构示意](index.html#von-neumann) |
| 高 | Windows 章把两次 QPC 相减直接说成经过的时间，计数单位缺了一步。 | 补上计数差除以 QueryPerformanceFrequency 的换算。示例中，10 MHz 下的 100,000 个计数等于 10 ms。唤醒图另列刻度相位、定时器到期与就绪线程获得 CPU 的条件。[时钟与唤醒](index.html#timer-resolution) · [微软计时文档](https://learn.microsoft.com/en-us/windows/win32/sysinfo/acquiring-high-resolution-time-stamps) |
| 高 | X3D 图给出约 20% 的差距，读者容易把整机实验当成 3D V-Cache 的固定收益。工作站一节的教学算例也缺少真实任务的参照。 | 在 X3D 图下写明游戏、RTX 5090、画质、光追、DDR5-6000 CL30 与平均 FPS。复算 1080p 的 (107 − 89) ÷ 89 ≈ 20.2%，解释 4K 取值来自原测的 77 FPS 和标准 9700X 低两帧的说明。工作站章另列着色器编译的秒数，并交代缓存命中率需要额外计数器测量。[X3D 图](index.html#x3d) · [蜘蛛侠原测](https://www.techspot.com/article/3147-amd-expo-ull-ultra-low-latency-memory/) · [编译原测](https://www.techspot.com/review/3020-amd-ryzen-threadripper-9980x-9970x/) |
| 中 | 三组 DDR5 的数学换算正确，套条标签与 CPU 对不同插法的额定支持却相隔很远。 | 在换算表后就地解释 Rank、两根与四根的负载，以及 AMD 和 Intel 标定速率的条件。对 8400 C34、6400 C28、6000 C26 都同时保留 CAS 纳秒数和双通道理论带宽。[三组 DDR5](index.html#cas-lab) · [AMD 支持表](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-7-9800x3d.html) |
| 中 | 资源占用图尽管已经画出空闲后台，整机 CPU 百分比的分母仍然抽象。网络章也把 ping 和确认动作放在两段文字里讲。 | 给出 16 个逻辑处理器中一个忙满等于整机时间的 6.25%，保留桌面 CPU、RAM、显存基线。网络章把本地预测、上行 16 ms、等候 5 ms、下行 19 ms 放进一张图，读者可算出 35 ms 与 40 ms。[整机快照](index.html#capacity-lab) · [网络时序](index.html#packet-clock) · [Riot 的网络设计说明](https://www.riotgames.com/en/news/peeking-valorants-netcode) |
| 中 | “拉伸后灵敏度不变”缺少游戏和输入条件。鼠标报告间隔的差值也很容易被误读为整机延迟收益。 | 在 4∶3 例子里固定《CS2》的视野规则、灵敏度和原始输入。为 1 kHz 与 8 kHz 增加均匀到达模型，平均等待下一次上报只差约 0.44 ms，后面的 CPU、GPU 和屏幕仍各自耗时。[竞技画面](index.html#competitive-graphics) · [回报率](index.html#mouse-polling) |
| 中 | 目录一次列出 14 章。首屏缺少读屏地标，互连图从三级跳到五级标题，一些图上的标签无法稳定传达时间或状态。 | 增加“打开游戏、走到街角、甩动鼠标”三个初读入口。修正标题层级、图表分组和 VRR 时间线的文字读法。键盘图保留逐步图注和完整对照表，去掉重复播报。加深箭头和流水线空格点的颜色。[第一章](index.html#journey) · [VRR 时间线](index.html#vrr) |
| 发布 | 单个 HTML 方便阅读，但图片嵌在长串数据中，仓库里无法单改一章，也没有明确再分发条款。几份资料的旧镜像返回错误。 | 拆出逐章源码、54 个图像资源及四个绘图脚本。保留离线成品，增加可重复构建、浏览器回归、署名与分项许可。更换了有问题的内存时序、CRT 扫描、Intel 架构、DLSS 与帧计数引用。纸质页脚也能看到署名和 CC 许可地址。[构建方法](README.md) · [素材来源](assets/README.md) · [许可范围](LICENSE) |

## 核对后保留的内容

- **硬盘。** 行业并列写 SLC、MLC、TLC、QLC 时，MLC 常特指两位。保留三星同时使用“2-bit MLC”和“3-bit MLC”的具体产品出处。48 GB 模拟写入按图中假设分别用 30 秒和 43.5 秒。pSLC、FTL 映射、独立 DRAM、HMB 和垃圾回收各有独立说明。Windows 单盘示例保留系统需要的 EFI 和恢复分区。[硬盘章节](index.html#storage) · [三星 970 PRO 资料](https://download.semiconductor.samsung.com/resources/brochure/SAMSUNG_SSD_970_Brochure_Web.pdf)
- **电源与外设。** 80 PLUS 按 230 V EU 内置非冗余条件比较七档半载效率。显示器保留 Fast TN 在特定刷新率、灰阶响应和频闪状态下的优势，以及 OLED、固定刷新、VRR 的对照。逐页核对了 XG248QSG Ace 手册中 ELMB 2 与 ELMB Sync 的适用状态。键盘示意区分 RT 的行程反向触发、RS 的深度选择，以及 SOCD 对冲突方向的输出规则。[80 PLUS 各负载表](https://www.clearesult.com/80plus/80plus-psu-ratings-explained) · [华硕显示器手册](https://gzhls.at/blob/ldb/a/8/6/f/71a3bfb5562c06ea3aed5b279198c887956f.pdf#page=18) · [Wooting 规则说明](https://wooting.io/post/rappy-snappy-tappy)
- **调度。** 保留 Process Lasso 的后台编码例子。优先级影响争用时谁先运行，硬亲和性限制允许的逻辑处理器，CPU Sets 表示位置偏好，IRQ 亲和性作用在设备中断上。Windows 定时器行为按系统版本说明。[Windows 章节](index.html#windows) · [微软的 CPU Sets 文档](https://learn.microsoft.com/en-us/windows/win32/procthread/cpu-sets) · [微软的 timeBeginPeriod 文档](https://learn.microsoft.com/en-us/windows/win32/api/timeapi/nf-timeapi-timebeginperiod)

## 验收范围

| 项目 | 实际检查 |
| --- | --- |
| 构建 | 单文件由 Python 标准库生成。构建器检查重复 ID、锚点、控件目标和嵌入媒体。发布包在另一个空目录解压后，重新构建的 HTML 与成品逐字节一致。 |
| 离线与交互 | Chromium、Firefox、WebKit 三种浏览器引擎均从本地文件打开，阻断 HTTP(S) 资源。核对无脚本阅读、资源快照、CAS 换算、SSD 曲线、键盘逐帧与 GIF 下载。Chromium 另检查了全部主要交互、七种宽度（320 至 1440 CSS 像素）、页内锚点和 40 个图片元素。 |
| 图与源文件 | 20 个图形素材和 32 个键盘素材在独立目录重绘，与发布的 52 个文件逐字节相同。两张 AI 辅助主机图以仓库里的 JPEG 为源，已单列来源。 |
| 无障碍与打印 | 修前 axe-core 4.10.3 报告两类问题，涉及六处节点。修后以展开正文、默认交互状态检查，自动报告零项违规。对仍需判读的 44 个对比度节点检查了文本、背景、渐变色端点或编号伪元素，所检查颜色组合最低约 5.39∶1。另以键盘、浏览器无障碍树核对跳过导航、滑块、逐步说明和 VRR 读法。A4 打印稿共 44 页，末页保留署名和许可网址。 |
| 引用 | 对 166 个不同的外部链接目标进行了访问检查，按目标地址忽略页内片段。部分厂商和媒体对脚本返回 403，另经网页检索核到对应原页。重要规格使用厂商资料，游戏表现使用原始测评。返回状态只用于检查链接。 |

性能图引用第三方实测。内存、定时器、网络和设备占用示例按标明的假设演算。本次验证覆盖网页与图表，未在这些处理器、显示器和外设上逐件复测，也未做真实读屏器用户测试。若后续补实机成绩，建议同时提交采集工具、游戏版本和可重复场景，方便下一位贡献者复核。

本次审稿对应的离线 HTML 的 SHA-256 为 `5bc9d2a084aebbd2c80451dd7502089f958c5fd3527528e16128a01fc33c8346`。
