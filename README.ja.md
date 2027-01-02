# Flint_plugin

[English](README.md) | [中文](README.zh.md) | 日本語

> **Copfire Studio · 2 プラットフォームでホスティング**：Flint_plugin（GitHub）· [Gitee](https://gitee.com/Copfire-Studio/Flint_plugin)。本体 Flint-agent：[GitHub](https://github.com/Copfire-Studio/Flint-agent) · [Gitee](https://gitee.com/Copfire-Studio/Flint-agent)。


**Flint 公式プラグインエコシステムリポジトリ**（PolyForm Noncommercial 1.0.0）。プラグイン仕様、マーケットインデックス `index.json`、公式サンプルプラグインを管理します。Flint アプリのプラグインマーケットはこのリポジトリの [`index.json`](index.json) を読み、リポジトリからファイルを取得してインストールします。

- マーケットインデックス: `https://raw.githubusercontent.com/Copfire-Studio/Flint_plugin/main/index.json`
- 実行環境: Linux rootfs（Alpine + proot）内の **Node.js**（端末で `apk add nodejs npm` が必要）
- ドキュメントは英語・中国語・日本語で提供

---

## 構成

```
Flint_plugin/
├── index.json                  # マーケットインデックス（build_index.py が生成、手編集不可）
├── plugins/<dir>/              # 1 プラグイン = 1 ディレクトリ
│   ├── plugin.json             # マニフェスト（必須）
│   ├── index.js                # エントリ
│   └── package.json            # 任意：npm 依存 / ESM / main
├── schema/plugin.schema.json   # plugin.json の JSON Schema
├── schema/index.schema.json    # index.json の JSON Schema
├── scripts/validate.py         # 全プラグイン検証（CI 自動実行）
├── scripts/build_index.py      # index.json 生成（--check で CI 検証）
├── .github/workflows/ci.yml
├── CONTRIBUTING.md
└── LICENSE
```

## マニフェスト `plugin.json`

必須: `id`、`name`、`title`、`version`、`description`（`zh` / `en` / `ja` の三言語が必要）、`category`（`tool`/`automation`/`qq`/`data`/`integration`/`other`）、`entry`、`apis`。
任意: `runtime`（`node` のみ）、`author`、`license`、`homepage`（本リポジトリの対応ディレクトリを指定）、`tools`、`commands`、`config`。

## エントリ

`apply(ctx)` をエクスポート（ESM / CommonJS）：

```js
export function apply(ctx) {
  ctx.tools.register({
    name: "hello",
    description: "挨拶する",
    parameters: { type: "object", properties: { name: { type: "string" } } },
    execute: async (args) => "こんにちは、" + ((args && args.name) || "世界") + "！"
  });
  ctx.command("hello", "挨拶：/hello 名前", async ({ text }) => "こんにちは、" + (text || "世界") + "！");
}
```

## API（Flint Plugin API v1）

- 機能登録: `ctx.tools.register({name, description, parameters, execute})`、`ctx.command(name, desc, fn({text,args}))`、`ctx.prompt(text | () => string)`（システムプロンプト断片）、`ctx.storage`（`get/set/delete/keys`、`/root/.flint/data/<plugin>/storage.json` に保存）
- サービスと組み合わせ: `ctx.service(name, impl)` / `ctx.provide`、`ctx.get(name)`、`ctx.plugin(fn | {apply} | モジュール名, config)`、`ctx.effect(fn)`、`ctx.dispose(fn)`
- イベント: `ctx.on(event, fn)` / `ctx.once`、`ctx.emit`；アプリイベント: `turn/start`、`tool/call`、`tool/result`、`message`
- UI 拡張ポイント：`ctx.ui.settings(...)` で「設定 → プラグイン設定」に設定ページを追加、`ctx.ui.messageActions.register(...)` でメッセージ長押しメニューに項目を追加
- ランタイム: `ctx.logger`、`ctx.config` / `ctx.set`、`ctx.timer`、`ctx.inject/using/scope/isolate`（互換の空実装）
- 実際の Node API・npm パッケージ・ESM・CommonJS が利用可能（依存は `package.json` に記述）
- 非対応：UI 拡張（`ctx.slots` / `ctx.client` / `ctx.render`、検証でエラー）、Electron/デスクトップ API、ネイティブ addon（`.node`、node-gyp）

## プラグインの公開手順

1. このリポジトリを fork し `plugins/<dir>/plugin.json` とエントリ（任意で `package.json`）を追加
2. `python3 scripts/validate.py` と `python3 scripts/build_index.py` を実行
3. `index.json` を含めて PR → CI 検証 → マージ後に Flint プラグインマーケットへ反映

## ライセンス

[PolyForm Noncommercial 1.0.0](LICENSE) © 2026 Copfire Studio
