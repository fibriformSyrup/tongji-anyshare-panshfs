#!/usr/bin/env python3
"""Create/delete Tongji AnyShare anonymous share links via the web shared-link API.

Usage:
  python pansh_share.py "remote/path/name" [--days 7] [--password ""]
  python pansh_share.py --delete <link_id>
"""
import argparse
import datetime as dt
import json
import os
import subprocess
import sys

import httpx

BASE = "https://yunpan.tongji.edu.cn"
PROFILE = os.environ.get("PANSH_PROFILE", "tongji")
AUTH = os.path.expandvars(rf"%LOCALAPPDATA%\pansh\pansh\profiles\{PROFILE}\auth.json")


def token() -> str:
    with open(AUTH, encoding="utf-8") as fh:
        return json.load(fh)["cached_token"]["token"]


def stat(path: str) -> tuple[str, str, str]:
    out = subprocess.check_output(
        [sys.executable, "-m", "pansh", "--profile", PROFILE, "--plain", "--no-color", "stat", path, "--json"],
        text=True,
        encoding="utf-8",
    )
    data = json.loads(out[out.index("{"):])
    res = data.get("resource") or data.get("metadata") or {}
    return res["docid"], res.get("name") or path.rstrip("/").split("/")[-1], res.get("type", "file")


def create(path: str, days: int, password: str) -> str:
    docid, name, kind = stat(path)
    expires = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    payload = {
        "item": {
            "id": docid,
            "type": "folder" if kind == "folder" else "file",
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
        headers={"Authorization": f"Bearer {token()}"},
        timeout=30,
    )
    resp.raise_for_status()
    link_id = resp.json()["id"]
    print(f"{BASE}/link/{link_id}")
    return link_id


def delete(link_id: str) -> None:
    resp = httpx.delete(
        f"{BASE}/api/shared-link/v1/document/anonymous/{link_id}",
        headers={"Authorization": f"Bearer {token()}"},
        timeout=30,
    )
    print(resp.status_code, resp.text[:200])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("path", nargs="?", help="remote path (relative to cloud home)")
    ap.add_argument("--days", type=int, default=7, help="expire in N days (default 7)")
    ap.add_argument("--password", default="", help="optional link password")
    ap.add_argument("--delete", metavar="LINK_ID", help="delete an existing link")
    args = ap.parse_args()
    if args.delete:
        delete(args.delete)
    elif args.path:
        create(args.path, args.days, args.password)
    else:
        ap.error("need a path or --delete LINK_ID")


if __name__ == "__main__":
    main()
