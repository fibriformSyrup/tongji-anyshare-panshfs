<p align="center">
  <img src="docs/banner.png" alt="PanshFS banner">
</p>

<h1 align="center">PanshFS</h1>

<p align="center">
  A lightweight, open-source Windows drive for <b>Tongji AnyShare</b>.<br>
  Native Explorer access, on-demand downloads, and a share dialog — without the
  official client or its DLP hook.
</p>

<p align="center">
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-2fa84f"></a>
  <img alt="Platform: Windows 10/11" src="https://img.shields.io/badge/platform-Windows%2010%2F11-0b3d91">
  <img alt="Python 3.11" src="https://img.shields.io/badge/python-3.11-0b3d91">
</p>

## Why

The official AnyShare client mounts a drive but also installs a global DLP hook
that injects into every GUI process (and has crashed Windows Terminal on some
machines). PanshFS takes a different route:

- WinFsp user-mode filesystem → a real `P:` drive with native Explorer operations.
- Pansh handles login/API; PanshFS adds the drive, cache, uploads, and sharing.
- No global hooks, no extra kernel filter driver, no background agent beyond the tray.

## Screenshots

![P: in Explorer](docs/screenshots/explorer.png)

| Anonymous share | Realname share |
| --- | --- |
| ![Anonymous share](docs/screenshots/share-anonymous.png) | ![Realname share](docs/screenshots/share-realname.png) |

## How it works

```
Explorer / any Win32 app
        |  CreateFile / ReadFile / FindFirstFile ...
        v
WinFsp kernel driver  ->  PanshFS (Python, user mode)
        |                       |
        |                       +- metadata: /efast/v1 (getinfobypath, dir/list)
        |                       +- reads: pre-signed S3 URL, HTTP Range
        |                       +- writes: temp file -> single/multipart upload
        |                       +- shares: /shared-link/v1 + /eacp/v1
        v
Tongji AnyShare (yunpan.tongji.edu.cn)
```

## Features

- `P:` read/write drive; on-demand downloads; HTTP Range for large files.
- Single-request uploads under 5 GiB; 200 MiB multipart above.
- Tray: mount/unmount, open the drive/web UI, share, clear cache.
- Share dialog:
  - 共享给任意用户 (anonymous, external): password, preview/download/upload.
  - 共享给指定用户 (realname, org-internal): user search and department tree,
    uniform permission tier.
  - Expiry: 1 / 7 / 30 days, permanent, or a custom date.
- Explorer context menu on `P:\` files and folders (classic "Show more options").
- Links are verified before being returned; `202` approval is reported.

## Requirements

- Windows 10/11 x64
- [WinFsp](https://winfsp.dev/) 2.2+ (driver; GPLv3 with FLOSS exception)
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

Optional Explorer verb:

```powershell
powershell -ExecutionPolicy Bypass -File install-share-menu.ps1
```

Remove it with `uninstall-share-menu.ps1`.

## Run

```bash
python panshfs.py          # foreground
pythonw panshfs_tray.py    # tray
```

Autostart: `create-startup.ps1` adds a Startup shortcut for the tray.

## Share

- Right-click a file/folder on `P:` -> Show more options -> **PanshFS 分享…**
- Or tray -> **分享…**
- Or CLI:

```bash
python pansh_share.py "P:\file.zip" --days 7
python pansh_share.py "P:\file.zip" --permanent --password 1234
python pansh_share.py "P:\file.zip" --realname --to department:<id> --days 30
python pansh_share.py --delete <link_id>
```

## Troubleshooting

- **WinFsp not found**: install WinFsp 2.2+ and reboot if needed.
- **401 / login errors**: run `python -m pansh --profile tongji login` again.
- **Context menu missing**: it lives under **Show more options** on Windows 11.
  If it is absent, re-run the installer with `-NoScope` (the dialog still rejects
  non-P: paths).
- **Share returns "not active"**: campus throttling or approval; wait a minute or
  check the web UI. A `202` means approval was submitted.
- **Large file write is slow**: the upload API replaces the whole file; the first
  write-open downloads it.

## Development

```
pansh_api.py        Pansh API client + auth refresh
pansh_share.py      share-link API layer + CLI
panshfs.py          WinFsp filesystem (P:)
panshfs_tray.py     system tray
share_dialog.py     standalone share dialog
make_icon.py        icon generator
install-share-menu.ps1 / uninstall-share-menu.ps1
```

## Branding

Logo: [docs/logo.svg](docs/logo.svg) / [docs/logo.png](docs/logo.png).
Banner: [docs/banner.png](docs/banner.png). Prompts:
[docs/branding-prompts.md](docs/branding-prompts.md). The app icon
`panshfs.ico` is generated from the same mark.

## License

MIT — see [LICENSE](LICENSE).

Dependencies: WinFsp (GPLv3, installed separately), winfspy (BSD), Pansh (MIT),
pystray (LGPLv3, runtime), httpx (BSD-3-Clause), Pillow (HPND).

## Disclaimer

Unofficial, not affiliated with or endorsed by Tongji University or AISHU. Use at
your own risk and comply with your organization's data-security policies; do not
use it to bypass DLP controls for protected documents.

## Credits

- [Pansh / PanCLI](https://github.com/Fucov/PanCLI) — AnyShare API and login.
- [WinFsp](https://github.com/winfsp/winfsp) — Windows filesystem framework.
