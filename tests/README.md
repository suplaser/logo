# 品牌资源回归检查

- `python tests/check.py` 校验已发布的资源，不重新生成文件。
- `node tests/site.cjs` 检查不同版式、格式和颜色对应的下载文件、配色及选择记忆。
- `python tests/rebuild.py` 只复制母版、生成程序、测试和手写页面到临时目录，重新构建并逐字节比较结果。请先运行 [构建](../scripts/)。
- `outlines.json` 记录经确认的四种含文字版式的字形摘要。更新方法见 [母版说明](../source/)。
