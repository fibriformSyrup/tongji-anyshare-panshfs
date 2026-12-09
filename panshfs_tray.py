"""System tray for panshfs: mount/unmount P:, open the web UI, share links."""
import ctypes
import logging
import os
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

import pystray
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
os.environ.setdefault("PYTHONIOENCODING", "utf-8")
FS_SCRIPT = ROOT / "panshfs.py"
MOUNT = os.environ.get("PANSHFS_MOUNT", "P:")
CACHE = Path(os.path.expandvars(r"%LOCALAPPDATA%\panshfs\cache"))
TMP = Path(os.path.expandvars(r"%LOCALAPPDATA%\panshfs\tmp"))
LOG = Path(os.path.expandvars(r"%LOCALAPPDATA%\panshfs\tray.log"))

logging.basicConfig(filename=str(LOG), level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
_proc: subprocess.Popen | None = None


def mounted() -> bool:
    return os.path.exists(MOUNT + "\\")


def pythonw() -> str:
    candidate = Path(sys.executable).with_name("pythonw.exe")
    return str(candidate if candidate.exists() else Path(sys.executable))


def start_fs(icon=None, item=None) -> None:
    global _proc
    if mounted():
        return
    if _proc and _proc.poll() is None:
        return
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    console = LOG.parent / "fs-console.log"
    with open(console, "ab") as out:
        _proc = subprocess.Popen(
            [pythonw(), str(FS_SCRIPT)],
            cwd=str(ROOT),
            creationflags=flags,
            stdout=out,
            stderr=out,
        )
    for _ in range(60):
        if mounted():
            break
        time.sleep(0.25)
    logging.info("mount requested, mounted=%s", mounted())
    if icon:
        icon.notify("P: 已挂载" if mounted() else "挂载失败，见 panshfs.log", "PanshFS")


def stop_fs(icon=None, item=None) -> None:
    global _proc
    if _proc and _proc.poll() is None:
        _proc.terminate()
        try:
            _proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            _proc.kill()
    _proc = None
    logging.info("unmounted")
    if icon:
        icon.notify("P: 已卸载", "PanshFS")


def open_drive(icon=None, item=None) -> None:
    if mounted():
        os.startfile(MOUNT + "\\")


def open_web(icon=None, item=None) -> None:
    webbrowser.open("https://yunpan.tongji.edu.cn")


def clear_cache(icon=None, item=None) -> None:
    for directory in (CACHE, TMP):
        if directory.exists():
            shutil.rmtree(directory, ignore_errors=True)
        directory.mkdir(parents=True, exist_ok=True)
    logging.info("cache cleared")
    if icon:
        icon.notify("缓存已清空", "PanshFS")


def share_link(icon=None, item=None) -> None:
    import tkinter as tk
    from tkinter import simpledialog

    root = tk.Tk()
    root.withdraw()
    path = simpledialog.askstring("分享链接", "云端路径或 P:\\...（文件/文件夹）：", parent=root)
    if not path:
        root.destroy()
        return
    days = simpledialog.askinteger("分享链接", "有效期（天）：", initialvalue=7, parent=root)
    root.destroy()
    try:
        from pansh_share import create

        link_id = create(path, days or 7, "")
        url = f"https://yunpan.tongji.edu.cn/link/{link_id}"
        root = tk.Tk()
        root.withdraw()
        root.clipboard_clear()
        root.clipboard_append(url)
        root.update()
        root.destroy()
        if icon:
            icon.notify("链接已复制到剪贴板", "PanshFS")
    except Exception as exc:  # noqa: BLE001
        logging.exception("share link failed")
        if icon:
            icon.notify(f"创建失败：{exc}", "PanshFS")


def make_icon() -> Image.Image:
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((4, 4, 60, 60), radius=12, fill=(30, 110, 220, 255))
    try:
        font = ImageFont.truetype("arialbd.ttf", 38)
    except OSError:
        font = ImageFont.load_default()
    draw.text((21, 10), "P", fill=(255, 255, 255, 255), font=font)
    return image


def main() -> None:
    mutex = ctypes.windll.kernel32.CreateMutexW(None, False, ctypes.c_wchar_p("PanshFS_Tray"))
    if ctypes.windll.kernel32.GetLastError() == 183:  # ERROR_ALREADY_EXISTS
        return
    start_fs()
    menu = pystray.Menu(
        pystray.MenuItem("挂载 P:", start_fs, enabled=lambda item: not mounted()),
        pystray.MenuItem("卸载 P:", stop_fs, enabled=lambda item: mounted()),
        pystray.MenuItem("打开 P:", open_drive),
        pystray.MenuItem("打开网页版", open_web),
        pystray.MenuItem("复制分享链接…", share_link),
        pystray.MenuItem("清空缓存", clear_cache),
        pystray.MenuItem("退出", lambda icon, item: (stop_fs(), icon.stop())),
    )
    icon = pystray.Icon("panshfs", make_icon(), "PanshFS (P:)", menu)
    icon.run()


if __name__ == "__main__":
    main()
