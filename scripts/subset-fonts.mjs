#!/usr/bin/env node
// フォントをこのページで使う文字だけに縮めて public/assets/fonts/ へ書き出す。
// 元のTTFは次で入手できる（npmレジストリ経由）:
//   npm pack @expo-google-fonts/zen-kaku-gothic-new @expo-google-fonts/ibm-plex-mono
//   tar xzf expo-google-fonts-zen-kaku-gothic-new-*.tgz
// 実行例: node scripts/subset-fonts.mjs /path/to/fontsource/dir
// 依存: subset-font（npm install subset-font）
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import subsetFont from "subset-font";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const fontsDir = process.argv[2];
if (!fontsDir) {
  console.error("TTFのあるディレクトリを引数に指定してください");
  process.exit(1);
}

// ページに実際にある文字 + かな・カナ・常用の句読号（後からの文面修正に備える）。
const html = readFileSync(join(root, "public/index.html"), "utf8");
const text = html.replace(/<[^>]*>/g, " ").replace(/\s+/g, "");
const ranges = [
  [0x20, 0x7e], // ASCII
  [0xa9, 0xa9], // ©
  [0x3000, 0x3000], // 全角スペース
  [0x3001, 0x3002], // 、。
  [0x3005, 0x3007], // 々〆〇
  [0x300c, 0x300f], // 「」『』
  [0x3010, 0x3015], // 【】〔〕
  [0x3041, 0x3096], // ひらがな
  [0x30a1, 0x30fa], // カタカナ
  [0x30fc, 0x30ff], // ー等
  [0x30fb, 0x30fb], // ・
  [0xff01, 0xff5e], // 全角英数・記号
];
let chars = [...text];
for (const [start, end] of ranges) {
  for (let cp = start; cp <= end; cp++) chars.push(String.fromCodePoint(cp));
}
const charset = [...new Set(chars)].join("");

const jobs = [
  ["ZenKakuGothicNew_500Medium.ttf", "zenkaku-500.woff2"],
  ["ZenKakuGothicNew_700Bold.ttf", "zenkaku-700.woff2"],
  ["ZenKakuGothicNew_900Black.ttf", "zenkaku-900.woff2"],
  ["IBMPlexMono_500Medium.ttf", "plexmono-500.woff2"],
];

const outDir = join(root, "public/assets/fonts");
mkdirSync(outDir, { recursive: true });

for (const [src, out] of jobs) {
  const buffer = readFileSync(join(fontsDir, src));
  const subset = await subsetFont(buffer, charset, { targetFormat: "woff2" });
  writeFileSync(join(outDir, out), subset);
  console.log(`${out}: ${(subset.length / 1024).toFixed(1)} KiB`);
}
console.log(`文字数: ${new Set(chars).size}`);
