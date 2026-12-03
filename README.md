# 玩家的电脑课 101

一个游戏装在硬盘上占 90 GB，只有 16 GB 内存的电脑怎么跑得动它？这份中文图解从双击游戏开始，跟着一帧画面走过硬盘、CPU、GPU、Windows 和显示器，也跟着一次操作走到竞技游戏服务器。

**[在线阅读《玩家的电脑课 101》](https://mark-yjx.github.io/gaming-pc-101/zh-cn/)**

[English edition](https://mark-yjx.github.io/gaming-pc-101/) · [简体中文源码](https://github.com/mark-yjx/gaming-pc-101/tree/zh-cn)

**离线阅读**　下载仓库或源码包，双击根目录的 [index.html](index.html)。图、动画和交互都已内嵌。查阅带出处的外部资料时才需要联网。浏览器关闭 JavaScript 后仍可看正文、图表和键盘动作的逐步对照。

## 从哪里开始

下表直接打开在线教程中的相应章节。

| 想弄明白的事 | 入口 |
| --- | --- |
| 90 GB 游戏装好、运行、退出，哪些资源会变？ | [一帧的来路与整机占用](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#journey) |
| 两颗八核为何跑出不同帧率？内存条上的 C26 又是什么？ | [9700X 与 9800X3D](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#x3d) · [三组 DDR5](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#cas-lab) |
| 比赛画面怎么调，屏幕为什么看着更清楚？ | [游戏画面菜单](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#graphics-settings) · [显示器](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#display) |
| 鼠标、鼠标垫和磁轴各影响输入的哪一步？ | [鼠标](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#mouse) · [鼠标垫](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#mousepads) · [RT 与方向键](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#rt-demo) |
| 一帧在等显卡、Windows，还是服务器？ | [Windows 调度](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#windows) · [渲染延迟](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#reflex) · [竞技网络](https://mark-yjx.github.io/gaming-pc-101/zh-cn/#packet-clock) |

## 修改与构建

在 `src/chapters/` 修改对应章节。章内锚点可直接分享，修订时尽量保留旧锚点。全站布局在 `src/layout.html`，样式和交互分别在 `src/style.css`、`src/guide.js`。按编号排列的章节会生成目录。图片源文件在 `assets/`，程序绘图的源码在 `scripts/art/`。

用 Python 3.10 或更新版本在仓库根目录执行。构建仅用标准库。

```sh
python3 scripts/build.py
python3 scripts/build.py --check
```

第一条命令把源码和素材打包为单个 `index.html`。第二条重新生成内存中的结果，与已提交的文件逐字节比较，同时检查重复 ID、本地链接、控件引用和媒体资源。提交中文修改时一并更新 `zh-cn` 分支的 `index.html`。GitHub Pages 在 `en` 或 `zh-cn` 分支收到提交后，会核对两份成品，一起发布到英文首页和 `/zh-cn/`。

浏览器回归用 Node.js 20+ 和 Playwright，可从仓库根目录运行。依赖只用于测试。

```sh
cd tests
npm ci
npx playwright install chromium firefox webkit
npm test
```

报告错误时，附上章节标题或锚点、原句、可核实的出处。反馈交互问题时，写出浏览器、按过的按钮、预期和实际结果。提交实测数据时，请带上游戏、场景、分辨率、画质、测试平台及统计指标。纯演算请写清假设和单位。[公开前的审稿记录](REVIEW.md)

## 署名与许可

代码采用 MIT。教程和原创图表采用 CC BY-SA 4.0，公开分享改编版时请保留署名、注明修改并按相同方式共享。单文件网页页尾也附有许可。署名可写为“《玩家的电脑课 101》，玩家的电脑课 101 贡献者”，同时附原作来源和许可链接。[许可范围](LICENSE) · [MIT 全文](licenses/MIT.txt) · [CC BY-SA 4.0 全文](licenses/CC-BY-SA-4.0.txt) · [图像来源](assets/README.md)
