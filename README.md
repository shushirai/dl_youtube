# YouTube 4K Downloader

YouTube 動画を **4K 優先で mp4 保存** するスクリプトです。yt-dlp を使い、単体 URL も YAML/テキストでの一括ダウンロードも扱えます。

## 前提
- Python 3.10+
- `ffmpeg` が PATH 上にあること
- 依存インストール: `pip install -r requirements.txt`

## 使い方
### 基本
- 単体 URL: `python dl_4k.py "<YouTube URL>"`
- テキストファイル: `python dl_4k.py --url_file urls.txt`
- YAML リスト: `python dl_4k.py --url_yaml urls.yaml` （エイリアス: `--urls`）
- 設定ファイルを変える: `python dl_4k.py --config custom.yaml`

### 設定 (config.yaml)
デフォルト設定は以下。任意に上書き可能です。
```yaml
output_dir: "./downloads"   # 保存先
min_height: 2160             # 4K 目安。未満しか無い場合は最大解像度にフォールバック
format: "best"              # yt-dlp format 指定。基本はこのままでOK
merge_output_format: "mp4"  # 変換後コンテナ

# bot判定を回避したい場合にのみ設定
# cookies_from_browser: "chrome"   # 文字列なら ('chrome', None, None, None) に正規化
# cookie_file: "./cookies.txt"      # Netscape 形式の cookie ファイル
```

### URL リスト例 (urls.yaml)
```yaml
urls:
  - "https://www.youtube.com/watch?v=AAAAAAA"
  - "https://www.youtube.com/watch?v=BBBBBBB"
```
`urls.txt` の場合は 1 行 1 URL で記載。

### 出力
- 既定の保存先: `downloads/`
- ファイル名: 動画タイトルに拡張子付与

## よくある警告と対処
`android/ios client https formats require a GVS PO Token...` という警告は、PO Token 未指定で HTTPS/HLS フォーマットがスキップされたことを示します。現状のスクリプトでは PO Token を外部引数で受け取っていないため、必要なら `dl_4k.py` の `extractor_args` を編集してください（`download_videos` 内）。

例: Android/iOS トークンを付与する設定例
```python
"extractor_args": {
    "youtube": {
        "player_client": extractor_clients,
        "po_token": ["android.gvs+YOUR_TOKEN", "ios.gvs+YOUR_TOKEN"],
    }
},
```
- トークンの取得方法: yt-dlp Wiki の "PO-Token-Guide" を参照
- トークンは個人情報同等なので共有しないでください

## Docker で使う場合
```bash
./build.sh  # または docker build -t yt-4k-dl .

docker run --rm -it \
  -v "$(pwd)/downloads:/app/downloads" \
  -v "$(pwd)/urls.yaml:/app/urls.yaml" \
  yt-4k-dl python dl_4k.py --url_yaml urls.yaml
```

## フォルダ構成
```
DL_YouTube/
├─ dl_4k.py
├─ config.yaml
├─ urls.yaml
├─ downloads/
├─ requirements.txt
├─ Dockerfile
├─ run.sh
└─ build.sh
```

## ヘルプ
```
python dl_4k.py -h
```
