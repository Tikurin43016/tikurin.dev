# tikurin.dev

tikurin の個人サイト。ビルド工程はなく、`public/` がそのまま配信されます。外部のフォント、解析タグ、JavaScriptは使っていません。

## ファイル

- `public/index.html` — トップ（作品・作り方・記録・連絡）
- `public/works/nitocbus/index.html` — NITOCバスナビの制作記録
- `public/404.html` — 存在しないURLの応答（`not_found_handling: "404-page"` で配信）
- `public/assets/site.css` — 全ページ共通のスタイル。色と字組みは冒頭の `:root` にまとめています
- `public/assets/favicon.svg` — アイコン
- `public/_headers` — CSPなどのセキュリティヘッダー
- `public/robots.txt` / `public/sitemap.xml` — 検索向けの設定
- `wrangler.jsonc` — Cloudflare Workers の静的アセット設定

## 確認

```sh
python3 -m http.server 4173 --directory public
```

`http://localhost:4173/` と `http://localhost:4173/works/nitocbus/` を開きます。この簡易サーバーは `public/404.html` とセキュリティヘッダーを再現しないため、その2つは Wrangler で確認します。

```sh
npx wrangler dev
```

存在しないURLを開き、404ページが返ることと、応答ヘッダーに CSP が付くことを見ます。

## 公開

```sh
npx wrangler deploy
```

## 編集するとき

- 文言は各HTMLに直接書いています。共通部分（ヘッダー、フッター、`<head>`）を変えるときは3ページとも直します。
- 色、書体、余白は `public/assets/site.css` の `:root` で変えます。暗い配色は `prefers-color-scheme: dark` のブロックです。
- ページを増やすときは、`<link rel="canonical">`、`sitemap.xml`、ヘッダーの目次を合わせて更新します。
- 最終更新日は各ページのフッターにあります。
