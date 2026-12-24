---
name: suplaser-logo
description: 在网站、应用、社交头像、文档和铭牌中选取、导出并接入超强伟业（Suplaser / CQWY）标志、favicon 和 CQWY Brand 网页字体。用户要求使用该品牌、切换标志布局、深浅背景或节日配色时使用。
---

# 超强伟业品牌标志

先检查目标项目的资源目录、构建方式、页面背景和现有图标配置。尊重指定布局、配色和输出格式。默认使用蓝橙原色标准横版，保留原始轮廓、渐变、字距和宽高比。

## 选用并导出

以本文件所在目录为技能根目录。从目标项目执行下面的命令，把 SKILL_DIR 换为技能根目录的实际路径，按项目调整目标目录。只导出需要的文件。

```sh
python3 "SKILL_DIR/scripts/export.py" --list 标准横版
python3 "SKILL_DIR/scripts/export.py" logo.svg favicon.svg --out public/brand
python3 "SKILL_DIR/scripts/export.py" stack-red.svg avatar.png --out public/brand
```

- 通过 `--list` 按中文、文件名或格式搜索。横版、上下组合、中文横版、中文竖排、独立图标分别用 `logo`、`stack`、`short`、`column`、`mark`。优先用 SVG，文档或只收位图的系统用 PNG。
- 标志文件默认蓝橙。深底选 `-inverse` 白橙或 `-white` 纯白，单色选 `-blue` 或 `-black`。明确需要节庆时，选 `-red` 红金、`-gold` 透明金标或 `-red-bg` 红底金标，平涂用 `-flat`。
- 独立文字使用 `chinese.svg`、`pinyin.svg` 或 `wordmark.svg`，也可加 `-black` 或 `-white`。为 CAD 和打标软件导出时可用 `logo-cad.svg`、`chinese-cad.svg` 等黑色闭合路径文件，导入后确认实际单位、尺寸和内孔。
- 头像用 `avatar.png`（白底）或 `avatar-transparent.png`，保持正方形与圆环居中。网站用 `favicon.svg`，按需搭配 `favicon.ico`、`apple-touch-icon.png`、`favicon-192.png` 和 `favicon-512.png`。用 `--list 头像与网站` 查其他配色。
- 脚本仅依赖 Python 3 标准库。优先使用随附的 `assets/logo.svg`、`assets/favicon.svg`、`assets/cqwy-inline.css` 和同仓库文件，其他文件从 https://suplaser.github.io/logo/ 取回。脚本校验 SHA-256，跳过相同文件，拒绝覆盖不同内容。离线时可传 `--source` 指向完整的 suplaser/logo 仓库根目录。无 Python 时按 `assets/catalog.json` 中的相对路径取文件并核对哈希。取不到时说明缺少哪个文件，不自行重画。

## 接入与检查

- 按项目实际资源路径引用本地文件。保留子路径部署前缀，检查框架是否自动生成图标链接。图片只设一边尺寸，另一边自适应。品牌图片使用 `alt="超强伟业"`，重复装饰图使用空 alt。
- 网页字体优先导出 `cqwy-inline.css`，内含 WOFF2。若内容安全策略限制 data 字体，改为同时导出 `cqwy.css`、`cqwy-brand.woff2`、`cqwy-brand.woff` 和 `cqwy-brand.ttf`，放在同一目录并只引用外置 CSS。
- 用 `font-size` 设组合高度。组合类为 `cqwy-logo`、`cqwy-stack`、`cqwy-short`、`cqwy-column`、`cqwy-mark`、`cqwy-wordmark`。追加 `cqwy-inverse`、`cqwy-flat`、`cqwy-mono`（配合 color）、`cqwy-red` 或 `cqwy-gold` 可切换配色。`cqwy-text` 只供“超强伟业”和“CHAO QIANG WEI YE”品牌文字使用。

```html
<link rel="stylesheet" href="./brand/cqwy-inline.css">
<span class="cqwy-logo" role="img" aria-label="超强伟业" style="font-size:48px"></span>
```

检查资源能否加载、移动端是否截断、背景对比度与圆形裁切效果。有可运行的项目时执行相关构建或预览，交付时说明所用文件、配色及验证结果。
