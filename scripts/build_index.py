#!/usr/bin/env python3
"""根据 plugins/*/plugin.json 生成 index.json（插件市场直接读取）。--check 只比较不写回。"""
import datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, "plugins")
INDEX = os.path.join(ROOT, "index.json")
SKIP_NAMES = {".git", "node_modules", ".DS_Store"}

def walk_files(base, rel=""):
    out = []
    for n in sorted(os.listdir(os.path.join(base, rel))):
        if n in SKIP_NAMES: continue
        r = os.path.join(rel, n).replace("\\", "/")
        p = os.path.join(base, r)
        if os.path.isdir(p): out += walk_files(base, r)
        else: out.append(r)
    return out

def build():
    plugins = []
    for d in sorted(os.listdir(PLUGINS)):
        pdir = os.path.join(PLUGINS, d)
        mf = os.path.join(pdir, "plugin.json")
        if not os.path.isfile(mf): continue
        m = json.load(open(mf, encoding="utf-8"))
        files = walk_files(pdir)
        plugins.append({
            "id": m.get("id", d),
            "name": m.get("name", d),
            "title": m.get("title", d),
            "version": m.get("version", "0.0.0"),
            "description": m.get("description", {"zh": "", "en": ""}),
            "metadata": {
                "category": m.get("category", "other"),
                "runtime": m.get("runtime", "node"),
                "author": m.get("author", ""),
                "license": m.get("license", "MIT"),
            },
            "homepage": m.get("homepage", ""),
            "path": "plugins/" + d,
            "entry": m.get("entry", "index.js"),
            "apis": m.get("apis", []),
            "tools": m.get("tools", []),
            "commands": m.get("commands", []),
            "files": files,
            "versions": [{"version": m.get("version", "0.0.0")}],
        })
    return {
        "schema": 1,
        "updated": datetime.date.today().isoformat(),
        "plugins": sorted(plugins, key=lambda p: p["id"]),
    }

def main():
    check = "--check" in sys.argv
    data = build()
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if check:
        if not os.path.isfile(INDEX):
            print("index.json 不存在"); return 1
        old = json.load(open(INDEX, encoding="utf-8"))
        old["updated"] = data["updated"]
        if old != data:
            print("index.json 不是最新的，请运行 python3 scripts/build_index.py"); return 1
        print("index.json 已是最新")
        return 0
    open(INDEX, "w", encoding="utf-8").write(text)
    print("生成 index.json：%d 个插件" % len(data["plugins"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
