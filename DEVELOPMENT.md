# 我爱学俄语 · 小程序开发规范

**适用范围**　R1.9.8 开发版的 GitHub 社区入口和多文件 ZIP。旧客户端可能只有精选列表。本仓库的四个精选示例继续使用原版 JSON。

- [建立可被市场搜索到的仓库](#通过-github-发布)
- [用 Python 生成带图标的翻面卡](#一分钟组装示例)
- [核对清单、图标和容量](#格式和容量)
- [接入 SDK 和权限](#运行与权限)
- [检查旧版兼容与安装验收](#兼容与验收)

## 通过 GitHub 发布

1. 在自己的 GitHub 账号或组织下新建公开仓库，例如 `rw-miniapp-flip-card`。使用独立仓库，不能是 fork 或已归档的仓库。一个仓库提供一个小程序，无需向示例仓库发起合并请求。
2. 在**默认分支根目录**直接提交 `miniapp.zip`。如果已有单文件小程序，可提交 `miniapp.json`。无需另建 Release。ZIP 优先，只有同一提交下找不到 ZIP 时才读取 JSON。ZIP 超限、损坏或验证失败都会中止安装。
3. 进入「小程序市场 → GitHub 社区」。留空搜索可浏览仓库，也能输入英文仓库名或小程序 ID 搜索。也可粘贴 `owner/rw-miniapp-flip-card` 或 `https://github.com/owner/rw-miniapp-flip-card`，把 `owner` 换成自己的账号或组织名。新仓库暂未出现在搜索结果时可直接用仓库地址预览。
4. 点击「查看安装」预览。市场锁定默认分支当前的完整提交号，读取该提交的原包并计算 SHA-256。展开「提交」可查看完整提交地址和摘要。对照作者、仓库、提交、版本、摘要和所需权限。**社区小程序未经宿主审核。** 摘要可帮助核对文件是否一致，不能证明作者身份或代码安全。请只安装信任的项目。
5. 授权默认全关。选好权限并确认安装后，可从首页和小程序中心点图标离线启动。发布更新时递增版本并提交新包，已安装的版本会保留到用户再次确认。点击「查看更新」，重新核对来源、摘要并选择权限。

### 仓库与清单

| 项目 | 规则 | 示例 |
| --- | --- | --- |
| 仓库名 | `rw-miniapp-<id>`，全小写。后缀与清单 `id`、脚本注册 ID 完全一致 | `rw-miniapp-flip-card` |
| `id` | 完整匹配 `^[a-z0-9][a-z0-9_-]{0,31}$`，长度 1 至 32，不能以 `gh-` 开头 | `flip-card` |
| `name` | 1 至 40 个可打印字符，不得全为空白或含控制字符 | `翻面卡` |
| `version` | 三段十进制数字 `x.y.z`，总长不超过 40 个字符，不用 `v` 前缀或预发行后缀 | `1.0.0` |

保留 ID 包括内置的 `zhiyi`、`interp`、`games`、`market` 和精选的 `accent-lab`、`aurora-post`、`parcel-arc`、`bridge-watch`。勿用这些名称作为社区仓库后缀。

每位用户的社区存档按 GitHub 仓库数字 ID 隔离。即使两个作者都取名 `flip-card`，也不能互读存档。删除仓库再建同名仓库会产生新 ID，无法继承原存档。

## 一分钟组装示例

新建一个空目录，将下方代码保存为 UTF-8 的 `make_demo.py`，运行 `python make_demo.py`。只需 Python 3.8 或更高版本的标准库。脚本生成 `miniapp.zip`，回读文件并输出整包 SHA-256。若文件已存在，脚本会停止以免覆盖。

将生成的 ZIP 原样提交到 `rw-miniapp-flip-card` 的默认分支根目录。安装后点俄语单词看中文，再点一次返回俄语。翻面卡无需任何权限。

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
out = Path("miniapp.zip")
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

换自己的图标时，将 `icon = base64.b64decode(...)` 整段改成 `icon = Path("icon.png").read_bytes()`。修改 ID 时同步修改仓库后缀、清单 ID 和脚本注册 ID。添加第二个脚本时，在 `scripts` 中把依赖排在入口前面，并在 `files` 中添加对应文件。该脚本只做组装和回读，提交前还需逐项核对下表。

## 格式和容量

**必备图标为根目录的 `icon.png`，尺寸必须是 128 × 128 像素，静态 PNG，最大 64 KiB。** 主体居中，边缘留白，避免小字。宿主会缩小并裁圆角，建议在首页和小程序中心分别检查辨识度。

ZIP 根目录直接放 `manifest.json` 和 `icon.png`。清单是 UTF-8 JSON 对象，只含示例中的九个字段，无重复键。两种格式的原包均按实际字节计量，1 KiB 为 1,024 字节，10 MiB 为 10,485,760 字节。

| 项目 | 要求 |
| --- | --- |
| 清单 | 至多 16 KiB。`format` 为数字 `2`，`icon` 为字符串 `"icon.png"`。`id`、`name`、`version` 按上表填写，三者均为字符串。 |
| `permissions` | 字符串数组，仅可申请下文列出的三种授权，不重复。无需授权写 `[]`。 |
| `scripts` | 至少一个非空 `.js` 文件，位于根目录或 `scripts/` 下。按数组顺序执行经典脚本，在最后一个脚本注册入口。 |
| `styles` | 非空 `.css` 文件，位于根目录或 `styles/` 下。在脚本执行前按数组顺序载入。没有样式写 `[]`。所有 JS 和 CSS 合计至多 512 KiB。 |
| `assets` | 仅限 `assets/` 下的 `.png .webp .jpg .jpeg .gif .mp3 .wav .ogg .woff2 .json .txt`。扩展名小写且内容格式匹配。无素材写 `[]`。 |
| 文件清单 | 清单、图标及三个文件数组覆盖全部文件。每个文件只出现一次，不放额外说明、源映射或系统隐藏文件。文本使用 UTF-8，无空字符。 |
| 路径 | 相对路径，含分隔符 `/` 最长 120 个 ASCII 字符。每段匹配 `[A-Za-z0-9_-][A-Za-z0-9_.-]*`，不可用空段、尾点、连续两点、反斜杠或仅大小写不同的重名。文件名不可兼作目录。 |
| 容量 | `miniapp.zip` 整包最多 10 MiB，计入文件头和目录信息。单个素材也受 10 MiB 上限约束，须给其他文件和 ZIP 结构留出空间。含清单和图标最多 64 个文件。清单、图标及代码仍分别遵守上面的较低限额。 |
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

社区版 `miniapp.json` 为 UTF-8 无 BOM，原包最多 10 MiB。顶层只放 `manifest`、`script`、`style`。清单只放 `id`、`name`、`version`、`permissions`，命名与仓库规则同上。脚本为非空字符串，样式可写成空字符串。下面的示例可单独保存到 `rw-miniapp-flip-card` 根目录，测试时请先确认该提交没有 `miniapp.zip`。

```json
{
  "manifest": {"id":"flip-card","name":"翻面卡","version":"1.0.0","permissions":[]},
  "script": "window.MiniAppHost.register('flip-card',{mount(el){const b=document.createElement('button');b.textContent='луна́';b.addEventListener('click',()=>{b.textContent=b.textContent==='月亮'?'луна́':'月亮'});el.replaceChildren(b)},unmount(el){el.replaceChildren()}})",
  "style": "button{width:100%;min-height:64px;font-size:1.5rem}"
}
```

V1 使用宿主提供的图标，不能读取 V2 包内素材。需要自定义图标、多脚本或本地素材时，保留同一仓库和 ID，把脚本、样式拆成文件，加入标准图标和新版清单，按 V2 重新打包。

### 精选示例与本机导入

本仓库的 [极光邮局](./aurora-post.json)、[重音听辨室](./accent-lab.json)、[雪原投递](./parcel-arc.json) 和 [守桥小队](./bridge-watch.json) 继续使用 `<id>.json`。精选项目由宿主预先登记仓库、完整提交号、清单、权限及对应格式的原包 SHA-256，Android 另行审核。提交到自己的社区仓库不会进入精选名单。

精选项目可在线安装，或在对应详情页选择「导入已下载的包」并确认。仅接收已审核的原包，编辑、另存或重新压缩可能改变摘要。社区项目请通过仓库预览安装。本机选文件不能代替社区来源确认。

### 离线运行与卸载

安装后保留已确认的原包，启动前检查摘要和清单。Android 运行社区项目需要单独的无原生桥隔离页，缺少这一能力的旧版无法运行社区项目。精选项目仍按固定名单校验。用户可在管理页撤回权限，确认卸载会清除本用户在本机的包、授权和该项目存档。

### 提交前自检

- 核对仓库后缀、清单、注册 ID 和默认分支根目录的文件名。清点素材授权，排除个人信息、凭据、未获授权的内容及未声明的依赖。
- 在 280 像素窄屏、宽屏、深色模式和放大字号下检查文字与按钮。确认初次启动、零授权、逐项授权、撤回和资源不可用时仍有可用操作。
- 用测试仓库验证 ZIP 优先、仅 JSON、错误包拦截及更新再确认。检查首页和中心图标、断网重开、跨用户及跨仓库隔离、升级和卸载。分别记录浏览器和 Android 真机的结果，未测环境标为待验。
