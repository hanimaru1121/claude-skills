import { loadFont as loadSans } from "@remotion/google-fonts/NotoSansJP";
import { loadFont as loadSerif } from "@remotion/google-fonts/NotoSerifJP";
import type { CSSProperties } from "react";

// 色は依頼元のサイトや資料に合わせて書き換える（文言・案内役は brand.ts）
export const C = {
  bg: "#f7f5f2",
  paper: "#ffffff",
  ink: "#2a2522",
  inkSoft: "#5c554f",
  inkFaint: "#8a8279",
  accent: "#7a4550",
  accentLine: "#c9a8ae",
  hl: "#ede4e6",
  border: "#ddd6ce",
  borderDark: "#c4bbb0",
  warn: "#8f4a28",
  warnBg: "#faf3ed",
  warnBorder: "#e8d0c0",
  okBg: "#eef5f0",
  okText: "#2d6a42",
  ngBg: "#faf0ec",
  ngText: "#8f3a28",
  waitBg: "#faf6ec",
  waitText: "#7a5a18",
  navy: "#1b3a5c",
  navySoft: "#33587f",
};

const sans = loadSans("normal", { weights: ["400", "500", "700"], subsets: ["japanese", "latin"] });
const serif = loadSerif("normal", { weights: ["600", "700"], subsets: ["japanese", "latin"] });

export const SANS = `${sans.fontFamily}, "Hiragino Sans", sans-serif`;
export const SERIF = `${serif.fontFamily}, "Hiragino Mincho ProN", serif`;

/** 日本語を文節単位で折り返し、行の長さをそろえる（要素に lang="ja" を付けて使う） */
export const JA_WRAP = { wordBreak: "auto-phrase", textWrap: "balance" } as unknown as CSSProperties;

export const W = 1080;
export const H = 1920;
export const PAD = 84;
export { BRAND } from "./brand";
import { BRAND } from "./brand";
export const TOTAL_EPISODES = BRAND.totalEpisodes;
