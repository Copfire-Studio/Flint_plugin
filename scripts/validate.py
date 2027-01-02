#!/usr/bin/env python3
"""校验 plugins/ 下所有插件清单与目录一致性，CI 和本地提交前运行。"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGINS = os.path.join(ROOT, "plugins")
SEMVER = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?$")
ID_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{1,63}$")
ALLOWED_APIS = {
    "ctx.tools.register", "ctx.command", "ctx.on", "ctx.once", "ctx.emit",
    "ctx.service", "ctx.provide", "ctx.get", "ctx.plugin",
    "ctx.effect", "ctx.dispose", "ctx.inject", "ctx.using", "ctx.scope", "ctx.isolate",
    "ctx.logger", "ctx.config", "ctx.set", "ctx.prompt", "ctx.storage", "ctx.timer",
    "ctx.ui.settings", "ctx.ui.messageActions",
}
UNSUPPORTED_APIS = {"ctx.slots", "ctx.client", "ctx.render"}  # 界面类，Flint Android 端不支持
REQUIRED = ["id", "name", "title", "version", "description", "category", "entry", "apis"]
CATEGORIES = {"tool", "automation", "qq", "data", "integration", "other"}

def main():
    errors, ids, names = [], {}, {}
    if not os.path.isdir(PLUGINS):
        print("plugins/ 不存在"); return 1
    for d in sorted(os.listdir(PLUGINS)):
        pdir = os.path.join(PLUGINS, d)
        if not os.path.isdir(pdir): continue
        mf = os.path.join(pdir, "plugin.json")
        if not os.path.isfile(mf):
            errors.append("%s: 缺少 plugin.json" % d); continue
        try:
            m = json.load(open(mf, encoding="utf-8"))
        except Exception as e:
            errors.append("%s: plugin.json 解析失败: %s" % (d, e)); continue
        for k in REQUIRED:
            if k not in m or m[k] in (None, "", []):
                errors.append("%s: 缺少字段 %s" % (d, k))
        pid, name = m.get("id", ""), m.get("name", "")
        if pid and not ID_RE.match(pid): errors.append("%s: id 不合法" % d)
        if not name: errors.append("%s: name 为空" % d)
        if pid in ids: errors.append("%s: id 重复（已用于 %s）" % (d, ids[pid]))
        if name in names: errors.append("%s: name 重复（已用于 %s）" % (d, names[name]))
        ids[pid] = d; names[name] = d
        if m.get("version") and not SEMVER.match(str(m["version"])):
            errors.append("%s: version 不是 semver" % d)
        if m.get("category") not in CATEGORIES:
            errors.append("%s: category 非法: %s" % (d, m.get("category")))
        if m.get("runtime", "node") != "node":
            errors.append("%s: runtime 只支持 node" % d)
        desc = m.get("description") or {}
        if not (isinstance(desc, dict) and desc.get("zh") and desc.get("en")):
            errors.append("%s: description 需要同时有 zh 和 en" % d)
        entry = m.get("entry", "index.js")
        if not os.path.isfile(os.path.join(pdir, entry)):
            errors.append("%s: 入口文件不存在: %s" % (d, entry))
        for api in m.get("apis", []):
            if api in UNSUPPORTED_APIS: errors.append("%s: 用了不支持的界面 API: %s" % (d, api))
            elif api not in ALLOWED_APIS: errors.append("%s: 未知 API: %s" % (d, api))
        home = m.get("homepage", "")
        if home and ("/tree/main/plugins/" + d) not in home:
            errors.append("%s: homepage 应指向本仓库对应插件目录" % d)
    if errors:
        print("校验失败：")
        for e in errors: print(" -", e)
        return 1
    print("校验通过：%d 个插件" % len(ids))
    return 0

if __name__ == "__main__":
    sys.exit(main())
