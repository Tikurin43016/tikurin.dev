# tikurin.dev

Tikurin（tikurin43016）の個人サイトです。静的な HTML / CSS / JavaScript だけで作っています。

- 制作物: [NITOCバスナビ](https://nitocbus.pages.dev/)（小山駅東口 ⇄ 小山高専のバス時刻表、非公式）
- GitHub: [@Tikurin43016](https://github.com/Tikurin43016) / X: [@tikurin43016](https://x.com/tikurin43016) / Instagram: [@tikurin43016](https://www.instagram.com/tikurin43016/)

## 構成

- `index.html` — サイト本体（リポジトリ直下のコピー。実際に配信されるのは `public/index.html`）
- `public/` — Cloudflare Workers の静的アセットとして配信するディレクトリ
  - `index.html` — サイト本体
  - `404.html` — 404 ページ
  - `_headers` — セキュリティヘッダー。CSP はインラインの script / style を SHA-256 ハッシュで許可する形にしている（本文を変えたらハッシュを再計算すること）
- `wrangler.jsonc` — Cloudflare Workers static assets の設定（`assets.directory` = `./public`）

## ローカルで見る

```sh
cd public
python3 -m http.server 8080
# ブラウザで http://localhost:8080/ を開く
```

（`_headers` は Cloudflare 側の仕組みなので、ローカルの簡易サーバーでは適用されません）

## デプロイ

```sh
npx wrangler deploy
```

Workers static assets として `public/` の中身がそのまま配信されます。
