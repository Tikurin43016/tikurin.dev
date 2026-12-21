# tikurin.dev

tikurin（tikurin43016）の個人サイト。HTML・CSS・JavaScriptだけの静的サイトで、ビルド手順はありません。

## 構成

- `public/` — Cloudflare Workers の静的アセットとして配信するファイル（`wrangler.jsonc` の `assets.directory`）
  - `index.html` — サイト本体（CSS・JavaScript をインラインで含む1ファイル）
  - `404.html` — 存在しないURLへの応答（`assets.not_found_handling` = `"404-page"`）
- `index.html` — `public/index.html` と同じ内容のコピー（リポジトリルート用。片方を更新したらもう片方も同期してください）
- `wrangler.jsonc` — Cloudflare Workers の設定

## ローカルで確認する

```sh
python3 -m http.server 8000 --directory public
# → http://localhost:8000/ をブラウザで開く
```

Cloudflare Workers 側の挙動（404ページの配信など）まで確認するには:

```sh
npx wrangler dev
```

## 公開する

```sh
npx wrangler deploy
```

`public/` 内のファイルがそのまま配信されます。ビルドは不要です。
