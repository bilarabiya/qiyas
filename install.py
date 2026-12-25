#!/usr/bin/env python3
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES = "61-qiyas.conf"
STANDS_FOR = {"QiyasNaskh": "Traditional Arabic", "QiyasMubassat": "Simplified Arabic", "QiyasJarida": "Sakkal Majalla"}
FAMILY, WINDOWS, UNICODE, ARABIC = 1, 3, 1, 0x401
MAGIC = 0xB1B0AFBA


def folder(variable, default):
    value = os.environ.get(variable, "")
    return Path(value) if value.startswith("/") else Path.home() / default


def fonts_folder():
    return folder("XDG_DATA_HOME", ".local/share") / "fonts/qiyas"


def rules_file():
    return folder("XDG_CONFIG_HOME", ".config") / "fontconfig/conf.d" / RULES


def checksum(data):
    data += b"\0" * (-len(data) % 4)
    return sum(struct.unpack(f">{len(data) // 4}I", data)) & 0xFFFFFFFF


def add_name(table, name):
    _, count, start = struct.unpack(">3H", table[:6])
    records = [struct.unpack(">6H", table[6 + 12 * n:18 + 12 * n]) for n in range(count)]
    texts = [(*r[:4], table[start + r[5]:start + r[5] + r[4]]) for r in records]
    texts.append((WINDOWS, UNICODE, ARABIC, FAMILY, name.encode("utf-16-be")))
    head, body = b"", b""
    for *keys, text in sorted(set(texts)):
        head += struct.pack(">6H", *keys, len(text), len(body))
        body += text
    count = len(set(texts))
    return struct.pack(">3H", 0, count, 6 + 12 * count) + head + body


def also_known_as(font, name):
    count = struct.unpack(">H", font[4:6])[0]
    tables = {}
    for number in range(count):
        tag, _, offset, length = struct.unpack(">4s3I", font[12 + 16 * number:28 + 16 * number])
        tables[tag] = font[offset:offset + length]
    tables[b"name"] = add_name(tables[b"name"], name)
    tables[b"head"] = tables[b"head"][:8] + b"\0" * 4 + tables[b"head"][12:]
    place, directory, body = 12 + 16 * count, b"", b""
    for tag in sorted(tables):
        data = tables[tag]
        directory += struct.pack(">4s3I", tag, checksum(data), place + len(body), len(data))
        body += data + b"\0" * (-len(data) % 4)
    made = font[:12] + directory + body
    head = struct.unpack(">I", directory[16 * sorted(tables).index(b"head") + 8:][:4])[0]
    return made[:head + 8] + struct.pack(">I", (MAGIC - checksum(made)) & 0xFFFFFFFF) + made[head + 12:]


def prepared(path):
    data = path.read_bytes()
    name = STANDS_FOR.get(path.stem.partition("-")[0])
    return also_known_as(data, name) if name else data


def refresh():
    if shutil.which("fc-cache"):
        subprocess.run(["fc-cache", str(fonts_folder().parent)], check=False)


def shown(name):
    if not shutil.which("fc-match"):
        return None
    done = subprocess.run(["fc-match", "-f", "%{file}", f"{name}:lang=ar"], capture_output=True, text=True)
    return Path(done.stdout) if done.stdout else None


def install():
    fonts = sorted((HERE / "fonts").glob("*.ttf"))
    if not fonts:
        sys.exit("لا أجد الخطوط. نزل ملف الإصدار، أو شغل build.py أولا")
    fonts_folder().mkdir(parents=True, exist_ok=True)
    for path in fonts:
        (fonts_folder() / path.name).write_bytes(prepared(path))
    shutil.copy(HERE / "OFL.txt", fonts_folder())
    rules_file().parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / RULES, rules_file())
    refresh()
    print("أضيفت الخطوط. أغلق برامج المكتب وافتحها من جديد")
    for name in STANDS_FOR.values():
        path = shown(name)
        if path and path.parent != fonts_folder():
            print(f"تنبيه: ما زال {name} يظهر بخط آخر، والسبب قاعدة في إعدادات خطوطك أو خط عندك: {path}")


def undo():
    for path in [*fonts_folder().glob("Qiyas*.ttf"), fonts_folder() / "OFL.txt", rules_file()]:
        path.unlink(missing_ok=True)
    try:
        fonts_folder().rmdir()
    except OSError:
        pass
    refresh()
    print("عاد كل شيء كما كان")


if __name__ == "__main__":
    if sys.argv[1:] == ["undo"]:
        undo()
    elif sys.argv[1:]:
        sys.exit("الاستعمال: python3 install.py أو python3 install.py undo")
    else:
        install()
