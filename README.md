# panshfs

Windows drive backed by Tongji AnyShare, via the Pansh API and WinFsp.
No AnyShare client, no DLP hook.

## Prerequisites

- WinFsp 2.2+ driver (already installed on this machine)
- Python 3.11
- Pansh CLI logged in:

```bash
python -m pansh --profile tongji login
```

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
python panshfs.py
```

Mounts `P:` (override with `PANSHFS_MOUNT`), read/write.

## Tray

```bash
pythonw panshfs_tray.py
```

Menu: mount/unmount `P:`, open the drive, open the web UI, copy a share link, clear cache.
Autostart: add a shortcut to `pythonw.exe panshfs_tray.py` in `shell:startup`.

## Behavior

- **Read**: downloads on first access into `%LOCALAPPDATA%\panshfs\cache`.
- **Write**: buffered in `%LOCALAPPDATA%\panshfs\tmp`, uploaded when the handle closes.
- **Upload**: single request under 5 GiB; multipart (200 MiB parts) above.
- **Rename / move / delete**: via the AnyShare API.
- **Token**: refreshed through `pansh whoami` on 401.
- **Log**: `%LOCALAPPDATA%\panshfs\panshfs.log`.

## Known limits

- First read of a large file downloads the whole file.
- Write-opening a large file downloads it first (the upload API replaces the whole file).
- No conflict merge; last write wins.
- The mount disappears when the process exits (no tray/autostart yet).

## Share links

`pansh_share.py` accepts cloud paths, `P:\...` paths, files and folders:

```bash
python pansh_share.py "P:\some\file.zip" --days 7
python pansh_share.py "小红帽" --password 1234
python pansh_share.py --delete <link_id>
```

Anonymous link creation can be throttled or approval-gated by the campus. If a
new link returns `record not exist` from `/api/shared-link/v1/links/<id>`, wait a
minute and retry; the web UI is the fallback.
