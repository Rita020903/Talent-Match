# Browser demo

The root page loads the application UI. A dedicated worker downloads Pyodide 0.27.7 and its SQLite package from jsDelivr. The worker runs the same Python request handlers against a fresh in-memory filesystem. Reloading discards changes. Export results first.

## Publish

For GitHub Pages, select the `main` branch and `/ (root)`. Keep `.nojekyll` so Python package files are served. Run `python3 demo/build.py` in the repository root to regenerate `index.html` after changing the application HTML, adapters or Python file list.

For another static host or for local testing, build a standalone directory.

```sh
python3 demo/build.py --out dist
python3 -m http.server 8080 --bind 127.0.0.1 --directory dist
```

Open [the demo](http://127.0.0.1:8080/). Use `?lang=zh` for Chinese. The first visit needs internet access for the runtime. Host the static files over HTTPS in production. Only put public, fictional examples in the bundle.

## 中文说明

在仓库根目录运行 `python3 demo/build.py` 更新入口。GitHub Pages 选择 `main` 分支根目录。也可以运行上方命令，将 `dist` 发布到静态网站。首次访问会联网加载 Python 和 SQLite。示例在浏览器内运行，刷新后重置，请提前导出需要保留的内容。
