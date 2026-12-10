# PanshFS

A lightweight Windows drive for **Tongji AnyShare** (`yunpan.tongji.edu.cn`), built on
[WinFsp](https://winfsp.dev/) and the [Pansh](https://github.com/Fucov/PanCLI) API client.

It exposes your cloud home as `P:` with native Explorer operations (browse, open,
copy, write, rename, delete), plus a share dialog for anonymous/realname links —
without installing the official AnyShare client or its DLP hook.

## Features

- `P:` read/write drive; files are downloaded on demand, large files are served via HTTP Range.
- Uploads: single request under 5 GiB, multipart above.
- System tray: mount/unmount, open the drive, open the web UI, share, clear cache.
- Share dialog:
  - 共享给任意用户 (anonymous, external): password, preview/download/upload.
  - 共享给指定用户 (realname, org-internal): user search and department tree, uniform permission tier.
  - Expiry: 1 / 7 / 30 days, permanent, or a custom date.
- Explorer context menu on `P:\` files and folders (classic "Show more options").
- Share links are verified before being returned; `202` approval is reported instead of a dead link.

## Requirements

- Windows 10/11 x64
- [WinFsp](https://winfsp.dev/) 2.2+ (driver; installed separately, GPLv3 with FLOSS exception)
- Python 3.11
- Pansh CLI logged in:

```bash
python -m pansh --profile tongji login
```

## Install

```bash
pip install -r requirements.txt
python make_icon.py
```

Optional Explorer context menu:

```powershell
powershell -ExecutionPolicy Bypass -File install-share-menu.ps1
```

Remove it with `uninstall-share-menu.ps1`.

## Run

```bash
python panshfs.py          # mount P: in the foreground
pythonw panshfs_tray.py    # tray, suitable for autostart
```

Autostart: `create-startup.ps1` adds a Startup shortcut for the tray.

## Share

- Right-click a file/folder on `P:` → Show more options → **PanshFS 分享…**
- Or tray → **分享…**
- Or CLI:

```bash
python pansh_share.py "P:\file.zip" --days 7
python pansh_share.py "P:\file.zip" --permanent --password 1234
python pansh_share.py "P:\file.zip" --realname --to department:<id> --days 30
python pansh_share.py --delete <link_id>
```

## Notes and limitations

- Write-opening a large existing file downloads it first (the upload API replaces the whole file).
- No conflict merge; last write wins.
- The mount lives while the Python process runs; use the tray/autostart.
- Anonymous link creation may be throttled or approval-gated by the campus; a `202`
  response means the share was submitted for approval.
- The context menu appears under **Show more options** on Windows 11. If it is
  missing, re-run the installer with `-NoScope` (the dialog still rejects non-P: paths).
- Realname shares have no link password; recipients must log in to AnyShare.

## License

MIT — see [LICENSE](LICENSE).

Dependencies:

- [WinFsp](https://github.com/winfsp/winfsp) — GPLv3 with a FLOSS exception (installed separately).
- [winfspy](https://pypi.org/project/winfspy/) — BSD.
- [Pansh / PanCLI](https://github.com/Fucov/PanCLI) — MIT.
- [pystray](https://pypi.org/project/pystray/) — LGPLv3 (runtime dependency).
- [httpx](https://www.python-httpx.org/) — BSD-3-Clause.
- [Pillow](https://python-pillow.org/) — HPND.

## Disclaimer

This is an unofficial project, not affiliated with or endorsed by Tongji University
or AISHU. It uses the AnyShare web API with your own account. Use it at your own
risk and comply with your organization's data-security policies; do not use it to
bypass DLP controls for protected documents.
