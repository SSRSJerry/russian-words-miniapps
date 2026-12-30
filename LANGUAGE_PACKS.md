# 词典与字音资料包 · R1.9.9rc2

在首页打开「词典」或「字母与字音」后选择本地资料文件。两类包分别安装，格式均为 UTF-8 JSON，宿主只读取数据。词典带录音时改用下面的 ZIP 结构。导入文件和学习档案分开保管。换机时请保留原包，并使用稳定的资料及词条编号。

[小程序 SDK](LANGUAGE_SDK.md)负责交互。下列资料包只提供数据，不申请插件权限，不会安装推理引擎。网页端安装请使用支持安全上下文及本地存储的完整学习页面。语言资料中的字符串长度按 UTF-16 单元计算，音频大小按字节计算。

## 词典

```json
{
  "format": 1, "type": "dictionary", "id": "demo-es-zh", "version": "1.0.0",
  "language": "es", "translationLanguage": "zh",
  "name": "西汉示例", "author": "示例作者", "source": "自编示例", "license": "CC0-1.0",
  "inventory": { "entries": 1, "recordings": 0 },
  "translationTables": [
    {"type":"phrase-table","from":"es","to":"zh","rows":[["La casa es blanca.", "这所房子是白色的。"]]},
    {"type":"phrase-table","from":"zh","to":"es","rows":[["这所房子是白色的。", "La casa es blanca."]]}
  ],
  "entries": [
    {
      "id": "casa", "word": "casa", "gloss": "房子", "pos": "noun",
      "forms": [["casas", "复数"]],
      "examples": [["La casa es blanca.", "这所房子是白色的。"]]
    }
  ]
}
```

[可导入示例](examples/demo-es-zh.json)含两个翻译方向。R1.9.9rc2 起可在 JSON 顶层或 ZIP 的 manifest.json 中提供 translationTables。每个方向放一张 phrase-table，from 和 to 从本包两种不同语言中选择。每表 1–50000 个不重复的原句与译文对，每项 1–4000 个字符。按首尾去空白、Unicode NFC 后整句匹配，请保留标点与大小写。不随意倒置方向，不覆盖内置中俄服务。缺少某方向仅提示，仍可导入查词。此格式不执行程序或加载外部推理库。词典页手动选择资料包语种和翻译方向后可测试完整例句。详见[语言插件规范](LANGUAGE_SDK.md)。


- 按 BCP 47 标注词条语言和翻译语言。词库及词条 ID 最多 96 个字符，以英文字母或数字开头，可续接字母、数字、点、短横或下划线。每包 1 至 500,000 条。每条必填 id、word、gloss。
- 可选 pos、stress、ipa、note、gender、aspect、partner、government。forms 和 examples 都是两列文本，分别填写词形及标签、例句及译文，各最多 512 行。不同词性、重音或同形不同义应分条。例句应能展示对应义项，短语完整出现，可保留已核实的屈折变化。缺项时省略，不借用异读音频或填造例句。
- 单 JSON 最多 64 MiB。大型词典采用不压缩的 ZIP（ZIP_STORED），上限 2 GiB，根目录平铺 manifest.json、inventory.json、entries.1.json、entries.2.json 等文件。manifest.json 为上例去掉 inventory 和 entries 后的对象。inventory.json 单独保存清单，词条文件各含一个数组，每片最多 64 MiB。小词库也可用一份 entries.json。
- 音频使用包内路径，例如词条加 `"audio": "audio/casa.mp3"`，ZIP 中含同名文件。仅支持 MP3/WAV，单文件最多 32 MiB。勿添加外部链接、可执行文件、目录项、嵌套压缩包或 ZIP 注释。清单注明词条数和独立录音数，不符时预览会以文件内容为准。设备可用存储和内存也会影响可安装容量。

## 字母与字音

[可导入示例](examples/demo-es.json)只展示一个字母及其音标，不附发音。在自己的[格式 2 教材](TEXTBOOK_FORMAT.md#根对象)根对象中设置 `"phonicsPack": "demo-es"`，配合 `"language": "es"` 指定首选资料。字音包需要另外导入。请给自己制作的资料使用独立编号。

```json
{
  "format": 1, "type": "phonics", "id": "demo-es", "version": "1.0.0",
  "language": "es", "script": "Latn", "direction": "ltr",
  "name": "西班牙语字母示例", "author": "示例作者", "source": "自编示例", "license": "CC0-1.0",
  "inventory": { "units": 1, "recordings": 0, "audioBytes": 0 },
  "units": [{"id": "a", "text": "A", "variants": ["a"], "sound": "[a]", "section": "letters"}]
}
```

`language` 由 2–3 位小写英文字母和可选的地区组成。地区用连字符连接，取两位大写英文字母或三位数字。文字体系另填 `script`，首字母大写，如 `Latn`。`direction` 可选 `ltr` 或 `rtl`。作者、来源和使用许可均须如实填写。

单 JSON 最多 64 MiB，包含 1 至 10,000 个单元。资料编号和单元编号须以小写英文字母或数字开头，可接小写英文字母、数字、下划线和短横，最多 48 个字符。使用三段数字版本，script 按四位文字代码填写。section 可选 letters、syllables、tones、intonation、keyboard。可附 note、strokes（笔画数组，各点为 0 至 100 的横纵坐标）。单元 audio 引用 audio/ 下的 MP3 或 WAV，在顶层 audio 对象中以该路径为键、Base64 编码为值。audioBytes 统计解码后的录音字节数。资料不能附带脚本，不能覆盖内置 ru-builtin。掌握记录按语言、文字、资料编号和版本区分。

每个单元至少填写 `id` 和 `text`。可加 1–10 个 `variants`，每个变体最多 80 个字符。每个字形最多 64 笔，每笔含 2–512 个点。录音解码后每条最多 32 MiB，不能附未被引用的录音。`inventory.units`、`recordings` 和 `audioBytes` 分别按单元数、独立音频数和解码后总字节数统计。

## 来源与开发接口

制作者应分别确认词条、译文、例句、音标及录音的使用与再分发权限，填写实际作者、来源、使用许可并保留必要署名。示例中的 CC0 仅用于该示例，不能替代第三方数据许可。

社区小程序可用 `sdk.dictionary.button(word, lang)` 创建由用户点击的查词入口。宿主按点词和上下文查询，未找到对应语种时提示安装。资料包与执行脚本的社区插件分别管理。
