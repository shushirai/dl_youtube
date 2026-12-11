#!/usr/bin/env python3
"""
シンプルな YouTube ダウンローダ。
- yt-dlp をそのまま使い、複雑なフォーマット選択は行わず `bestvideo[ext=mp4]+bestaudio/best` を基本にする
- 単体 URL / テキストファイルから複数 URL の両方に対応
- cookie をファイルまたはブラウザから渡せる（bot 判定の回避用）
"""
import argparse
import os
from typing import List

import yt_dlp


def progress_hook(d):
    if d.get("status") == "finished":
        print(f"\n✅ 完了: {d.get('filename')}")
    elif d.get("status") == "downloading":
        pct = d.get("_percent_str", "??")
        eta = d.get("_eta_str", "--:--")
        print(f"\r⬇️ {pct} ETA {eta}", end="")


def load_urls(list_file: str | None, urls: List[str]) -> List[str]:
    collected = []
    if urls:
        collected.extend(urls)
    if list_file:
        if not os.path.exists(list_file):
            raise FileNotFoundError(f"URLリストファイルが見つかりません: {list_file}")
        with open(list_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                collected.append(line)
    return collected


def build_ydl_opts(args, total: int):
    out_dir = args.output
    os.makedirs(out_dir, exist_ok=True)

    fmt = args.format or f"bv*[height<={args.max_height}][ext=mp4]+ba/bv*[height<={args.max_height}]+ba/best"
    # プレイヤークライアントは基本 yt-dlp 任せ（YouTube 側の仕様変更に追従するため）。
    # 固定すると SABR 等で映像が取れなくなることがある (issue #12482)。
    player_clients = [c.strip() for c in (args.player_client or "").split(",") if c.strip()]

    opts = {
        "format": fmt,
        "outtmpl": os.path.join(out_dir, "%(title)s.%(ext)s"),
        "merge_output_format": args.merge,
        "progress_hooks": [progress_hook],
        "noplaylist": True,
        "quiet": False,
        "socket_timeout": 30,
        "fragment_retries": 5,
        "retries": 3,
        "force_ipv4": args.force_ipv4,
        "http_headers": {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        },
    }
    if player_clients:
        opts["extractor_args"] = {"youtube": {"player_client": player_clients}}

    if args.cookies_from_browser:
        # 文字列 -> (browser, None, None, None)
        if isinstance(args.cookies_from_browser, str):
            opts["cookiesfrombrowser"] = (args.cookies_from_browser, None, None, None)
        else:
            opts["cookiesfrombrowser"] = tuple(args.cookies_from_browser)
    if args.cookies:
        opts["cookiefile"] = args.cookies

    return opts


def download_all(urls: List[str], args):
    if not urls:
        print("❗ URL がありません。--urls か --list-file で指定してください。")
        return

    fmt_display = args.format or f"bv*[height<={args.max_height}][ext=mp4]+ba/bv*[height<={args.max_height}]+ba/best"
    print(f"📂 保存先: {args.output}")
    print(f"🎯 フォーマット: {fmt_display}")
    print(f"📥 件数: {len(urls)}")

    ydl_opts = build_ydl_opts(args, len(urls))
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download(urls)
        print("\n🎉 完了")
    except Exception as e:
        print(f"\n❌ エラー: {e}")


def parse_args():
    psr = argparse.ArgumentParser(description="シンプル YouTube ダウンローダ (yt-dlp)")
    psr.add_argument("urls", nargs="*", help="ダウンロードする URL をスペース区切りで指定")
    psr.add_argument("--list-file", help="URL を1行ずつ書いたテキストファイル")
    psr.add_argument("--output", default="./downloads", help="保存先ディレクトリ")
    psr.add_argument("--merge", default="mp4", help="マージ後のコンテナ拡張子")
    psr.add_argument(
        "--format",
        default=None,
        help="yt-dlp の format 指定（省略時は --max-height に基づき自動設定）",
    )
    psr.add_argument(
        "--cookies",
        help="Netscape 形式の cookie ファイルパス (例: ./cookies.txt)",
    )
    psr.add_argument(
        "--cookies-from-browser",
        nargs="+",
        help="ブラウザから cookie を自動取得 (例: chrome Default)",
    )
    psr.add_argument(
        "--player-client",
        default=None,
        help="YouTube プレイヤークライアントを指定 (例: web, tv, android_vr)。省略時は yt-dlp の既定。カンマ区切りで複数指定可",
    )
    psr.add_argument(
        "--force-ipv4",
        action="store_true",
        help="IPv4 優先で接続 (403 や接続不良時の回避策)",
    )
    psr.add_argument(
        "--max-height",
        type=int,
        default=1080,
        help="最大解像度を指定 (デフォルト: 1080)。--format を明示した場合は無視",
    )
    return psr.parse_args()


if __name__ == "__main__":
    args = parse_args()
    urls = load_urls(args.list_file, args.urls)
    download_all(urls, args)
