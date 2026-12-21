# tikurin.dev

Tikurinの個人サイト。作ったものと、アカウントをまとめている。

## 配信

`public/` をそのまま配信する（Cloudflare Workers Static Assets: `wrangler.jsonc` の `assets.directory`）。JavaScriptは使わず、HTMLとCSSのみ。

## フォント

`public/assets/fonts/` のwoff2は、このページで使う文字だけに縮めたZen Kaku Gothic New（500/700/900）とIBM Plex Mono（500）。

```sh
npm install subset-font
npm pack @expo-google-fonts/zen-kaku-gothic-new @expo-google-fonts/ibm-plex-mono
node scripts/subset-fonts.mjs /path/to/ttf/dir
```

文面を変えて新しい漢字などを使うときは、生成し直す。
