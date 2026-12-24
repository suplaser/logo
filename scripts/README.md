# 构建和验证

从仓库根目录执行以下命令。建议使用 Python 3.13、Node.js 24 和独立的 Python 环境。依赖由根目录 requirements.txt 和 package.json 指定。

```sh
python -m pip install -r requirements.txt
npm install
python scripts/build.py
python tests/rebuild.py
```

`build.py` 从 [母版](../source/) 生成标志并运行检查。字体生成使用 FontTools 和 Brotli，PNG、网站图标及预览图使用 Sharp。构建不依赖外部图片、中文系统字体、浏览器或第三方在线转换服务。

1. `vectors.py` 与 `pathdata.py` 组合 SVG、导出文字和加工路径、计算绘图参数。
   `guide.py` 用这些参数生成首页图例、尺寸和绘制说明。
2. `fonts.py` 用同一套路径生成 TTF、WOFF、WOFF2、嵌入式 CSS 和独立预览页。
3. `render.cjs` 输出 PNG、ICO 和预览图。
4. `build.py` 更新资源索引、文件校验值、网站缓存参数、离线导出资源及两个 ZIP 包。
5. `tests/check.py` 、`tests/site.cjs` 与 `tests/parameters.py` 校验字形、字体、资源、下载地址和交互状态。

保留 `assets` 下的两个离线选用 HTML 页面、`webfont/README.md` 及站点 JS 和 CSS。首页与字体页的模板在 `source` 下。用 `python tests/rebuild.py` 在隔离的临时目录验证全量生成，避免遗漏隐式依赖。比较结果以同一套运行时和依赖为准，跨平台的压缩器可能产生不同字节。

[自动发布](../.github/workflows/brand.yml) 会核对导出清单的 SHA-256，保证在线文件与仓库导出程序使用的校验值相符。改动母版时请一并提交重建结果。若校验失败，检查母版、依赖版本与构建差异。
