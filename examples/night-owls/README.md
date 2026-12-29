# 夜读双鸮 · 吉祥物与音效示例

[下载主题文件](miniapp.zip) · [清单](manifest.json) · [主题配置](assets/theme.json) · [制作脚本](make_theme.py) · [完整规范](../../DEVELOPMENT.md#个性化插件)

| 角色 | 默认形象 | 答对时 |
| --- | --- | --- |
| 安娜 `anna` | <img width="128" src="assets/anna.png" alt="紫色小鸮在读书"> | <img width="128" src="assets/anna-correct.png" alt="紫色小鸮展开双翅"> |
| 马克西姆 `maxim` | <img width="128" src="assets/maxim.png" alt="青色小鸮在读书"> | <img width="128" src="assets/maxim-correct.png" alt="青色小鸮展开双翅"> |

## 先试用

在 GitHub 的 `miniapp.zip` 文件页下载原文件。在支持个性化的 R1.9.8 开发版中，打开「小程序市场 → 个性化 → 导入插件」，直接选这个 ZIP。确认后可以只勾选「吉祥物」和「音效」，保留已有配色和字体。点「预览」查看两位伙伴，开启音效后可以试听答对提示。点「应用这次预览」保存，再答对一道题看动作切换。单词插图和教学发音保持原样。

## 换成自己的角色

1. 将本目录保存到电脑。也可只解压上面的 `miniapp.zip`，再将 [make_theme.py](make_theme.py) 下载到解压目录，与 `manifest.json` 同级。脚本只在开发者电脑上运行，客户端不执行它。
2. 最快的尝试是用自己的透明 PNG 替换 `assets/anna.png`，保留文件名。要同时替换答对时的图片，再换掉 `assets/anna-correct.png`。建议从 512 × 512 像素开始，主体居中，边缘留出空白。
3. 如果只想用一张图，在 `assets/theme.json` 中保留 `mascots.anna.default`，删掉 `mascots.anna.correct`，同时从 `manifest.json` 的 `assets` 数组移除 `assets/anna-correct.png`。没有专用图的场景将沿用默认形象。若要加一张通话图，将新文件放入 `assets/`，把同一个相对路径同时写入清单和 `mascots.anna.call`。
4. 在 `manifest.json` 中修改 `id`、`name` 和 `version`，并换成自己的 128 × 128 静态 `icon.png`。图标最多 64 KiB。不要把脚本、说明或上一版 ZIP 加入清单。
5. 用 Python 3.8 或更高版本在本目录执行 `python make_theme.py`。脚本只用标准库，按清单生成 `preview.zip`，显示文件数、字节数和 SHA-256。若已有同名预览，请先另存。脚本检查结构和容量，最终以客户端的导入、预览及设备解码结果为准。
6. 测试通过后将预览文件改名为 `miniapp.zip`，按[社区发布步骤](../../DEVELOPMENT.md#通过-github-发布)提交到自己的 `rw-miniapp-<id>` 仓库根目录。上传前核对素材授权及实际文件内容。

## 容量怎么算

本例的 ZIP 含 8 个文件，共 211,792 字节。四张角色 PNG 合计 179,498 字节，另有一条 0.5 秒的单声道 WAV。主题配置只用 558 字节，清单在包内用 287 字节。两份 JSON 各有 16 KiB 的空间，图片按实际文件大小计入 32 MiB 的整包限额。

**两位角色把所有场景都配齐，配置够用吗？** 按本例的配色、字体和音效设置，给两个角色各填满 12 个位置，使用 `assets/anna/home.png` 这样的相对路径。用 24 个独立路径测试，主题配置占 1,420 字节，包内清单占 811 字节。路径长度和 JSON 排版会影响结果，图片的字节数不会占用这两份 JSON 的额度。

形象也有像素预算。两位角色各含一张默认图和 11 张场景图时，即使 24 张图全部独立，按 768 × 768 像素计算，合计 14,155,776 像素，约占 25,165,824 像素上限的 56%。若每张都用 1,024 × 1,024 像素，恰好用满像素限额。另请检查整包字节数，首版建议控制在 24 MiB 以内。多个场景引用同一路径只计一次图片。
