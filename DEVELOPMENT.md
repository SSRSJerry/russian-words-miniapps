# 我爱学俄语 · 小程序开发规范

**适用范围**　R1.9.9rc2（构建 80）的 GitHub 社区入口、普通小程序和个性化插件。部分旧客户端仅支持精选列表，或仍有较低的容量上限。本仓库的四个精选示例继续使用原版 JSON。

- [建立可被市场搜索到的仓库](#通过-github-发布)
- [用 Python 生成带图标的翻面卡](#一分钟组装示例)
- [核对清单、图标和容量](#格式和容量)
- [制作无脚本的主题并组合使用](#个性化插件)
- [接入普通小程序的 SDK 和权限](#运行与权限)
- [点词、离线中俄互译与拍照取词](LANGUAGE_SDK.md)
- [制作词典与字音资料包](LANGUAGE_PACKS.md)
- [按教材格式 2 组织课程](TEXTBOOK_FORMAT.md)
- [检查旧版兼容与安装验收](#兼容与验收)

## 通过 GitHub 发布

1. 在自己的 GitHub 账号或组织下新建公开仓库，例如 `rw-miniapp-flip-card`。使用独立仓库，不能是 fork 或已归档的仓库。一个仓库提供一个普通小程序或一个主题，无需向示例仓库发起合并请求。
2. 在**默认分支根目录**直接提交 `miniapp.zip`。使用单文件的普通小程序或主题时，可提交 `miniapp.json`。无需另建 Release。ZIP 优先，只有同一提交下找不到 ZIP 时才读取 JSON。ZIP 超限、损坏或验证失败都会中止安装。
3. 进入「小程序市场 → GitHub 社区」。留空搜索可浏览仓库，也能输入英文仓库名或小程序 ID 搜索。也可粘贴 `owner/rw-miniapp-flip-card` 或 `https://github.com/owner/rw-miniapp-flip-card`，把 `owner` 换成自己的账号或组织名。新仓库暂未出现在搜索结果时可直接用仓库地址预览。
4. 点击「查看安装」预览。市场锁定默认分支当前的完整提交号，读取该提交的原包并计算 SHA-256。展开「提交」可查看完整提交地址和摘要。对照作者、仓库、提交、版本、摘要和所需权限。**社区小程序未经宿主审核。** 摘要可帮助核对文件是否一致，不能证明作者身份或代码安全。请只安装信任的项目。
5. 普通小程序的授权默认全关。选好权限并确认安装后，可从首页和小程序中心点图标离线启动。主题安装后到「个性化」单独启用。发布更新时递增版本并提交新包，已安装的版本会保留到用户再次确认。点击「查看更新」，重新核对来源、摘要并选择权限。

### 仓库与清单

| 项目 | 规则 | 示例 |
| --- | --- | --- |
| 仓库名 | `rw-miniapp-<id>`，全小写。后缀与清单 `id` 完全一致，普通小程序还要与脚本注册 ID 一致 | `rw-miniapp-flip-card` |
| `id` | 完整匹配 `^[a-z0-9][a-z0-9_-]{0,31}$`，长度 1 至 32，不能以 `gh-` 开头 | `flip-card` |
| `name` | 1 至 40 个可打印字符，不得全为空白或含控制字符 | `翻面卡` |
| `version` | 三段十进制数字 `x.y.z`，总长不超过 40 个字符，不用 `v` 前缀或预发行后缀 | `1.0.0` |

保留 ID 包括 `photo`、`dictionary`、`alpha`、`interp`、`games`、`market`、历史入口 `zhiyi` 和精选的 `accent-lab`、`aurora-post`、`parcel-arc`、`bridge-watch`。勿用这些名称作为社区仓库后缀。内置功能的专用维护仓库不参与社区分发。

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

普通小程序的 ZIP 按下表填写。个性化插件沿用 ZIP 容器、图标和路径要求，清单与配置请看[个性化插件](#个性化插件)。

**必备图标为根目录的 `icon.png`，尺寸必须是 128 × 128 像素，静态 PNG，最大 64 KiB。** 主体居中，边缘留白，避免小字。宿主会缩小并裁圆角，建议在首页和小程序中心分别检查辨识度。

ZIP 根目录直接放 `manifest.json` 和 `icon.png`。清单是 UTF-8 JSON 对象，只含示例中的九个字段，无重复键。普通小程序的 JSON 与 ZIP 均按实际字节计量，1 KiB 为 1,024 字节，32 MiB 为 33,554,432 字节。

| 项目 | 要求 |
| --- | --- |
| 清单 | 至多 16 KiB。`format` 为数字 `2`，`icon` 为字符串 `"icon.png"`。`id`、`name`、`version` 按上表填写，三者均为字符串。 |
| `permissions` | 字符串数组，仅可申请下文列出的五种授权，不重复。无需授权写 `[]`。 |
| `scripts` | 至少一个非空 `.js` 文件，位于根目录或 `scripts/` 下。按数组顺序执行经典脚本，在最后一个脚本注册入口。 |
| `styles` | 非空 `.css` 文件，位于根目录或 `styles/` 下。在脚本执行前按数组顺序载入。没有样式写 `[]`。所有 JS 和 CSS 合计至多 512 KiB。 |
| `assets` | 仅限 `assets/` 下的 `.png .webp .jpg .jpeg .gif .mp3 .wav .ogg .woff2 .json .txt`。扩展名小写且内容格式匹配。无素材写 `[]`。 |
| 文件清单 | 清单、图标及三个文件数组覆盖全部文件。每个文件只出现一次，不放额外说明、源映射或系统隐藏文件。文本使用 UTF-8，无空字符。 |
| 路径 | 相对路径，含分隔符 `/` 最长 120 个 ASCII 字符。每段匹配 `[A-Za-z0-9_-][A-Za-z0-9_.-]*`，不可用空段、尾点、连续两点、反斜杠或仅大小写不同的重名。文件名不可兼作目录。 |
| 容量 | `miniapp.zip` 整包最多 32 MiB，计入文件头和目录信息。单个素材也受 32 MiB 上限约束，须给其他文件和 ZIP 结构留出空间。含清单和图标最多 64 个文件。清单、图标及代码仍分别遵守上面的较低限额。 |
| ZIP | 仅用 `ZIP_STORED` 普通文件。无单独目录项、链接、压缩、加密、嵌套包、额外字段、注释、数据描述符、分卷、ZIP64 或自解压前缀。按示例写入可定位的本地文件，固定时间和文件顺序以便复现。 |

建议给普通小程序也留出约四分之一的余量。首版可按整包 24 MiB 以内、48 个文件以内、脚本和样式合计 384 KiB 以内来规划。给存档新增字段时，先读取旧对象，再为缺少的字段补默认值。不要把未知字段当作权限，也不要为了预留空间填充空白数据。下文列出的主题限制单独适用。

## 个性化插件

想让学习界面换一套配色，或给俄语单词换一种印刷体，可以先做一个纯文本主题。需要随包提供字体文件、音效或吉祥物时再选用 ZIP。两种主题都以 `"kind": "theme"` 标识，**没有数据权限，不执行脚本，不加载自定义 CSS**。主题只能填写下列配置及本地素材，不能替换词条插图、教材音频、学习记录或界面操作。

可以先试用[针叶林单文件主题](examples/taiga/miniapp.json)，或下载[夜读双鸮 ZIP](examples/night-owls/miniapp.zip)，对照[可编辑的素材和制作步骤](examples/night-owls/README.md)。在 GitHub 文件页选择下载原文件（Download raw file），用「个性化 → 导入插件」打开下载的文件。两个示例都面向支持个性化的开发版。

### 从一个可直接导入的 JSON 开始

将下例另存为 UTF-8 无 BOM 的 `miniapp.json`。打开「小程序市场 → 个性化 → 导入插件」，核对名称、版本、内容和摘要，点「确认安装」。也可以在 `rw-miniapp-pine-day` 的默认分支根目录提供这个文件，让用户从「GitHub 社区」预览安装。若走社区入口，须遵守上文的仓库命名、来源和提交规则。

```json
{
  "manifest": {
    "id": "pine-day",
    "name": "松林晨读",
    "version": "1.0.0",
    "kind": "theme",
    "permissions": []
  },
  "theme": {
    "light": {"accent": "#276151", "background": "#F3F8F4", "surface": "#FFFFFF", "text": "#183229"},
    "dark": {"accent": "#89D8BA", "background": "#10231E", "surface": "#19352D", "text": "#EFF9F2"},
    "fonts": {"ui": "system", "print": "serif"}
  }
}
```

单文件主题上限为 **16 KiB**，仅含 `manifest` 和 `theme` 两个对象。清单只含示例中的五个字段，`permissions` 必须为 `[]`。不加图标、外链、Base64 素材、脚本或样式字段。`id` 和 `name` 按上文填写，主题版本号的三段各限 1 至 9 位十进制数字。各层均使用唯一的字段名。

安装后可在「个性化」或「设置 → 外观 → 管理外观」选择项目。先只勾选「配色」，点「预览」，检查浅色和深色界面。点「取消预览」或离开该页会恢复上次保存的外观。点「应用这次预览」或「应用所选」后，为当前用户保存。主题没有独立的练习入口。

### 随包提供资源

**图片可以超过 16 KiB。** ZIP 中的 `manifest.json` 和 `assets/theme.json` 各限 16 KiB，只记录清单、设置与路径。原图、音效和字体各自作为文件放入 `assets/`，不要把二进制内容转成 Base64 写进 JSON。整包含 ZIP 结构最多 32 MiB。实际示例「夜读双鸮」的四张 PNG 各有 41,351 至 47,715 字节，主题配置只占 558 字节。

可将上例升级为带本地素材的 `miniapp.zip`。根目录放 `manifest.json` 和 `icon.png`，将下列四个资源放在 `assets/` 内。文件名和引用必须逐字对应。按上文翻面卡示例的 `ZIP_STORED` 写法打入这六个文件，直接使用相对路径，不要加外层文件夹。

如果沿用前面的 Python 示例，保留导入语句和从 `out = Path("miniapp.zip")` 起的代码。将中间的翻面卡素材替换为下面两行，在主题目录内运行。仅处理自己已核对过的本地文件，先确认清单中的路径都位于主题目录内且没有链接。

```
names = ["manifest.json", "icon.png", "assets/theme.json", "assets/print.woff2", "assets/tap.wav", "assets/anna.png"]
files = {name: Path(name).read_bytes() for name in names}
```

根目录 `manifest.json` 使用以下十个字段。`kind` 固定为 `theme`，`permissions`、`scripts`、`styles` 三项必须保留为空数组。

```json
{
  "format": 2,
  "id": "pine-day",
  "name": "松林晨读",
  "version": "1.1.0",
  "kind": "theme",
  "permissions": [],
  "icon": "icon.png",
  "scripts": [],
  "styles": [],
  "assets": [
    "assets/theme.json",
    "assets/print.woff2",
    "assets/tap.wav",
    "assets/anna.png"
  ]
}
```

将以下内容保存到 `assets/theme.json`。这里只写配置本身，不再包裹 `manifest` 或 `theme`。其余三项素材请使用有权分发的真实文件。若只准备了图片，可从组装示例的 `names` 中删去字体和音效路径，同时去掉 `fonts`、`sounds` 和清单中对应的两个路径。

```json
{
  "light": {"accent": "#276151"},
  "dark": {"accent": "#89D8BA"},
  "fonts": {"print": "assets/print.woff2"},
  "sounds": {"tap": "assets/tap.wav"},
  "mascots": {"anna": {"default": "assets/anna.png"}}
}
```

两种主题都至少提供一项有效设置。没有设置的区块直接省略，配色、字体、音效和吉祥物区块不能填空对象。ZIP 的配置文件必须列入 `assets`。其他资源必须在清单中各声明一次，并至少被配置引用一次。多个位置可复用一个路径。文件路径、图标和 ZIP 结构按[格式和容量](#格式和容量)检查。

### 可用设置与资源预算

| 配置 | 允许的内容 | 校验与回退 |
| --- | --- | --- |
| `light`、`dark` | `accent` 强调色、`background` 背景、`surface` 卡片底色、`text` 正文，值用 `#RRGGBB` | 正文与背景、正文与卡片底色的对比度均须达到 4.5:1。省略的颜色由宿主补齐。宿主可微调按钮和链接的强调色来保证可读性。 |
| `fonts` | `ui` 界面、`print` 俄语印刷体、`hand` 俄语手写体。可选 `system`、`round`、`serif`，或 ZIP 中的 `.woff2` 路径 | 每份 WOFF2 展开后最多 32 MiB。检查中文、俄语大小写、`ё` 和组合重音，例如 `семья́`。预设字体的实际字形取决于设备。 |
| `sounds` | `tap` 点击、`correct` 答对、`wrong` 答错、`finish` 完成。使用 `.mp3`、`.ogg` 或 `.wav` | 单声道或立体声，每条大于 0 秒且不超过 3 秒。文件须能在目标设备上解码。 |
| `mascots` | 可分别指定 `anna`、`maxim`。图片使用 `.png`、`.jpg`、`.jpeg` 或 `.webp` | 每个指定角色必填 `default`，单边不超过 4,096 像素，单张不超过 4,194,304 像素。按引用路径去重，合计不超过 25,165,824 像素。未指定的角色保持内置形象。 |

角色可按场景增加 `home` 首页、`study` 学习、`correct` 答对、`retry` 再试、`detail` 详情、`float` 悬浮、`call` 通话、`talking` 说话、`portrait` 头像、`welcome` 欢迎和 `complete` 完成。缺少专用图时优先沿用相关场景图，最后使用该角色的 `default`。例如答对时没有 `correct`，先找 `study`，再找 `default`。应用内顶栏和侧栏优先显示安娜的 `portrait` 或 `default`，只提供马克西姆时使用他的头像。图标选择器仍预览系统实际图标。自定义位图按场景切换，内置矢量角色的关节和连续口型不会迁移到位图。

**为后续更新留出空间。** ZIP 中的 `manifest.json` 和 `assets/theme.json` 各限 16 KiB，整包上限 32 MiB，含清单、图标及配置最多 64 个文件。建议首版控制在 24 MiB、48 个文件以内，配置和清单各留至少 4 KiB。图片可以先按两名角色各 8 张、每张 1,024 × 1,024 像素来准备，合计 16,777,216 像素，仍有约三分之一的像素余量。建议音效短于 2 秒。上述建议给增量素材和编码差异留余量，不改变硬性限制。

安装记录含 Base64 编码、摘要和来源，每条最多 44 MiB，同一用户的市场记录合计最多 192 MiB。32 MiB 的原包仅编码就约占 42.7 MiB，因此不能按原包大小推算可安装数量。桌面和手机的实际可用空间也会影响安装。请分别核对文件字节数、字体展开大小、图片总像素和音效时长。

### 扩展字段与兼容

需要为后续制作工具保留少量元数据时，可在 `theme` 内增加可选的 `extensions` 对象。ZIP 中对应 `assets/theme.json` 的同名顶层字段。例如 `"extensions": {"x-palette-revision": 2, "x-variant": "松林", "x-proofed": true}`。没有元数据时直接省略。

- 最多 16 项，键名完整匹配 `^x-[a-z0-9][a-z0-9_-]{0,29}$`。建议用作者或项目缩写区分同名字段。
- 值仅限布尔值、有限数字或至多 128 个字符的单行纯文本。不能使用 `null`、数组、嵌套对象、控制字符或多行内容。
- 整个 `extensions` 对象按紧凑 JSON 的 UTF-8 编码计量，不超过 2 KiB，同时计入主题自身的 16 KiB 上限。字符数与字节数应分别检查。
- 宿主校验后忽略扩展值。扩展项不能替代有效设置，不能携带资源、权限、脚本、样式或加载指令。不要在其他层级添加自定义字段。兼容不认识该字段的旧端时，提供省略它的版本。

### 组合、更新和恢复

配色、字体、音效、吉祥物各自只使用一个来源，同一类以最后一次应用为准。例如先启用甲的配色与字体，再只启用乙的字体，甲的配色仍生效。若取消勾选当前插件正在提供的项目并应用，该项目回到默认。不能把两个包的浅色与深色分开拼接，也不能从两包各选一个角色。

安装与启用分开进行。预检会核对整包素材，即使计划只启用配色，也请移除损坏或未用的媒体。社区更新须由用户再次确认，替换后到「个性化」重新选择和应用。不要在同一仓库中把普通小程序改成主题，或把主题改成普通小程序。类型变化会阻止直接更新。

「恢复默认」保留已安装的包。卸载会解除该包负责的项目，其他来源的选择保留。重新启动时如引用的包已移除或摘要改变，对应项目恢复默认。若设备无法装载整套外观，宿主会使用默认外观。发布前请实测部分启用、切换用户、离线重开、更新后重新应用、取消预览和卸载。

## 运行与权限

下列接口只供普通小程序使用。个性化插件由宿主读取配置，不注册入口，也不调用 SDK。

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

上面的翻面卡已经声明了 `card`。要在它的 `mount` 里添加图片，保留原有的 `const card`，从本段的 `const hint` 开始复制到 `el.replaceChildren(button)` 后面。还需将 `assets/hint.txt` 和 `assets/scene.webp` 加入清单和实际 ZIP 文件。包内音频和字体也可使用 `sdk.assets.url()`。

### 可选授权

`manifest.permissions` 是申请项，`permissions` 是本次实际授权的字符串数组。默认全部关闭，可单独撤回。基础练习应能在断网、零授权时完成。

| 授权 | 接口与限制 |
| --- | --- |
| `lexicon:read` | `await sdk.data.lemmas({book:1, lesson:1, limit:20, offset:0})`。册号 1–5、课号 1–40、数量 1–200，均为整数，偏移固定为 0。成功返回 `{ok,total,items:[{word,cn}]}`。无内容时用包内练习卡。 |
| `audio:play` | `await sdk.audio.play('луна́', 'irina')`。限 1–80 个字符，只允许俄文字母、重音符、空格和连字符。声音可选 `irina` 或 `denis`。不可用时返回 `false`，极简版只提供文字练习。 |
| `ai:translate` | `await sdk.language.translate({source:"zh",target:"ru",text:"我在读书。"})`。中俄双向本机翻译，单次不超过 1,000 个 UTF-16 单元。[中俄对照示例](examples/rw-miniapp-sample-bilingual/miniapp.json) |
| `ai:ocr` | `await sdk.language.ocr({mode:"print"})`。俄语识别支持 `auto`、`print`、`handwriting`。宿主选图、校对，确认分享后才返回文字。[照片校对示例](examples/rw-miniapp-sample-read-photo/miniapp.json) |
| `kv:own` | 每位用户的每个小程序仅有一个独立键 `mailbag`。写入 JSON 对象，序列化后最多 8,192 个 UTF-8 字节。读取可给默认值，写入检查 `ok`。 |

在 R1.9.9 中加入的 `sdk.dictionary.button('книгу', 'ru')` 生成可点的查词按钮，用户点击后由宿主展示释义。它无需申请词库读取权限，不会向脚本返回词条或用户档案。R1.9.9rc2 才提供 `sdk.language` 和两项 `ai:` 权限。旧版可能在安装时拒绝不认识的权限。请核对[版本兼容、模型准备与错误处理](LANGUAGE_SDK.md)。

要在上面的翻面卡中记录打开次数，将清单的 `permissions` 改为 `["kv:own"]`，将 `mount(el, {sdk})` 改为 `async mount(el, {sdk, kv, permissions})`。在按钮渲染后加入下方代码，用户拒绝授权时仍可练习。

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

普通小程序的社区版 `miniapp.json` 为 UTF-8 无 BOM，原包最多 32 MiB。顶层只放 `manifest`、`script`、`style`。清单只放 `id`、`name`、`version`、`permissions`，命名与仓库规则同上。脚本为非空字符串，样式可写成空字符串。下面的示例可单独保存到 `rw-miniapp-flip-card` 根目录，测试时请先确认该提交没有 `miniapp.zip`。

```json
{
  "manifest": {"id":"flip-card","name":"翻面卡","version":"1.0.0","permissions":[]},
  "script": "window.MiniAppHost.register('flip-card',{mount(el){const b=document.createElement('button');b.textContent='луна́';b.addEventListener('click',()=>{b.textContent=b.textContent==='月亮'?'луна́':'月亮'});el.replaceChildren(b)},unmount(el){el.replaceChildren()}})",
  "style": "button{width:100%;min-height:64px;font-size:1.5rem}"
}
```

V1 使用宿主提供的图标，不能读取 V2 包内素材。需要自定义图标、多脚本或本地素材时，保留同一仓库和 ID，把脚本、样式拆成文件，加入标准图标和新版清单，按 V2 重新打包。

### 精选示例与本机导入

本仓库的 [极光邮局](https://github.com/SSRSJerry/russian-words-miniapps/blob/3cf734867a10d062d2b37db5463f48a3e18b0b4f/aurora-post.json)、[重音听辨室](https://github.com/SSRSJerry/russian-words-miniapps/blob/3cf734867a10d062d2b37db5463f48a3e18b0b4f/accent-lab.json)、[雪原投递](https://github.com/SSRSJerry/russian-words-miniapps/blob/3cf734867a10d062d2b37db5463f48a3e18b0b4f/parcel-arc.json) 和 [守桥小队](https://github.com/SSRSJerry/russian-words-miniapps/blob/3cf734867a10d062d2b37db5463f48a3e18b0b4f/bridge-watch.json) 继续使用 `<id>.json`。精选项目由宿主预先登记仓库、完整提交号、清单、权限及对应格式的原包 SHA-256，Android 另行审核。提交到自己的社区仓库不会进入精选名单。

精选项目可在线安装，或在对应详情页选择「导入已下载的包」并确认。仅接收已审核的原包，编辑、另存或重新压缩可能改变摘要。普通社区小程序请通过仓库预览安装。个性化插件可以在「个性化」页单独导入本地文件，本机选文件不会获得社区仓库身份。

### 离线运行与卸载

安装后保留已确认的原包，启动前检查摘要和清单。Android 运行普通社区小程序需要单独的无原生桥隔离页，缺少这一能力的旧版无法运行普通社区小程序。精选项目仍按固定名单校验。用户可在管理页撤回权限，确认卸载会清除本用户在本机的包、授权和该项目存档。

### 提交前自检

- 核对仓库后缀、清单、注册 ID 和默认分支根目录的文件名。清点素材授权，排除个人信息、凭据、未获授权的内容及未声明的依赖。
- 在 280 像素窄屏、宽屏、深色模式和放大字号下检查文字与按钮。确认初次启动、零授权、逐项授权、撤回和资源不可用时仍有可用操作。
- 用测试仓库验证 ZIP 优先、仅 JSON、错误包拦截及更新再确认。检查首页和中心图标、断网重开、跨用户及跨仓库隔离、升级和卸载。分别记录浏览器和 Android 真机的结果，未测环境标为待验。
