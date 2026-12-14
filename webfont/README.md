# CQWY Brand 网页字体

根据超强伟业 V3 矢量轮廓制作。可显示「超强伟业」、大写拼音「CHAO QIANG WEI YE」、空格和 6 种组合标志。字体包含品牌用字子集。正文请继续使用常规字体。

## 快速使用

将 cqwy.css 和三个字体文件放在同一目录，按网页实际路径引入。示例页 index.html 可直接查看组合、颜色和字号。

```html
<link rel="stylesheet" href="./cqwy.css">
<span class="cqwy-logo" role="img" aria-label="超强伟业" style="font-size:56px"></span>
```

只想复制一份样式文件时，可以改为引用 cqwy-inline.css。它已内嵌 WOFF2。两个样式文件选一个即可。项目若限制 data: 字体，使用外置的 cqwy.css 和字体文件。示例页用脚本切换选项，品牌标志本身不需要脚本。

## 直接输入

```html
<span class="cqwy-text" style="font-size:42px;color:#144B90">超强伟业</span>
<span class="cqwy-text" style="font-size:14px;color:#144B90">CHAO QIANG WEI YE</span>
```

用上面这种方式可以选取真实文字。两行需要保持固定字距和比例时，使用 cqwy-wordmark。必要时可以在业务页面的备选字体列表里加入合适的正文字体。字库内的拼音字母为 A C E G H I N O Q W Y。

## 组合字形

| 用途 | CSS 类名 | 单色码位 | 原生彩色码位 |
|---|---|---|---|
| 独立图标 | cqwy-mark | U+E001 | U+E101 |
| 标准横版 | cqwy-logo | U+E002 | U+E102 |
| 中文横版 | cqwy-short | U+E003 | U+E103 |
| 上下组合 | cqwy-stack | U+E004 | U+E104 |
| 中文竖排 | cqwy-column | U+E005 | U+E105 |
| 中文与拼音 | cqwy-wordmark | U+E006 | U+E106 |

组合类用 font-size 控制标志画布的高度，宽度按比例计算。独立图标使用居中版本。标志作为唯一内容时添加 role="img" 和 aria-label，旁边已有相同标题时用 aria-hidden="true" 避免重复朗读。

## 配色

默认使用蓝橙渐变。给组合标志追加任一配色类即可切换。

| 类名 | 处理方式 |
|---|---|
| cqwy-flat | 蓝橙平涂 |
| cqwy-mono | 继承 color 属性 |
| cqwy-inverse | 深色背景使用的白橙版 |
| cqwy-red | 浅底节日红金版 |
| cqwy-gold | 红底或深底上使用的金色版 |

```html
<span class="cqwy-mark cqwy-mono" aria-hidden="true" style="font-size:32px;color:#144B90"></span>
<span class="cqwy-logo cqwy-red" role="img" aria-label="超强伟业" style="font-size:56px"></span>
<div style="background:#D70C18;padding:24px">
  <span class="cqwy-logo cqwy-gold" role="img" aria-label="超强伟业" style="font-size:56px"></span>
</div>
```

## 只使用一个字符

引入字体后，以下字符分别显示单色横版和原生蓝橙平涂横版。彩色字符依赖 COLR v0 / CPAL，字体还保留了单色轮廓。渐变效果由 CSS 组合类绘制，与 SVG 的光泽可能略有差别。

```html
<span class="cqwy-text" role="img" aria-label="超强伟业" style="font-size:56px;color:#144B90">&#xE002;</span>
<span class="cqwy-text" role="img" aria-label="超强伟业" style="font-size:56px">&#xE102;</span>
```

单独使用字体文件时，声明下面的样式即可。类名方式请直接用随包 CSS。

```css
@font-face {
  font-family: "CQWY Brand";
  src: url("./cqwy-brand.woff2") format("woff2");
  font-weight: 400;
  font-style: normal;
  font-display: block;
}
.brand { font: 400 48px/1 "CQWY Brand", sans-serif; }
```

原始商标图形的权属沿用原素材。文件内仅包含基于所提供的标志轮廓制作的字形，未打包第三方完整字体。
