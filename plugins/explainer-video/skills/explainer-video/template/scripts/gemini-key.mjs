// Gemini API キーを読む。環境変数 GEMINI_API_KEY → ~/.config/gemini/api_key の順。
// 無ければ用意のしかたを出して止まる（キーの値は表示しない）。
import { existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export function geminiKey() {
  const file = join(homedir(), ".config/gemini/api_key");
  const key = (process.env.GEMINI_API_KEY || (existsSync(file) ? readFileSync(file, "utf8") : "")).trim();
  if (!key) {
    console.error(
      [
        "Gemini API キーが見つかりません。",
        "  1) https://aistudio.google.com/apikey でキーを作る（課金を紐付けないプロジェクトなら無料枠）",
        "  2) どちらかで渡す：",
        "     ・ファイル ~/.config/gemini/api_key に1行で保存して chmod 600",
        "     ・環境変数 GEMINI_API_KEY",
        "  音声を作らずに流れだけ試すなら --dry-run を付ける（キー不要・仮の音）。",
      ].join("\n"),
    );
    process.exit(2);
  }
  return key;
}
