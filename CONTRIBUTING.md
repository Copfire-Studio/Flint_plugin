# 贡献插件

1. 新建 `plugins/<目录>/plugin.json`（字段见 [README](README.md#插件清单-pluginjson)），实现 `apply(ctx)` 写进入口文件
2. 只使用 README「API」章节列出的扩展点，写进 `plugin.json` 的 `apis`
3. 不需要界面类 API（`ctx.slots` / `ctx.client` / `ctx.render`），也不要依赖 Electron/原生 addon
4. 运行 `python3 scripts/validate.py` 与 `python3 scripts/build_index.py`
5. 提 PR，CI 通过后合并即上架

插件名、id 全局唯一；描述必须同时提供 `zh` 和 `en`；`homepage` 指向本仓库对应目录。
