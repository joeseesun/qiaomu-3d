# 网页查看器

`scripts/make_viewer.py` 把 GLB 变成单个 HTML 文件：GLB 以 base64 内嵌，双击用 `file://` 打开即可，不需要本地服务器；three.js 0.170 从 jsDelivr CDN 加载，所以打开时需要联网。

```bash
python3 <skill>/scripts/make_viewer.py model.glb -o index.html \
  --title "纸飞机" --subtitle "一句话说明" --obs obs.json --unit mm \
  --theme night|paper|studio --motion float|spin|none
```

- `--obs`：`forma3d.sh eval --json` 的输出，用来在左下角显示零件数、三角面数、尺寸、水密结果和耗时；不传则不显示该面板。
- 页面功能：拖动旋转、滚轮缩放、右键平移；按钮有自动旋转、线框、重置视角、保存截图（PNG）、下载 GLB。尊重系统的 `prefers-reduced-motion` 设置。

## 主题怎么选

三套主题都用纸飞机实测截图对比过：

| 主题 | 适合 | 说明 |
|---|---|---|
| `night`（默认） | 白色、浅色、金属件 | 深蓝背景加网格地面，主体和背景对比最强 |
| `paper` | 深色、彩色模型；文艺类、手作类内容 | 米色背景配宋体标题；白色模型在这套主题上对比偏弱 |
| `studio` | 产品图、中性展示 | 浅灰渐变背景，无衬线字体 |

## 交付前截图检查

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new \
  --use-angle=swiftshader --enable-unsafe-swiftshader --hide-scrollbars \
  --window-size=1440,900 --virtual-time-budget=8000 --screenshot=shot.png "file://$PWD/index.html"
```

移动端不要直接用 `--window-size=390,844`：无头 Chrome 有最小窗口宽度，布局视口会比 390 宽，截图只是被裁掉一块。正确做法是建一个外壳页 `<iframe src="file:///abs/index.html" style="width:390px;height:844px;border:0">`，加上 `--allow-file-access-from-files` 参数去截这个外壳页。

要实际看截图：模型要在画面中可见、居中，标题不能压住模型，阴影不能有条纹。Linux 上把命令换成 `google-chrome` 或 `chromium`。
