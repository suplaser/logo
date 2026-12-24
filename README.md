# 超强伟业 · 品牌资源库

[![超强伟业标准横版标志](./assets/01-标准横版/SVG/超强伟业-标准横版-标准蓝橙.svg)](https://suplaser.github.io/logo/)

[浏览标志](https://suplaser.github.io/logo/) · [头像与图标](https://suplaser.github.io/logo/#icons) · [网页字体](https://suplaser.github.io/logo/#fonts) · [绘制方法](https://suplaser.github.io/logo/#drawing) · [Skill 用法](https://suplaser.github.io/logo/#skill)

品牌标志默认使用蓝橙原色。选好组合、配色和格式后，可下载单个文件。切换到「Skill 用法」可复制对应的项目接入指令。

## 生成品牌资源

修改 [母版](./source/) 后运行 [生成程序](./scripts/)。Python 和 Node.js 版本、构建流程和输入说明见 [构建文档](./scripts/README.md)。

```sh
python -m pip install -r requirements.txt
npm install
python scripts/build.py
python tests/rebuild.py
```

构建包含 [自动检查](./tests/)。发布前检查差异，连同生成文件一起提交。仅浏览网站、使用已生成的资源或执行单文件导出无需安装构建依赖。

## 绘制方法

[绘图说明与尺寸换算](https://suplaser.github.io/logo/#drawing) 以 1920 × 544 的蓝橙标准横版为基准。圆心为 (256, 256)，外半径为 256，内半径为 128。保留 300° 圆弧，在 30° 至 90° 的开口中排列六束半径 288 的扇形光线。每束张角 5°，中线从 35° 起依次增加 10°。

[绘图参数 JSON](./drawing/parameters.json) 含标准横版的圆环和光束路径、各字形坐标与间距、9 种版式的尺寸以及标准横版的 9 套配色。

## 下载和选用

| 场景 | 资源 |
| --- | --- |
| 网站页眉、封面、设备铭牌 | [标志套装](https://suplaser.github.io/logo/downloads/超强伟业-标志套装.zip) 含标准横版、上下组合、中文横版、中文竖排和独立图标，每种提供 9 款配色的 SVG 和 PNG |
| 只需要文字 | [中文、拼音和双行文字](./assets/07-独立文字/) 提供标准蓝、黑色和白色 SVG |
| CAD 和激光打标 | [加工轮廓](./assets/08-加工轮廓/) 含 8 个黑色闭合路径文件，导入后核对实际尺寸与内孔 |
| 社交头像、浏览器、移动端主屏幕 | [头像与网站图标](./assets/06-头像与网站/) 有 6 套配色，圆环与画布同心，已包含在标志套装中 |
| 网页组件、导航栏、品牌文字 | [CQWY Brand 字体包](https://suplaser.github.io/logo/downloads/cqwy-webfont.zip) 含 WOFF2、WOFF、TTF、CSS 及示例页 |

网页选择 PNG 后可自定义宽度或高度，最长边 8192 像素，总像素不超过 1600 万。点击配色旁的「复制色值」可复制 HEX 或 RGB。

保留标志原始比例。深色背景可选白橙或纯白，单色印刷可选黑色，节庆场景可选红金。

## 网页字体

将 [cqwy-inline.css](./webfont/cqwy-inline.css) 保存到项目的 webfont 目录，按页面位置调整引用路径。组合标志通过字号控制高度。

```html
<link rel="stylesheet" href="./webfont/cqwy-inline.css">
<span class="cqwy-logo" role="img" aria-label="超强伟业" style="font-size:48px"></span>
```

[更多字形与配色](./webfont/README.md) · [字体演示](https://suplaser.github.io/logo/webfont/)

## 在项目中使用 Skill

在 Codex 中发送下面的安装指令。

```text
$skill-installer 请从 https://github.com/suplaser/logo/tree/main/skills/suplaser-logo 安装 suplaser-logo
```

安装后可直接描述所需的品牌资源。

```text
$suplaser-logo 在页眉接入蓝橙原色横版，保持 40px 高度，并为网站配置 SVG 和 ICO 图标。
```

也可以在仓库根目录用 Python 3 离线导出。脚本只使用标准库，校验文件内容并保留不同内容的同名文件。

```sh
python3 skills/suplaser-logo/scripts/export.py --list 标准横版
python3 skills/suplaser-logo/scripts/export.py logo.svg favicon.svg cqwy-inline.css --out public/brand
```

[查看 Skill 说明](./skills/suplaser-logo/SKILL.md)

## 本地预览

在仓库根目录运行 `python3 -m http.server 8080` 后访问 [本地首页](http://localhost:8080/)。

## 自动发布

[构建与发布记录](https://github.com/suplaser/logo/actions/workflows/brand.yml) · [工作流配置](./.github/workflows/brand.yml)

提交到 main 或发起面向 main 的拉取请求时，GitHub Actions 会从母版重新生成、执行回归测试、在空目录复建并核对导出清单。拉取请求只做检查。只有 main 当前提交通过检查后才会发布到 GitHub Pages。公开站点包含页面、绘图数据、品牌资源、字体及下载包。母版、脚本和测试留在仓库中。

如需重新发布，在上方工作流页面选择 Run workflow，并选中 main。仓库的 Settings → Pages → Source 应保持为 GitHub Actions。

© 2026 超强伟业 版权所有
