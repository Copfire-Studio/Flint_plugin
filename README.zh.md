# Flint_plugin

[English](README.md) | 中文 | [日本語](README.ja.md)

> **Copfire Studio 工作室 · 双平台托管**：本仓库为 Flint_plugin，GitHub（当前）· [Gitee](https://gitee.com/Copfire-Studio/Flint_plugin)。主项目 Flint-agent：[GitHub](https://github.com/Copfire-Studio/Flint-agent) · [Gitee](https://gitee.com/Copfire-Studio/Flint-agent)。


**Flint 官方插件生态仓库**（MIT）。这里放 Flint 插件规范、插件市场索引 `index.json` 和官方示例插件；Flint 应用里的插件市场直接读取本仓库的 [`index.json`](index.json)，并按索引从本仓库拉取插件文件。

- 插件市场索引：`https://raw.githubusercontent.com/Copfire-Studio/Flint_plugin/main/index.json`
- 插件运行环境：Linux rootfs（Alpine + proot）里的 **Node.js**（需在终端 `apk add nodejs npm`）
- 许可证：MIT

---

## 仓库结构

```
Flint_plugin/
├── index.json                  # 插件市场索引（由 scripts/build_index.py 生成，勿手改）
├── plugins/                    # 所有插件，一个插件一个目录
│   └── hello-world/
│       ├── plugin.json         # 插件清单（必填）
│       ├── index.js            # 入口代码（entry）
│       └── package.json        # 可选：声明 npm 依赖 / ESM / main
├── schema/
│   ├── plugin.schema.json      # plugin.json 的 JSON Schema
│   └── index.schema.json       # index.json 的 JSON Schema
├── scripts/
│   ├── validate.py             # 校验所有插件（CI 自动跑）
│   └── build_index.py          # 从 plugins/ 重新生成 index.json
├── .github/workflows/ci.yml    # push/PR 自动校验 + 索引一致性检查
├── CONTRIBUTING.md
└── LICENSE
```

## 插件清单 `plugin.json`

```json
{
  "id": "flint-plugin-hello",
  "name": "@flint-plugin/hello",
  "title": "Hello World",
  "version": "0.1.0",
  "description": { "zh": "中文一句话", "en": "One-line English" },
  "category": "tool",
  "runtime": "node",
  "entry": "index.js",
  "author": "Copfire Studio",
  "license": "MIT",
  "homepage": "https://github.com/Copfire-Studio/Flint_plugin/tree/main/plugins/hello-world",
  "apis": ["ctx.tools.register", "ctx.command"],
  "tools": ["hello"],
  "commands": ["hello"],
  "config": { "defaultName": "世界" }
}
```

字段说明：

| 字段 | 必填 | 说明 |
|---|---|---|
| `id` | ✅ | 全局唯一，小写字母/数字/`. _ -`，2~64 字符 |
| `name` | ✅ | 包名（`@scope/name` 或 `name`），唯一，市场与安装目录使用 |
| `title` | ✅ | 显示名 |
| `version` | ✅ | semver，如 `0.1.0` |
| `description` | ✅ | 必须同时有 `zh` 和 `en` |
| `category` | ✅ | `tool` / `automation` / `qq` / `data` / `integration` / `other` |
| `runtime` |  | 目前只支持 `node`（默认） |
| `entry` | ✅ | 入口 JS（相对插件目录），默认 `index.js` |
| `apis` | ✅ | 用到的扩展点（见下表），校验脚本会对照白名单；出现界面类 API 会报错 |
| `tools` / `commands` |  | 注册的工具名 / 命令名（文档与市场展示用） |
| `config` |  | 默认配置，运行时通过 `ctx.config` 读取 |
| `author` / `license` / `homepage` |  | 作者、许可证、主页（应指向本仓库对应插件目录） |

## 插件入口

`index.js` 导出一个 `apply(ctx)`（ESM / CommonJS 均可）：

```js
export function apply(ctx) {
  ctx.tools.register({
    name: "hello",
    description: "打个招呼",
    parameters: { type: "object", properties: { name: { type: "string" } } },
    execute: async (args) => "你好，" + ((args && args.name) || "世界") + "！"
  });
  ctx.command("hello", "打个招呼：/hello 名字", async ({ text }) => "你好，" + (text || "世界") + "！");
}
```

也可以 `module.exports = { apply }`、`module.exports = function (ctx) {}` 或默认导出。

## API（Flint Plugin API v1）

`ctx` 上开放的扩展点如下（`apis` 白名单同此表）：

### 能力注册
| API | 说明 |
|---|---|
| `ctx.tools.register(tool)` | 注册工具。`tool = { name, description, parameters(JSON Schema), execute(args) }`，`execute` 可 async，返回字符串或可 JSON 化的对象 |
| `ctx.command(name, desc, fn)` | 注册 `/命令`，应用内或 QQ 机器人开启指令开关后可用；`fn({ text, args })` 支持 async，返回要显示的文本 |
| `ctx.prompt(text)` | 追加系统提示词片段，可传字符串或 `() => string`，会拼进模型与 QQ 机器人的系统提示（`ctx.prompt` 可多次调用，`null/""` 忽略） |
| `ctx.storage` | 插件私有持久化键值存储：`await ctx.storage.get(key, def)` / `set(key, value)` / `delete(key)` / `keys()`，保存在 rootfs 的 `/root/.flint/data/<插件>/storage.json` |

### 服务与组合
| API | 说明 |
|---|---|
| `ctx.service(name, impl)` / `ctx.provide(name, impl)` | 注册同进程服务，插件之间共享（卸载时自动撤销） |
| `ctx.get(name)` | 获取服务 |
| `ctx.plugin(plugin, config)` | 加载子插件：函数、`{ apply(ctx, config) }` 对象，或相对插件目录的模块名；共享当前插件 id 的工具/命令归属 |
| `ctx.effect(fn)` / `ctx.dispose(fn)` | 注册清理函数（`fn` 返回值是函数时也会登记），插件卸载时统一执行 |

### 事件
| API | 说明 |
|---|---|
| `ctx.on(event, fn)` / `ctx.once(event, fn)` | 订阅事件，返回取消函数 |
| `ctx.emit(event, ...args)` | 在插件之间广播（仅插件内部） |

应用会向插件广播的事件：

| 事件 | payload |
|---|---|
| `turn/start` | `{ sessionId, text }` 一轮开始 |
| `tool/call` | `{ name, args }` 调用工具前 |
| `tool/result` | `{ name, result }` 工具返回后 |
| `message` | `{ role, content }` 新消息写入对话 |

### 界面扩展
| API | 说明 |
|---|---|
| `ctx.ui.settings(page)` | 向「设置 → 插件设置」添加插件设置页：`{ id, title, description, items }`，`items` 支持 `switch / text / number / select(options) / button`，值存 `ctx.storage`，修改触发 `settings/change` 事件 |
| `ctx.ui.messageActions.register(def)` | 向聊天消息长按菜单添加操作项：`{ id, title, run(args) }`，`run` 可 async，返回文本会提示给用户 |

### 运行环境
| API | 说明 |
|---|---|
| `ctx.logger` | `logger.info / warn / error / debug` |
| `ctx.config` / `ctx.set(key, val)` | 插件配置（来自 `plugin.json` 的 `config` 与 `package.json` 的 `flint` 字段） |
| `ctx.timer` | `setTimeout / setInterval / clearTimeout / clearInterval` |
| `ctx.inject / ctx.using / ctx.scope / ctx.isolate` | 兼容入口，直接返回当前 `ctx`，插件不会因此崩溃 |

除扩展点外，插件运行在**真实 Node.js**里，可直接使用 `require/import`、npm 依赖、`fs`、`path`、`http/https`、`fetch`、`child_process`、`crypto` 等完整 Node API（`package.json` 里声明依赖即可）。

### 不支持的扩展点
- `ctx.slots` / `ctx.client` / `ctx.render`：界面类（React 前端）扩展点，Flint Android 端没有对应 UI 树，已从白名单剔除；`validate.py` 会直接报错
- Electron / 桌面系统 API / 原生 addon（`.node`、node-gyp）无法在 Android 上运行
- 插件内如保留 `slots/client/render` 空入口，也只是无害占位，不会渲染任何界面

## 发布插件流程

1. Fork 本仓库，在 `plugins/<你的插件目录>/` 放 `plugin.json` + 入口代码（+ 可选 `package.json`）
2. 本地跑：
   ```bash
   python3 scripts/validate.py
   python3 scripts/build_index.py
   ```
3. 提交 PR（`index.json` 一起提交），CI 会自动校验
4. 合并后 `index.json` 生效，Flint 插件市场即可搜索/安装

## 本地校验

```bash
python3 scripts/validate.py        # 校验插件清单/目录/API 白名单
python3 scripts/build_index.py     # 重新生成 index.json
python3 scripts/build_index.py --check  # 只检查是否最新（CI 用）
```

## 许可证

[MIT](LICENSE) © 2026 Copfire Studio
