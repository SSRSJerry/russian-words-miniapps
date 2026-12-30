# 社区小程序 · 点词、离线翻译与拍照取词

适用于「我爱学俄语」R1.9.9rc2（构建 80）。普通社区小程序通过 `mount(el, {sdk, permissions})` 使用这些能力。主题不会运行脚本。只需要增加语种和内容时，请直接制作[词典与字音资料包](LANGUAGE_PACKS.md)。

## 从示例开始

| 示例 | 文件与安装仓库名 | 仅需申请 |
| --- | --- | --- |
| 中俄对照 | [miniapp.json](examples/rw-miniapp-sample-bilingual/miniapp.json) 放在 `rw-miniapp-sample-bilingual` 的根目录 | `ai:translate` |
| 照片校对 | [miniapp.json](examples/rw-miniapp-sample-read-photo/miniapp.json) 放在 `rw-miniapp-sample-read-photo` 的根目录 | `ai:ocr` |

1. 任选一份示例原文件，在自己的 GitHub 账号下[创建对应名称的独立公开仓库](DEVELOPMENT.md#通过-github-发布)。只把该插件的 `miniapp.json` 放入默认分支根目录。若同一提交有 `miniapp.zip`，宿主优先读 ZIP。
2. 进入「小程序市场 → GitHub 社区」，粘贴 `账号/仓库名`。核对仓库、提交、版本、摘要和申请项。先保持全部权限关闭，打开示例，展开自测查看答案，再点击 `книгу` 查看词形释义。
3. 在管理页开启该示例需要的权限，重新打开。翻译示例可切换方向并输入原文。照片示例由宿主选图，请先尝试取消，再试一次，修正识别文字后点击「分享文字」。
4. 修改示例名称时注意区分显示名和 ID。改 ID 时同步修改仓库后缀、`manifest.id` 和脚本中的注册 ID。发布新版本后由用户再次确认。

这些示例使用 V1 单文件格式调用新版语言接口。若需要自带图标和素材，可[按 V2 规范制作 ZIP](DEVELOPMENT.md#格式和容量)。清单无需新增服务地址、模型路径、`requires` 或 `capabilities`。旧客户端可能在安装环节就拒绝新权限。需要兼容时提供去除相关权限的基础版。

## 能力与授权

`manifest.permissions` 是申请项，`mount` 传入的 `permissions` 才是本次授权。API 版本与包格式独立。下面的代码可放进异步 `mount`，读取授予本插件的能力。

```js
const state = await sdk.language?.status?.()
const canTranslate = Boolean(state?.ok && state.api === 2 &&
  permissions.includes('ai:translate') && state.translate)
const canRead = Boolean(state?.ok && state.api === 2 &&
  permissions.includes('ai:ocr') && state.ocr)
```

- `status()` 返回的 `translate` 和 `ocr` 为布尔值。未获权限或设备缺少对应能力时为假。接口缺失时保留手工输入和自测。
- Windows、Android 完整客户端提供本机处理。支持模型的完整网页版可能在用户确认后按需获取资源。状态可用不代表模型已缓存或用户已同意加载。极简版没有内置识别与神经翻译模型。
- 社区插件不能调用在线翻译、读取用户密钥、直接获取录音或指定模型文件。用户确认分享前，图片和识别文字留在宿主。避免未经同意保存或转发输入。
- 识别和翻译请由用户主动发起，等待上次操作结束。允许用户取消、拒绝或返回。遇到 `ok:false`，优先显示 `error` 或 `code`，均缺失时给出重试提示。不要自动切换网络或反复请求。

## 点词查词

从 R1.9.9 起可创建查词按钮。无需额外权限，宿主展示释义、其他读法、发音和详情。用户需要实际点击按钮，不能用脚本模拟点击。不要改变按钮的文字或把它替换成其他节点。未安装相应语言时由宿主给出提示。

```js
const word = 'книгу'
el.append(sdk.dictionary?.button?.(word, 'ru') ?? word)
```

语言标签可省略。推荐传入 `ru`、`es` 等实际语种。词形以字母开头，无首尾空白，最多 80 个 UTF-16 单元。可带重音、数字、普通空格、撇号及连字符。按钮不会把词条、收藏或学习进度回传给插件。

## 离线翻译

申请 `ai:translate`。仅支持 `zh` 到 `ru` 及反向，须明确指定不同的原文和目标语。插件需要自行判断翻译方向。输入为非空字符串，`text.length` 最多 1,000。其他语言的双向句对可在[词典资料包](LANGUAGE_PACKS.md#词典)声明，由词典页按方向匹配。

```js
const result = await sdk.language.translate({
  source: 'zh', target: 'ru', text: '我在读书。'
})
output.textContent = result.ok ? result.text : result.error || result.code || '未取得译文'
```

在已授权按钮的异步处理函数中调用，`output` 代表页面中的文本节点容器。成功返回 `{ok:true,text,source,target}`，部分失败不会返回拼接后的整段译文。译文需要核对数字、否定和歧义，勿自动存为审定例句。

## 拍照取词

申请 `ai:ocr`。模式为 `auto`（默认）、`print`（印刷）或 `handwriting`（手写试用）。手写建议裁切到清晰的单行，留意大小写、相似字母和重音。一次选一张不超过 12 MiB 的图片。原图尺寸过大时请先裁剪。

```js
const result = await sdk.language.ocr({mode: 'auto'})
if (result.ok) {
  output.textContent = result.text
} else {
  hint.textContent = result.error || result.code || '未分享文字'
}
```

在已授权按钮的异步处理函数中调用，`hint` 是独立提示区。宿主让用户选图、核对和修改。只有点「分享文字」才得到 `{ok:true,text}`，最多 4,000 个 UTF-16 单元。取消、关闭插件或切换用户时不交付文字。插件无法获取原图、文件路径、识别行框或摄像头。识别后如需翻译，应单独申请翻译权限，请用户确认选段并遵守翻译长度上限。

## 提交前自检

- 在窄屏、深色和放大字号下检查示例。撤销权限后仍可自测，关闭再开不会展示上次录入的文本。
- 用中俄两个方向分别测试，检查空文本、过长文本、服务忙碌和断网时的表现。
- 分别取消选图、取消确认、修改后分享。确保取消不会写入原文，也不会将上一次结果误标为本次识别。
- 使用 [通用验收清单](DEVELOPMENT.md#提交前自检) 检查旧客户端、更新授权、不同身份和卸载。
