# Image sources and reuse

| Files | What they show and where they came from |
| --- | --- |
| [hardware/cover.jpg](hardware/cover.jpg) and [hardware/exploded.jpg](hardware/exploded.jpg) | AI-assisted illustrations of a desktop and an exploded motherboard. Approximate positions identify components and slots. Consult model-specific manuals for fit and wiring. |
| [graphics/](graphics/) | Original training scene, fence-sampling tests and simplified ray-traced room. Each comparison keeps camera or geometry fixed. The frame-generation example uses an illustrative intermediate pose. |
| [keyboard/](keyboard/) | Wide and narrow frames and GIFs from the same key trajectories. Rapid Trigger has eight key steps, and RS/SOCD has seven. The keyboard chapter explains every frame. |
| [Chapter sources](../src/chapters/) and [styles](../src/style.css) | HTML/CSS diagrams show cache links, timing, power contacts, refresh and networking. The X3D chart links the original benchmark and states its conditions and derivation. |

The tutorial and illustrations are offered under CC BY-SA 4.0 to the extent that the project holds licensable rights. Code uses MIT. Product names identify particular implementations. External resources and benchmarks belong to their respective authors. [Project license](../LICENSE)

## Regenerate the illustrations

The normal build uses the checked-in files. To modify their rendering, use Python 3.10+ with Pillow and NumPy. The fence-sampling script needs only the standard library. Pass a local Latin-capable TTF, OTF or TTC to the English keyboard renderer. Font and encoder versions can change the output bytes.

~~~sh
python3 scripts/art/sampling.py
python3 scripts/art/lighting.py
python3 scripts/art/training_court.py
python3 scripts/art/keyboard.py --font "/path/to/your/font.ttf"
python3 scripts/build.py
~~~

Each drawing script replaces its corresponding files. When changing a key trajectory, update the captions and step table as well. [Keyboard chapter source](../src/chapters/11-keyboard.html)

## Desktop illustrations

The cover is a 4:3 studio-style view of a mid-tower from the front left, with the side panel removed to show the cooler, two DIMMs, graphics card and PSU compartment. The exploded view places the CPU, tower cooler, two DDR5 DIMMs, M.2 2280 SSD and graphics card above an ATX board. Hotspots and numbered labels are separate HTML elements with keyboard-accessible links.

The original Chinese prompts are preserved verbatim with the source-language assets. [Original prompts](https://github.com/mark-yjx/gaming-pc-101/blob/zh-cn/assets/README.md)
