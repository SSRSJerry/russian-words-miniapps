"""用 Python 3.8+ 组装本目录的主题，离线运行。只收集清单指定的文件。"""
import hashlib
import io
import json
from pathlib import Path
import re
import stat
import zipfile

ROOT = Path(__file__).resolve().parent
CONFIG = "assets/theme.json"
MAX_BYTES = 32 * 1024 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), "JSON 含重复键")
    return result


def read(name, limit):
    parts = name.split("/")
    require(len(name) <= 120 and ".." not in name and all(
        re.fullmatch(r"[a-zA-Z0-9_-][a-zA-Z0-9_.-]*", part)
        and not part.endswith(".") for part in parts), "路径无效 " + name)
    path = ROOT
    for part in parts:
        path = path / part
        info = path.lstat()
        require(not stat.S_ISLNK(info.st_mode) and not getattr(
            info, "st_file_attributes", 0) & 0x400, "请勿使用链接 " + name)
    require(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "请检查文件和大小 " + name)
    with path.open("rb") as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, "文件超限 " + name)
    if name.endswith(".json"):
        data = data.replace(b"\r\n", b"\n")
        json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    return data


def build():
    raw = read("manifest.json", 16384)
    m = json.loads(raw.decode("utf-8"))
    require(m.get("format") == 2 and m.get("kind") == "theme" and m.get("icon") == "icon.png"
            and all(m.get(k) == [] for k in ("permissions", "scripts", "styles")),
            "需要格式 2 的主题清单，权限、脚本、样式均须为空数组")
    assets = m.get("assets")
    require(isinstance(assets, list) and CONFIG in assets and len(assets) <= 62,
            "请列出 assets/theme.json，最多可声明 62 个素材文件")
    files = {
        "manifest.json": json.dumps(m, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode("utf-8"),
        "icon.png": read("icon.png", 65536),
    }
    require(len(files["manifest.json"]) <= 16384, "清单超过 16 KiB")
    used = sum(map(len, files.values()))
    for name in assets:
        require(isinstance(name, str) and name.startswith("assets/") and
                (name == CONFIG or Path(name).suffix in {
                    ".png", ".webp", ".jpg", ".jpeg", ".woff2", ".wav", ".ogg", ".mp3"}),
                "请检查 assets 下的素材类型")
        require(name.lower() not in map(str.lower, files), "路径重复 " + name)
        data = read(name, min(16384 if name == CONFIG else MAX_BYTES, MAX_BYTES - used))
        used += len(data)
        files[name] = data

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", allowZip64=False) as archive:
        for name, data in files.items():
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_STORED)
    payload = buf.getvalue()
    require(len(payload) <= MAX_BYTES, "含目录与文件头的整包超过 32 MiB")
    print(f"共 {len(files)} 个文件，整包 {len(payload):,} 字节，配置 {len(files[CONFIG]):,} 字节")
    if len(payload) > 24 * 1024 * 1024 or len(files) > 48 or max(
            len(files[CONFIG]), len(files["manifest.json"])) > 12288:
        print("已超过首版建议预算，可为后续更新多留一些空间。")
    return payload


if __name__ == "__main__":
    payload = build()
    # 直接在脚本旁生成，不覆盖下载的原包。确认后改名为 miniapp.zip 再发布。
    out = ROOT / "preview.zip"
    with out.open("xb") as f:
        f.write(payload)
    print(out.name, "SHA-256", hashlib.sha256(payload).hexdigest())
    print("已组装。请在客户端预览，确认配色、字体、音效和图片均可用。")
