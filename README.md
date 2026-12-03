# Gaming PC 101

How can a 90 GB game run on a PC with only 16 GB of RAM? Follow one play session from disk to a frame on screen, then follow a mouse movement from your hand to a multiplayer server. Fourteen illustrated chapters introduce the hardware, Windows and peripherals behind the game.

**[Read in English](https://mark-yjx.github.io/gaming-pc-101/) · [简体中文版](https://mark-yjx.github.io/gaming-pc-101/zh-cn/)**

For offline reading, download this branch and open [index.html](index.html) in a browser. Images, animations and interactive examples are embedded. The text, diagrams and keyboard step tables also work without JavaScript. Links to outside references and the other language open online.

## Pick a starting point

| Question | Jump to |
| --- | --- |
| What changes between installing a game, opening it and quitting? | [One game, four resources](https://mark-yjx.github.io/gaming-pc-101/#capacity-lab) |
| Why can two eight-core CPUs produce different frame rates? What does CL26 mean on a memory box? | [9700X vs. 9800X3D](https://mark-yjx.github.io/gaming-pc-101/#x3d) · [Three DDR5 profiles](https://mark-yjx.github.io/gaming-pc-101/#cas-lab) |
| Why do some competitive players lower settings, and what makes moving targets easier to see? | [Graphics settings](https://mark-yjx.github.io/gaming-pc-101/#graphics-settings) · [Displays](https://mark-yjx.github.io/gaming-pc-101/#display) |
| What changes when I adjust my mouse or enable Rapid Trigger? | [Mice](https://mark-yjx.github.io/gaming-pc-101/#mouse) · [Mouse pads](https://mark-yjx.github.io/gaming-pc-101/#mousepads) · [Keyboard animations](https://mark-yjx.github.io/gaming-pc-101/#rt-demo) |
| Is a frame waiting for Windows, the GPU or the server? | [Windows scheduling](https://mark-yjx.github.io/gaming-pc-101/#windows) · [NVIDIA Reflex](https://mark-yjx.github.io/gaming-pc-101/#reflex) · [Network timeline](https://mark-yjx.github.io/gaming-pc-101/#packet-clock) |

## Edit and build

The default branch, [en](https://github.com/mark-yjx/gaming-pc-101/tree/en), contains the English edition. The [zh-cn branch](https://github.com/mark-yjx/gaming-pc-101/tree/zh-cn) contains the Simplified Chinese edition. Edit the branch for your language. Both editions use the same chapter anchors so a link can point to the same diagram in either language.

Chapters are in `src/chapters/`, in reading order. The page template is `src/layout.html`, styles are in `src/style.css`, and interactive examples are in `src/guide.js`. Original assets are in `assets/`, with drawing programs in `scripts/art/`.

From the repository root, use Python 3.10 or newer. The build uses the standard library.

~~~sh
python3 scripts/build.py
python3 scripts/build.py --check
~~~

Commit both the sources and the rebuilt `index.html`. The check compares the generated page byte for byte and validates local links, control targets and embedded media. On a push to either language branch, the Pages workflow checks both editions and publishes them together. English is at the site root and Chinese at `/zh-cn/`.

Optional browser regression tests use Node.js 20+ and Playwright.

~~~sh
cd tests
npm ci
npx playwright install chromium firefox webkit
npm test
~~~

When reporting an error, include the chapter or anchor, the sentence or control, and a source or steps to reproduce. For measurements, include the game, scene, resolution, graphics settings, hardware and metric. For calculations, state assumptions and units. [Editorial review](REVIEW.md)

## Credit and reuse

Code is under MIT. The tutorial and original illustrations are under CC BY-SA 4.0. Credit “Gaming PC 101, by the Gaming PC 101 contributors,” link to the work and license, and identify changes. Publish adaptations under the same or a compatible license. The standalone page includes attribution and license details. [License scope](LICENSE) · [MIT](licenses/MIT.txt) · [CC BY-SA 4.0](licenses/CC-BY-SA-4.0.txt) · [Asset credits](assets/README.md)
