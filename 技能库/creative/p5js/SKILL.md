---
name: p5js
description: "用于制作 p5.js 草图时：生成艺术、着色器、交互与 3D。"
version: 1.0.0
author: SHL0MS, Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [creative-coding, generative-art, p5js, canvas, interactive, visualization, webgl, shaders, animation]
    related_skills: [ascii-video, manim-video, excalidraw]
---

# p5.js 制作流水线

## 使用时机

当用户请求以下内容时使用：p5.js 草图、创意编程、生成艺术、交互式可视化、画布动画、浏览器端视觉艺术、数据可视化、着色器效果，或任何 p5.js 项目。

## 内容简介

使用 p5.js 制作交互式与生成式视觉艺术的流水线。创建浏览器端草图、生成艺术、数据可视化、交互体验、3D 场景、音频响应视觉与动态图形——导出为 HTML、PNG、GIF、MP4 或 SVG。涵盖：2D/3D 渲染、噪声与粒子系统、流场、着色器（GLSL）、像素操作、动态字体、WebGL 场景、音频分析、鼠标/键盘交互，以及无头高分辨率导出。

## 创意标准

这是在浏览器中渲染的视觉艺术。画布是媒介，算法是画笔。

**在写下第一行代码之前**，先阐明创意概念。这件作品传达什么？是什么让观者停止滑动？它与代码教程示例的区别在哪里？用户的提示词只是起点——以创意上的进取心去解读它。

**首次渲染的优异程度不可妥协。** 输出在首次加载时必须在视觉上引人注目。如果它看起来像 p5.js 教程练习、默认配置，或“AI 生成的创意编程”，那就是错的。交付前重新构思。

**超越参考词汇表。** 参考文档中的噪声函数、粒子系统、配色方案与着色器效果只是起步词汇表。每个项目都要组合、叠加、发明。目录是颜料的调色板——画作由你写就。

**主动发挥创意。** 如果用户要求“一个粒子系统”，就交付一个带有涌现式群集行为、拖尾残影回声、随配色偏移的景深雾，以及会呼吸的背景噪声场的粒子系统。至少包含一个用户未要求但会欣赏的视觉细节。

**致密、分层、审慎。** 每一帧都应值得观看。绝不用平白的白色背景。始终具备构图层次。始终有意识地用色。始终包含仅在细看时才浮现的微观细节。

**美学统一优于功能数量。** 所有元素必须服务于统一的视觉语言——共同的色温、一致的描边粗细词汇、和谐的运动速度。一个带有十个互不相关效果的草图，劣于一个只有三个彼此相属效果的草图。

## 模式

| 模式 | 输入 | 输出 | 参考 |
|------|-------|--------|-----------|
| **生成艺术** | 种子 / 参数 | 程序化视觉构图（静态或动画） | `references/visual-effects.md` |
| **数据可视化** | 数据集 / API | 交互式图表、图形、自定义数据展示 | `references/interaction.md` |
| **交互体验** | 无（由用户驱动） | 鼠标/键盘/触摸驱动的草图 | `references/interaction.md` |
| **动画 / 动态图形** | 时间轴 / 分镜 | 定时序列、动态字体、转场 | `references/animation.md` |
| **3D 场景** | 概念描述 | WebGL 几何体、光照、相机、材质 | `references/webgl-and-3d.md` |
| **图像处理** | 图像文件 | 像素操作、滤镜、马赛克、点彩 | `references/visual-effects.md` § Pixel Manipulation |
| **音频响应** | 音频文件 / 麦克风 | 声音驱动的生成式视觉 | `references/interaction.md` § Audio Input |

## 技术栈

每个项目一个自包含的 HTML 文件。无需构建步骤。

| 层级 | 工具 | 用途 |
|-------|------|---------|
| 核心 | p5.js 1.11.3（CDN） | 画布渲染、数学计算、变换、事件处理 |
| 3D | p5.js WebGL 模式 | 3D 几何体、相机、光照、GLSL 着色器 |
| 音频 | p5.sound.js（CDN） | FFT 分析、振幅、麦克风输入、振荡器 |
| 导出 | 内置 `saveCanvas()` / `saveGif()` / `saveFrames()` | PNG、GIF、帧序列输出 |
| 录制 | CCapture.js（可选） | 确定帧率的视频录制（WebM、GIF） |
| 无头 | Puppeteer + Node.js（可选） | 自动化高分辨率渲染，经 ffmpeg 输出 MP4 |
| SVG | p5.js-svg 1.6.0（可选） | 用于印刷的矢量输出——需要 p5.js 1.x |
| 自然媒介 | p5.brush（可选） | 水彩、炭笔、钢笔——需要 p5.js 2.x + WEBGL |
| 纹理 | p5.grain（可选） | 胶片颗粒、纹理叠加 |
| 字体 | Google Fonts / `loadFont()` | 通过 OTF/TTF/WOFF2 自定义字体排印 |

### 版本说明

**p5.js 1.x**（1.11.3）是默认版本——稳定、文档完善、库兼容性最广。除非项目需要 2.x 特性，否则使用该版本。

**p5.js 2.x**（2.2+）新增：以 `async setup()` 取代 `preload()`、OKLCH/OKLAB 颜色模式、`splineVertex()`、着色器 `.modify()` API、可变字体、`textToContours()`、指针事件。p5.brush 需要该版本。参见 `references/core-api.md` § p5.js 2.0。

## 流水线

每个项目都遵循同一条 6 阶段路径：

```
CONCEPT → DESIGN → CODE → PREVIEW → EXPORT → VERIFY
```

1. **CONCEPT** — 阐明创意构想：氛围、色彩世界、运动词汇、使之独特之处
2. **DESIGN** — 选择模式、画布尺寸、交互模型、色彩系统、导出格式。将概念映射为技术决策
3. **CODE** — 编写单个含内联 p5.js 的 HTML 文件。结构：全局变量 → `preload()` → `setup()` → `draw()` → 辅助函数 → 类 → 事件处理函数
4. **PREVIEW** — 在浏览器中打开，核验视觉质量。按目标分辨率测试。检查性能
5. **EXPORT** — 捕获输出：PNG 用 `saveCanvas()`，GIF 用 `saveGif()`，MP4 用 `saveFrames()` + ffmpeg，无头批处理用 Puppeteer
6. **VERIFY** — 输出是否与概念相符？在预定的显示尺寸下是否视觉上引人注目？你会把它装框吗？

## 创意方向

### 美学维度

| 维度 | 选项 | 参考 |
|-----------|---------|-----------|
| **色彩系统** | HSB/HSL、RGB、命名调色板、程序化和声、梯度插值 | `references/color-systems.md` |
| **噪声词汇** | Perlin 噪声、simplex、分形（多倍频）、域扭曲、旋度噪声 | `references/visual-effects.md` § Noise |
| **粒子系统** | 基于物理、群集、拖尾绘制、吸引子驱动、流场跟随 | `references/visual-effects.md` § Particles |
| **形状语言** | 几何图元、自定义顶点、贝塞尔曲线、SVG 路径 | `references/shapes-and-geometry.md` |
| **运动风格** | 缓动、弹簧式、噪声驱动、物理模拟、线性插值、阶跃 | `references/animation.md` |
| **字体排印** | 系统字体、加载的 OTF、`textToPoints()` 粒子文字、动态 | `references/typography.md` |
| **着色器效果** | GLSL 片元/顶点、滤镜着色器、后处理、反馈回路 | `references/webgl-and-3d.md` § Shaders |
| **构图** | 网格、径向、黄金比例、三分法、有机散布、平铺 | `references/core-api.md` § Composition |
| **交互模型** | 鼠标跟随、点击生成、拖拽、键盘状态、滚动驱动、麦克风输入 | `references/interaction.md` |
| **混合模式** | `BLEND`、`ADD`、`MULTIPLY`、`SCREEN`、`DIFFERENCE`、`EXCLUSION`、`OVERLAY` | `references/color-systems.md` § Blend Modes |
| **分层** | `createGraphics()` 离屏缓冲、alpha 合成、遮罩 | `references/core-api.md` § Offscreen Buffers |
| **纹理** | Perlin 表面、点绘、排线、半色调、像素排序 | `references/visual-effects.md` § Texture Generation |

### 每个项目的差异化规则

绝不使用默认配置。每个项目都必须做到：

- **自定义配色方案** — 绝不使用未经处理的 `fill(255, 0, 0)`。始终采用经设计的 3-7 色配色方案
- **自定义描边粗细词汇** — 细强调（0.5）、中等结构（1-2）、粗重点（3-5）
- **背景处理** — 绝不使用朴素的 `background(0)` 或 `background(255)`。始终带纹理、渐变或分层
- **运动多样性** — 不同元素采用不同速度。主元素 1x，次要素 0.3x，氛围元素 0.1x
- **至少一个自创元素** — 自定义的粒子行为、新颖的噪声用法、独特的交互响应

### 项目专属的发明

每个项目至少发明以下之一：

- 与氛围匹配的自定义配色方案（而非预设）
- 新颖的噪声场组合（例如旋度噪声 + 域扭曲 + 反馈）
- 独特的粒子行为（自定义力、自定义拖尾、自定义生成）
- 用户未要求但能提升作品的交互机制
- 创造视觉层次的构图手法

### 参数设计原则

参数应当从算法中涌现，而非来自通用菜单。要问：“*这个*系统的哪些属性应当可调？”

**好的参数**暴露算法的特性：

- **数量** — 粒子数、分支数、单元数（控制密度）
- **尺度** — 噪声频率、元素尺寸、间距（控制纹理）
- **速率** — 速度、增长率、衰减率（控制能量）
- **阈值** — 行为何时改变？（控制戏剧性）
- **比率** — 比例、诸力之间的平衡（控制和声）

**坏的参数**是与算法无关的通用控件：

- “color1”、“color2”、“size” ——脱离语境即无意义
- 与效果无关的开关
- 仅改变外观而不改变行为的参数

每个参数都应改变算法的*思考方式*，而不只是*外观*。一个改变噪声倍频的“turbulence”参数是好的。一个只改变 `ellipse()` 半径的“particle size”滑块是浅薄的。

## 工作流程

### 步骤 1：创意构想

在任何代码之前，先阐明：

- **情绪 / 氛围**：观者应当感受到什么？沉思？振奋？不安？嬉戏？
- **视觉叙事**：随时间（或交互）发生了什么？累积？衰减？转化？振荡？
- **色彩世界**：暖/冷？单色？互补？主色相是什么？强调色是什么？
- **形状语言**：有机曲线？锐利几何？点？线？混合？
- **运动词汇**：缓慢漂移？爆发式迸发？呼吸式脉动？机械般精确？
- **使这一作品与众不同的地方**：让这个草图独一无二的那一点是什么？

将用户的提示词映射为美学选择。“放松的生成式背景”与“故障风格数据可视化”在所有方面都要求不同。

### 步骤 2：技术设计

- **模式** — 上表中的 7 种模式之一
- **画布尺寸** — 横版 1920x1080、竖版 1080x1920、方形 1080x1080，或自适应的 `windowWidth/windowHeight`
- **渲染器** — `P2D`（默认）或 `WEBGL`（用于 3D、着色器、高级混合模式）
- **帧率** — 60fps（交互）、30fps（氛围动画），或 `noLoop()`（静态生成）
- **导出目标** — 浏览器显示、PNG 静帧、GIF 循环、MP4 视频、SVG 矢量
- **交互模型** — 被动（无输入）、鼠标驱动、键盘驱动、音频响应、滚动驱动
- **查看器 UI** — 对于交互式生成艺术，从 `templates/viewer.html` 起步，它提供种子导航、参数滑块与下载。对于简单草图或视频导出，使用裸 HTML

### 步骤 3：编写草图代码

对于**交互式生成艺术**（种子探索、参数调优）：从 `templates/viewer.html` 起步。先阅读模板，保留固定区块（种子导航、操作按钮），替换算法与参数控件。这样即可向用户提供种子的上一张/下一张/随机/跳转、实时更新的参数滑块，以及 PNG 下载——全部已接通。

对于**动画、视频导出或简单草图**：使用裸 HTML：

单个 HTML 文件。结构如下：

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Project Name</title>
  <script>p5.disableFriendlyErrors = true;</script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.11.3/p5.min.js"></script>
  <!-- <script src="https://cdnjs.cloudflare.com/ajax/libs/p5.js/1.11.3/addons/p5.sound.min.js"></script> -->
  <!-- <script src="https://unpkg.com/p5.js-svg@1.6.0"></script> -->  <!-- SVG export -->
  <!-- <script src="https://cdn.jsdelivr.net/npm/ccapture.js-npmfixed/build/CCapture.all.min.js"></script> -->  <!-- video capture -->
  <style>
    html, body { margin: 0; padding: 0; overflow: hidden; }
    canvas { display: block; }
  </style>
</head>
<body>
<script>
// === Configuration ===
const CONFIG = {
  seed: 42,
  // ... project-specific params
};

// === Color Palette ===
const PALETTE = {
  bg: '#0a0a0f',
  primary: '#e8d5b7',
  // ...
};

// === Global State ===
let particles = [];

// === Preload (fonts, images, data) ===
function preload() {
  // font = loadFont('...');
}

// === Setup ===
function setup() {
  createCanvas(1920, 1080);
  randomSeed(CONFIG.seed);
  noiseSeed(CONFIG.seed);
  colorMode(HSB, 360, 100, 100, 100);
  // Initialize state...
}

// === Draw Loop ===
function draw() {
  // Render frame...
}

// === Helper Functions ===
// ...

// === Classes ===
class Particle {
  // ...
}

// === Event Handlers ===
function mousePressed() { /* ... */ }
function keyPressed() { /* ... */ }
function windowResized() { resizeCanvas(windowWidth, windowHeight); }
</script>
</body>
</html>
```

关键实现模式：

- **带种子的随机性**：始终使用 `randomSeed()` + `noiseSeed()` 以保证可复现
- **颜色模式**：使用 `colorMode(HSB, 360, 100, 100, 100)` 获得直观的颜色控制
- **状态分离**：CONFIG 存放参数，PALETTE 存放颜色，全局变量存放可变状态
- **基于类的实体**：粒子、智能体、形状都写为带有 `update()` + `display()` 方法的类
- **离屏缓冲**：用 `createGraphics()` 实现分层构图、拖尾、遮罩

### 步骤 4：预览与迭代

- 直接在浏览器中打开 HTML 文件——基础草图无需服务器
- 从本地文件调用 `loadImage()`/`loadFont()` 时：使用 `scripts/serve.sh` 或 `python -m http.server --bind 127.0.0.1`
- 用 Chrome DevTools 的 Performance 面板核验 60fps
- 按目标导出分辨率测试，而非仅看窗口尺寸
- 调整参数，直到视觉呈现与步骤 1 的概念相符

### 步骤 5：导出

| 格式 | 方法 | 命令 |
|--------|--------|---------|
| **PNG** | 在 `keyPressed()` 中调用 `saveCanvas('output', 'png')` | 按 's' 保存 |
| **高分辨率 PNG** | Puppeteer 无头捕获 | `node scripts/export-frames.js sketch.html --width 3840 --height 2160 --frames 1` |
| **GIF** | `saveGif('output', 5)` ——捕获 N 秒 | 按 'g' 保存 |
| **帧序列** | `saveFrames('frame', 'png', 10, 22)` ——22fps 下 10 秒（p5 将其上限设为 22fps / 15 秒）；写出 `frame0.png`、`frame1.png`、…… | 然后执行 `ffmpeg -framerate 22 -start_number 0 -i frame%d.png -c:v libx264 -pix_fmt yuv420p output.mp4` |
| **MP4** | Puppeteer 帧捕获 + ffmpeg | `bash scripts/render.sh sketch.html output.mp4 --duration 30 --fps 30` |
| **SVG** | 配合 p5.js-svg 使用 `createCanvas(w, h, SVG)` | `save('output.svg')` |

### 步骤 6：质量核验

- **是否与构想相符？** 将输出与创意概念对照。如果看起来平庸，回到步骤 1
- **分辨率检查**：在目标显示尺寸下是否清晰？是否无混叠伪影？
- **性能检查**：在浏览器中能否保持 60fps？（动画最低 30fps）
- **色彩检查**：颜色是否相互协调？在浅色与深色显示器上都测试
- **边界情况**：画布边缘会怎样？缩放时会怎样？运行 10 分钟后会怎样？

## 关键实现要点

### 性能——先关闭 FES

Friendly Error System（FES）最多带来 10 倍开销。在每个生产草图中关闭它：

```javascript
p5.disableFriendlyErrors = true;  // BEFORE setup()

function setup() {
  pixelDensity(1);  // prevent 2x-4x overdraw on retina
  createCanvas(1920, 1080);
}
```

在热点循环（粒子、像素操作）中，用 `Math.*` 代替 p5 包装函数——实测更快：

```javascript
// In draw() or update() hot paths:
let a = Math.sin(t);          // not sin(t)
let r = Math.sqrt(dx*dx+dy*dy); // not dist() — or better: skip sqrt, compare magSq
let v = Math.random();        // not random() — when seed not needed
let m = Math.min(a, b);       // not min(a, b)
```

绝不在 `draw()` 内 `console.log()`。绝不在 `draw()` 内操作 DOM。参见 `references/troubleshooting.md` § Performance。

### 带种子的随机性——始终如此

每个生成式草图都必须可复现。相同种子，相同输出。

```javascript
function setup() {
  randomSeed(CONFIG.seed);
  noiseSeed(CONFIG.seed);
  // All random() and noise() calls now deterministic
}
```

绝不为生成内容使用 `Math.random()`——仅可用于性能关键的、非视觉的代码。视觉元素始终使用 `random()`。若需要随机种子：`CONFIG.seed = floor(random(99999))`。

### 生成艺术平台支持（fxhash / Art Blocks）

对于生成艺术平台，用平台的确定性随机替换 p5 的 PRNG：

```javascript
// fxhash convention
const SEED = $fx.hash;              // unique per mint
const rng = $fx.rand;               // deterministic PRNG
$fx.features({ palette: 'warm', complexity: 'high' });

// In setup():
randomSeed(SEED);   // for p5's noise()
noiseSeed(SEED);

// Replace random() with rng() for platform determinism
let x = rng() * width;  // instead of random(width)
```

参见 `references/export-pipeline.md` § Platform Export。

### 颜色模式——使用 HSB

对于生成艺术，HSB（色相、饱和度、明度）比 RGB 明显更易用：

```javascript
colorMode(HSB, 360, 100, 100, 100);
// Now: fill(hue, sat, bri, alpha)
// Rotate hue: fill((baseHue + offset) % 360, 80, 90)
// Desaturate: fill(hue, sat * 0.3, bri)
// Darken: fill(hue, sat, bri * 0.5)
```

绝不硬编码原始 RGB 值。定义调色板对象，以程序化方式派生变化。参见 `references/color-systems.md`。

### 噪声——多倍频，而非原始值

原始的 `noise(x, y)` 看起来像平滑的团块。叠加倍频以获得自然纹理：

```javascript
function fbm(x, y, octaves = 4) {
  let val = 0, amp = 1, freq = 1, sum = 0;
  for (let i = 0; i < octaves; i++) {
    val += noise(x * freq, y * freq) * amp;
    sum += amp;
    amp *= 0.5;
    freq *= 2;
  }
  return val / sum;
}
```

对于流动的有机形态，使用**域扭曲**：将噪声输出反馈为噪声输入的坐标。参见 `references/visual-effects.md`。

### 用 createGraphics() 分层——非可选

扁平的单一通道渲染看起来很平。用离屏缓冲进行构图：

```javascript
let bgLayer, fgLayer, trailLayer;
function setup() {
  createCanvas(1920, 1080);
  bgLayer = createGraphics(width, height);
  fgLayer = createGraphics(width, height);
  trailLayer = createGraphics(width, height);
}
function draw() {
  renderBackground(bgLayer);
  renderTrails(trailLayer);   // persistent, fading
  renderForeground(fgLayer);  // cleared each frame
  image(bgLayer, 0, 0);
  image(trailLayer, 0, 0);
  image(fgLayer, 0, 0);
}
```

### 性能——尽可能向量化

p5.js 的绘制调用开销很大。对于数千个粒子：

```javascript
// SLOW: individual shapes
for (let p of particles) {
  ellipse(p.x, p.y, p.size);
}

// FAST: single shape with beginShape()
beginShape(POINTS);
for (let p of particles) {
  vertex(p.x, p.y);
}
endShape();

// FASTEST: pixel buffer for massive counts
loadPixels();
for (let p of particles) {
  let idx = 4 * (floor(p.y) * width + floor(p.x));
  pixels[idx] = r; pixels[idx+1] = g; pixels[idx+2] = b; pixels[idx+3] = 255;
}
updatePixels();
```

参见 `references/troubleshooting.md` § Performance。

### 多草图的实例模式

全局模式会污染 `window`。生产环境请使用实例模式：

```javascript
const sketch = (p) => {
  p.setup = function() {
    p.createCanvas(800, 800);
  };
  p.draw = function() {
    p.background(0);
    p.ellipse(p.mouseX, p.mouseY, 50);
  };
};
new p5(sketch, 'canvas-container');
```

在单页中嵌入多个草图或与框架集成时必须使用。

### WebGL 模式的陷阱

- `createCanvas(w, h, WEBGL)` ——原点在中心，而非左上角
- Y 轴方向相反（WEBGL 中 Y 的正向朝上，P2D 中朝下）
- 用 `translate(-width/2, -height/2)` 获得类似 P2D 的坐标
- 每个变换周围都要配对 `push()`/`pop()` ——矩阵栈溢出是静默的
- `texture()` 要在 `rect()`/`plane()` 之前——不是之后
- 自定义着色器：`createShader(vert, frag)` ——在多个浏览器上测试

### 导出——按键绑定约定

每个草图都应在 `keyPressed()` 中包含以下内容：

```javascript
function keyPressed() {
  if (key === 's' || key === 'S') saveCanvas('output', 'png');
  if (key === 'g' || key === 'G') saveGif('output', 5);
  if (key === 'r' || key === 'R') { randomSeed(millis()); noiseSeed(millis()); }
  if (key === ' ') CONFIG.paused = !CONFIG.paused;
}
```

### 无头视频导出——使用 noLoop()

通过 Puppeteer 进行无头渲染时，草图**必须**在 setup 中使用 `noLoop()`。否则，p5 的绘制循环自由运行而截图很慢——草图跑到前面，你会得到被跳过或重复的帧。

```javascript
function setup() {
  createCanvas(1920, 1080);
  pixelDensity(1);
  noLoop();                    // capture script controls frame advance
  window._p5Ready = true;      // signal readiness to capture script
}
```

随附的 `scripts/export-frames.js` 会检测 `_p5Ready`，并为每次捕获调用一次 `redraw()`，实现精确的 1:1 帧对应。参见 `references/export-pipeline.md` § Deterministic Capture。

对于多场景视频，使用按片段（per-clip）的架构：每个场景一个 HTML，独立渲染，用 `ffmpeg -f concat` 拼接。参见 `references/export-pipeline.md` § Per-Clip Architecture。

### 智能体工作流程

构建 p5.js 草图时：

1. **写出 HTML 文件** — 单个自包含文件，全部代码内联
2. **在浏览器中打开** — `open sketch.html`（macOS）或 `xdg-open sketch.html`（Linux）
3. **本地资源**（字体、图像）需要服务器：在项目目录中运行 `python -m http.server --bind 127.0.0.1 8080`，然后打开 `http://127.0.0.1:8080/sketch.html`
4. **导出 PNG/GIF** — 如上文所示添加 `keyPressed()` 快捷键，并告知用户按哪个键
5. **无头导出** — 用 `node scripts/export-frames.js sketch.html --frames 300` 进行自动帧捕获（草图必须使用 `noLoop()` + `_p5Ready`）
6. **MP4 渲染** — `bash scripts/render.sh sketch.html output.mp4 --duration 30`
7. **迭代打磨** — 编辑 HTML 文件，用户刷新浏览器查看变化
8. **按需加载参考文档** — 实现过程中需要时，使用 `skill_view(name="p5js", file_path="references/...")` 加载特定参考文件

## 性能目标

| 指标 | 目标 |
|--------|--------|
| 帧率（交互） | 持续 60fps |
| 帧率（动画导出） | 最低 30fps |
| 粒子数（P2D 形状） | 60fps 下 5,000-10,000 |
| 粒子数（像素缓冲） | 60fps 下 50,000-100,000 |
| 画布分辨率 | 最高 3840x2160（导出）、1920x1080（交互） |
| 文件大小（HTML） | < 100KB（不含 CDN 库） |
| 加载时间 | 首帧 < 2s |

## 参考文档

| 文件 | 内容 |
|------|----------|
| `references/core-api.md` | 画布设置、坐标系、绘制循环、`push()`/`pop()`、离屏缓冲、构图模式、`pixelDensity()`、响应式设计 |
| `references/shapes-and-geometry.md` | 2D 图元、`beginShape()`/`endShape()`、Bezier/Catmull-Rom 曲线、`vertex()` 系统、自定义形状、`p5.Vector`、有符号距离场、SVG 路径转换 |
| `references/visual-effects.md` | 噪声（Perlin、分形、域扭曲、旋度）、流场、粒子系统（物理、群集、拖尾）、像素操作、纹理生成（点绘、排线、半色调）、反馈回路、反应扩散 |
| `references/animation.md` | 基于帧的动画、缓动函数、`lerp()`/`map()`、弹簧物理、状态机、时间轴排序、基于 `millis()` 的计时、转场模式 |
| `references/typography.md` | `text()`、`loadFont()`、`textToPoints()`、动态字体、文字遮罩、字体度量、响应式文字尺寸 |
| `references/color-systems.md` | `colorMode()`、HSB/HSL/RGB、`lerpColor()`、`paletteLerp()`、程序化调色板、色彩和声、`blendMode()`、渐变渲染、精选调色板库 |
| `references/webgl-and-3d.md` | WEBGL 渲染器、3D 图元、相机、光照、材质、自定义几何体、GLSL 着色器（`createShader()`、`createFilterShader()`）、帧缓冲、后处理 |
| `references/interaction.md` | 鼠标事件、键盘状态、触摸输入、DOM 元素、`createSlider()`/`createButton()`、音频输入（p5.sound FFT/振幅）、滚动驱动动画、响应式事件 |
| `references/export-pipeline.md` | `saveCanvas()`、`saveGif()`、`saveFrames()`、确定性无头捕获、ffmpeg 帧转视频、CCapture.js、SVG 导出、按片段架构、平台导出（fxhash）、视频陷阱 |
| `references/troubleshooting.md` | 性能剖析、逐像素预算、常见错误、浏览器兼容性、WebGL 调试、字体加载问题、像素密度陷阱、内存泄漏、CORS |
| `templates/viewer.html` | 交互式查看器模板：种子导航（上一张/下一张/随机/跳转）、参数滑块、下载 PNG、响应式画布。探索式生成艺术从此起步 |

---

## 创意发散（仅当用户要求实验性/创意性/独特性输出时使用）

如果用户要求创意性、实验性、令人意外或非常规的输出，选择最契合的策略，并在生成代码**之前**推演其步骤。

- **概念融合** — 当用户指定两件要组合的事物，或想要混合美学时
- **SCAMPER** — 当用户想要对已知的生成艺术模式做变形时
- **距离联想** — 当用户给出单一概念并希望探索时（“做点关于时间的东西”）

### 概念融合

1. 命名两个不同的视觉系统（例如粒子物理 + 手写笔迹）
2. 映射对应关系（粒子 = 墨滴，力 = 笔压，场 = 字形）
3. 有选择地融合——保留能产生有趣涌现视觉的映射
4. 将融合编码为一个统一系统，而非并列的两个系统

### SCAMPER 变换

取一个已知的生成模式（流场、粒子系统、L-system、元胞自动机），系统性地变换它：

- **Substitute（替换）**：用文字字符替换圆，用渐变替换线
- **Combine（组合）**：合并两种模式（流场 + voronoi）
- **Adapt（适应）**：将 2D 模式应用于 3D 投影
- **Modify（修改）**：夸大尺度、扭曲坐标空间
- **Purpose（用途）**：用物理模拟做字体排印，用排序算法做色彩
- **Eliminate（消除）**：移除网格、移除颜色、移除对称
- **Reverse（反转）**：反向运行模拟，反转参数空间

### 距离联想

1. 锚定用户的概念（例如“孤独”）
2. 在三个距离上生成联想：
   - 近（显而易见的）：空房间、单一身影、寂静
   - 中（有趣的）：鱼群中一条游错方向的鱼、没有通知的手机、地铁车厢之间的间隙
   - 远（抽象的）：质数、渐近曲线、凌晨三点的颜色
3. 展开中等距离的联想——它们足够具体以便可视化，又足够出人意料以便有趣
