# tikurin.dev

Tikurin（tikurin43016）の個人サイト。ターミナル画面を模した1ページ構成で、プロフィール、作品（NITOCバスナビ、このサイト）、更新履歴、リンクを載せている。

## 構成

- `public/` — 配信する静的サイト。Cloudflare Workers の静的アセット（`wrangler.jsonc` の `assets.directory`）
  - `index.html` — ページ本体
  - `assets/style.css` / `assets/main.js` — スタイルと動作（Last login 表示、exit/Reconnect、ナビの現在位置）
  - `assets/og.png` / `assets/apple-touch-icon.png` / `assets/favicon.svg` — OGP 画像とアイコン
  - `robots.txt`
- `index.html`（ルート）— GitHub Pages 向けのリダイレクト。`https://tikurin.dev/` へ移動する
- `scripts/generate-og.py` — OGP 画像とアップルタッチアイコンの生成スクリプト（依存ライブラリなし）

## ローカルで開く

```sh
python3 -m http.server 8000 --directory public
# http://localhost:8000/ を開く
```

## デプロイ

```sh
npx wrangler deploy
```

`wrangler.jsonc` の設定で `public/` を配信する。

## 画像を再生成する

```sh
python3 scripts/generate-og.py
```

`public/assets/og.png`（1200x630）と `public/assets/apple-touch-icon.png`（180x180）を書き出す。
