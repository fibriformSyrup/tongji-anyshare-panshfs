#!/usr/bin/env python3
"""Create/delete Tongji AnyShare anonymous share links.

Accepts a cloud path, a P:\\ path, or a bare name.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time

import httpx

from pansh_api import PanshAPI

BASE = "https://yunpan.tongji.edu.cn"
PROFILE = os.environ.get("PANSH_PROFILE", "tongji")
AUTH = os.path.expandvars(rf"%LOCALAPPDATA%\pansh\pansh\profiles\{PROFILE}\auth.json")


def _token() -> str:
    with open(AUTH, encoding="utf-8") as fh:
        return json.load(fh)["cached_token"]["token"]


def _api_and_remote(path: str) -> tuple[PanshAPI, str]:
    api = PanshAPI()
    home = api.home
    raw = path.strip().strip('"')
    if len(raw) >= 2 and raw[1] == ":":
        rest = raw[2:].replace("\\", "/").strip("/")
        remote = home if not rest else f"{home}/{rest}"
    else:
        raw = raw.replace("\\", "/").strip("/")
        if raw == home or raw.startswith(home + "/"):
            remote = raw
        else:
            remote = home if not raw else f"{home}/{raw}"
    return api, remote


def create(path: str, days: int = 7, password: str = "") -> str:
    api, remote = _api_and_remote(path)
    info = api.resolve(remote)
    docid = info["docid"]
    name = info.get("name") or remote.rsplit("/", 1)[-1]
    is_dir = info.get("size", 0) == -1
    expires = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "item": {
            "id": docid,
            "type": "folder" if is_dir else "file",
            "allow": ["download", "preview", "display"],
        },
        "title": name,
        "expires_at": expires,
        "password": password,
        "limited_times": -1,
    }
    resp = httpx.post(
        f"{BASE}/api/shared-link/v1/document/anonymous",
        json=payload,
        headers={"Authorization": f"Bearer {api.token}"},
        timeout=30,
    )
    resp.raise_for_status()
    link_id = resp.json()["id"]
    for attempt in range(5):
        check = httpx.get(f"{BASE}/api/shared-link/v1/links/{link_id}", timeout=20)
        if check.status_code == 200:
            break
        if attempt == 4:
            raise RuntimeError("分享链接未生效（可能触发学校限流/审批），请稍后重试")
        time.sleep(2)
    print(f"{BASE}/link/{link_id}")
    return link_id


def delete(link_id: str) -> None:
    resp = httpx.delete(
        f"{BASE}/api/shared-link/v1/document/anonymous/{link_id}",
        headers={"Authorization": f"Bearer {_token()}"},
        timeout=30,
    )
    print(resp.status_code, resp.text[:200])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", help="cloud path, P:\\\\ path, or bare name")
    ap.add_argument("--days", type=int, default=7, help="expire in N days (default 7)")
    ap.add_argument("--password", default="", help="optional link password")
    ap.add_argument("--delete", metavar="LINK_ID", help="delete an existing link")
    args = ap.parse_args()
    if args.delete:
        delete(args.delete)
    elif args.path:
        try:
            create(args.path, args.days, args.password)
        except Exception as exc:  # noqa: BLE001
            print(f"失败：{exc}", file=sys.stderr)
            sys.exit(1)
    else:
        ap.error("need a path or --delete LINK_ID")


if __name__ == "__main__":
    main()
