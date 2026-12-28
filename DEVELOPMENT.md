# 我爱学俄语 · 小程序开发规范

> **多文件 ZIP（V2）尚未发布。** 本仓库当前提供的四个示例仍是单文件 JSON（V1）。支持 V2 的新版宿主保留已审核的 V1 安装和存档。本文供开发和自测，市场暂未开放第三方自行上架。

- [用 Python 生成一个可翻面的单词卡包](#一分钟组装示例)
- [核对图标、清单和 ZIP 规格](#格式和容量)
- [接入 SDK 和权限](#运行与权限)
- [检查旧版兼容与安装验收](#兼容与验收)

## 一分钟组装示例

新建一个空目录，将下方完整代码保存为 UTF-8 的 `make_demo.py`，运行 `python make_demo.py`。只用 Python 3.8 及以上版本的标准库，无需下载图标、词表或宿主源码。脚本生成 `flip-card.zip`，回读校验文件内容并打印整包 SHA-256。同名文件已存在时会停止，避免覆盖。

**这是格式示例。** `flip-card` 未登记到市场，即使 ZIP 结构正确也不能在正式客户端导入。示例演示零权限挂载，点击俄语单词会显示中文，再点一次返回俄语。

```python
import base64, hashlib, json, zipfile
from pathlib import Path

manifest = {
    "format": 2, "id": "flip-card", "name": "翻面卡", "version": "1.0.0",
    "permissions": [], "icon": "icon.png",
    "scripts": ["main.js"], "styles": ["main.css"], "assets": ["assets/card.json"]
}
script = """
window.MiniAppHost.register('flip-card', {
  mount(el, {sdk}) {
    const card = sdk.assets.json('assets/card.json')
    const button = document.createElement('button')
    let front = true
    button.textContent = card.word
    button.addEventListener('click', () => {
      front = !front
      button.textContent = front ? card.word : card.cn
    })
    el.replaceChildren(button)
  },
  unmount(el) { el.replaceChildren() }
})
"""
style = """
#app { padding: 1rem }
button { width: 100%; min-height: 64px; font-size: 1.5rem; overflow-wrap: anywhere }
html[data-color-scheme="dark"] button { color: white; background: #1954a6 }
"""
icon = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAIAAAACAAQMAAAD58POIAAAABlBMVEUZVKb///8k"
    "k+NcAAAAO0lEQVR42mNgGAVDBTD/h4IPAyzwB91hAyUAd9qBUQEcAg9ADPaBFxha"
    "IVY/CARIdDpSRh0VGAVDBAAA9mVVEzUf57QAAAAASUVORK5CYII="
)
files = {
    "manifest.json": json.dumps(manifest, ensure_ascii=False).encode("utf-8"),
    "icon.png": icon,
    "main.js": script.encode("utf-8"),
    "main.css": style.encode("utf-8"),
    "assets/card.json": '{"word":"луна́","cn":"月亮"}'.encode("utf-8")
}
out = Path(manifest["id"] + ".zip")
with zipfile.ZipFile(out, "x", allowZip64=False) as z:
    for name, data in files.items():
        entry = zipfile.ZipInfo(name, (2020, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        z.writestr(entry, data, compress_type=zipfile.ZIP_STORED)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None and z.namelist() == list(files)
    assert all(z.read(k) == v for k, v in files.items())
print(out.name, hashlib.sha256(out.read_bytes()).hexdigest())
```

换自己的图标时，将 `icon = base64.b64decode(...)` 整段改成 `icon = Path("icon.png").read_bytes()`。修改 ID 时同步修改脚本里的注册 ID。添加第二个脚本时，在 `scripts` 中把依赖排在入口前面，并在 `files` 中添加对应文件。该脚本只做组装和回读，提交前还需逐项核对下表。

## 格式和容量

**必备图标为根目录的 `icon.png`，尺寸必须是 128 × 128 像素，静态 PNG，最大 64 KiB。** 主体居中，边缘留白，避免小字。宿主会缩小并裁圆角，建议在首页和小程序中心分别检查辨识度。

ZIP 根目录直接放 `manifest.json` 和 `icon.png`。清单是 UTF-8 JSON 对象，只含示例中的九个字段，无重复键。下列容量按实际字节计算，1 KiB 为 1,024 字节。

| 项目 | 要求 |
| --- | --- |
| 清单 | 至多 16 KiB。`format` 为数字 `2`，`icon` 为字符串 `"icon.png"`。`id`、`name`、`version` 为非空字符串，与审核记录一致。 |
| `permissions` | 字符串数组，申请项不重复，集合与审核记录一致。无需授权写 `[]`。 |
| `scripts` | 至少一个非空 `.js` 文件，位于根目录或 `scripts/` 下。按数组顺序执行经典脚本，在最后一个脚本注册入口。 |
| `styles` | 非空 `.css` 文件，位于根目录或 `styles/` 下。在脚本执行前按数组顺序载入。没有样式写 `[]`。所有 JS 和 CSS 合计至多 512 KiB。 |
| `assets` | 仅限 `assets/` 下的 `.png .webp .jpg .jpeg .gif .mp3 .wav .ogg .woff2 .json .txt`。扩展名小写且内容格式匹配。无素材写 `[]`。 |
| 文件清单 | 清单、图标及三个文件数组覆盖全部文件。每个文件只出现一次，不放额外说明、源映射或系统隐藏文件。文本使用 UTF-8，无空字符。 |
| 路径 | 相对路径，含分隔符 `/` 最长 120 个 ASCII 字符。每段匹配 `[A-Za-z0-9_-][A-Za-z0-9_.-]*`，不可用空段、尾点、连续两点、反斜杠或仅大小写不同的重名。文件名不可兼作目录。 |
| 容量 | 整个 `<id>.zip` 含文件头和目录信息至多 2 MiB。含清单和图标最多 64 个文件，单文件至多 1 MiB，另有更低上限的按低值计算。 |
| ZIP | 仅用 `ZIP_STORED` 普通文件。无单独目录项、链接、压缩、加密、嵌套包、额外字段、注释、数据描述符、分卷、ZIP64 或自解压前缀。按示例写入可定位的本地文件，固定时间和文件顺序以便复现。 |

## 运行与权限

通过 `window.MiniAppHost.register(id, {mount, unmount})` 注册一次。宿主在隔离页面内调用 `mount(el, {sdk, kv, manifest, permissions})`，`el` 是当前页面的 `#app`。入口应在 15 秒内完成。退出时在 `unmount(el)` 释放计时器、监听器和媒体资源。

### V2 包内素材

下列接口为同步调用，无需授权。先把对应文件列入 `assets`，路径区分大小写。资源网址是当前页面有效的 Blob URL，不要持久化。

```js
const card = sdk.assets.json('assets/card.json')
const hint = sdk.assets.text('assets/hint.txt')
const image = new Image()
image.alt = hint
image.src = sdk.assets.url('assets/scene.webp')
el.append(image)
```

上面的翻面卡只带 `card.json`。要运行这段扩展示例，还需自行加入 `hint.txt` 和 `scene.webp`。包内音频和字体也可使用 `sdk.assets.url()`。

### 可选授权

`manifest.permissions` 是申请项，`permissions` 是本次实际授权的字符串数组。默认全部关闭，可单独撤回。基础练习应能在断网、零授权时完成。

| 授权 | 接口与限制 |
| --- | --- |
| `lexicon:read` | `await sdk.data.lemmas({book:1, lesson:1, limit:20, offset:0})`。册号 1–5、课号 1–40、数量 1–200，均为整数，偏移固定为 0。成功返回 `{ok,total,items:[{word,cn}]}`。无内容时用包内练习卡。 |
| `audio:play` | `await sdk.audio.play('луна́', 'irina')`。限 1–80 个字符，只允许俄文字母、重音符、空格和连字符。声音可选 `irina` 或 `denis`。不可用时返回 `false`，极简版只提供文字练习。 |
| `kv:own` | 每位用户的每个小程序仅有一个独立键 `mailbag`。写入 JSON 对象，序列化后最多 8,192 个 UTF-8 字节。读取可给默认值，写入检查 `ok`。 |

例如在申请 `kv:own` 的小程序中，可在异步 `mount` 内记录打开次数。用户拒绝或保存失败时仍可继续练习。

```js
let visits = 1
if (permissions.includes('kv:own')) {
  const saved = await kv.get('mailbag', {})
  visits += Number.isSafeInteger(saved.visits) ? saved.visits : 0
  const result = await kv.set('mailbag', {...saved, visits})
  if (!result?.ok) el.append('本次计数未保存')
}
```

每个实例同时最多 8 个异步请求，每秒最多 32 次，单次请求至多 10 KiB。页面可使用 CSS、Canvas 和内联 SVG。用 `addEventListener` 绑定交互，不使用内联事件属性、外链脚本、网络请求、表单提交或嵌套框架。只通过公开 SDK 获取宿主能力。

## 兼容与验收

### 保留 V1 单文件 JSON

本仓库的 [极光邮局](./aurora-post.json)、[重音听辨室](./accent-lab.json)、[雪原投递](./parcel-arc.json) 和 [守桥小队](./bridge-watch.json) 可供阅读。V1 的 `<id>.json` 使用 UTF-8 无 BOM，至多 256 KiB。仅有三个顶层字段，`manifest` 包含 `id`、`name`、`version`、`permissions`，`script` 和 `style` 都是字符串。V1 由宿主按已审核的 ID 提供图标，无法读取 V2 包内素材。迁移时将脚本和样式拆成文件，加入标准图标，保留原 ID 与存档格式，按 V2 重新审核。

### 安装边界

市场只接受登记过的仓库、完整提交号、ID、名称、版本、权限集合及对应格式的整包 SHA-256。在线安装和本机导入均校验原始文件，启动前再次核对。Android 还需独立审核。推送新提交不会自动更新客户端。编辑、另存或重新压缩都可能改变摘要，请保留审核时的原包。

对已审核的示例，进入「小程序市场」，找到对应项目，选择「导入已下载的包」，核对文件名、版本、摘要和权限后再确认。单纯选择文件不会安装或执行脚本。管理页可更改授权、重新安装或卸载。替换同一项目时保留独立存档，确认卸载会清除当前用户在本机的包、授权和存档。

### 提交前自检

- 清点素材授权和全部文件，排除个人信息、凭据、未经授权的内容和未声明的依赖。检查 ZIP 结构、图标解码、脚本顺序、资源路径、字节上限和最终 SHA-256。
- 在 280 像素窄屏、宽屏、深色模式和放大字号下检查文字与按钮。确认初次启动、无授权、逐项授权、撤回和资源不可用时仍有可用操作。
- 在获准的测试环境中验证正确包、错包和损坏包。检查首页及中心图标、离线直达、返回、重启、跨用户与跨小程序隔离、旧版升级和卸载。用真实设备分别记录 Android 与其他端结果，未验证的环境明确列为待验。
