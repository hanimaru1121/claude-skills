// 1文ずつに切り分けた音声を Gemini にまとめて文字起こししてもらい、各クリップが台本の同じ番号の文を
// 過不足なく読んでいるかを確かめる。読み飛ばし・区切り位置のずれを検出する（TTS とは別の無料枠）。
// ※時刻を答えさせる方式はモデルによって数秒ずれたため、得意な文字起こしで照合する。
import { execFileSync } from "node:child_process";
import { readFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { geminiKey } from "./gemini-key.mjs";

// 無料枠の上限はモデルごとなので、混雑・上限のときは次々に切り替える（gemini-2.5-flash は新規ユーザー不可）
const MODELS = ["gemini-3.5-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.8-flash", "gemini-flash-latest", "gemini-3-flash-preview"];

/**
 * 案件ごとの読みの揺れ（字幕の表記 → 聞こえる読み）。照合の誤判定が出たら足す。
 * 例: [/Wi-?Fi|ワイファイ/gi, "ワイファイ"], [/LINE|ライン/g, "ライン"]
 */
const READINGS = [];

/** 照合用に読みの揺れ（記号・全角半角・$→ドル など）をならす */
const norm = (s) =>
  READINGS.reduce((t, [re, to]) => t.replace(re, to), s.normalize("NFKC").replace(/\$(\d+)/g, "$1ドル"))
    .replace(/[\s、。,.!！?？「」『』（）()・…〜~:：%％\-ー]/g, "")
    .toLowerCase();

function similarity(a, b) {
  const grams = (s) => {
    const m = new Map();
    for (let i = 0; i < s.length - 1; i++) m.set(s.slice(i, i + 2), (m.get(s.slice(i, i + 2)) ?? 0) + 1);
    return m;
  };
  const A = grams(norm(a)), B = grams(norm(b));
  let both = 0, total = 0;
  for (const [g, n] of A) both += Math.min(n, B.get(g) ?? 0);
  for (const n of A.values()) total += n;
  for (const n of B.values()) total += n;
  return total ? (2 * both) / total : 0;
}

async function transcribe(clips) {
  const key = geminiKey();
  const parts = [
    { text: `次の${clips.length}個の音声クリップを、順番どおりにそれぞれ日本語で文字起こししてください。聞こえたとおりに書き、言葉を足したり省いたりしないでください。` },
    ...clips.flatMap((c, i) => [{ text: `クリップ${i + 1}:` }, { inlineData: { mimeType: "audio/wav", data: c.toString("base64") } }]),
  ];
  const body = JSON.stringify({
    contents: [{ parts }],
    generationConfig: {
      temperature: 0,
      responseMimeType: "application/json",
      responseSchema: {
        type: "ARRAY",
        items: { type: "OBJECT", properties: { clip: { type: "INTEGER" }, text: { type: "STRING" } }, required: ["clip", "text"] },
      },
    },
  });
  let last = "";
  for (const model of MODELS) {
    for (let attempt = 1; attempt <= 3; attempt++) {
      const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
        method: "POST",
        headers: { "x-goog-api-key": key, "Content-Type": "application/json" },
        body,
      });
      const json = await res.json();
      if (res.ok) {
        const text = json.candidates?.[0]?.content?.parts?.map((p) => p.text ?? "").join("") ?? "[]";
        const out = new Array(clips.length).fill("");
        for (const r of JSON.parse(text)) if (r.clip >= 1 && r.clip <= clips.length) out[r.clip - 1] = r.text;
        console.log(`  文字起こしで照合: ${model}`);
        return out;
      }
      last = `${model} HTTP ${res.status}`;
      if (res.status !== 503 && res.status !== 429 && res.status < 500) break;
      console.warn(`  ${last}、${attempt < 3 ? "10秒待って再試行" : "次のモデルへ"}`);
      if (attempt < 3) await new Promise((r) => setTimeout(r, 10000));
    }
  }
  throw new Error(`文字起こしできなかった（${last}）`);
}

/** 切り出した音声（16kHz）を台本の各文と照合し、問題の一覧を返す（空なら OK） */
async function check(clips, lines) {
  const heard = await transcribe(clips);
  const problems = [];
  lines.forEach((l, i) => {
    const sim = (j) => (j < 0 || j >= lines.length ? 0 : Math.max(similarity(heard[i], lines[j].tts), similarity(heard[i], lines[j].caption)));
    const own = sim(i);
    const ratio = norm(heard[i]).length / Math.max(1, norm(l.tts).length);
    const neighbor = Math.max(sim(i - 1), sim(i + 1));
    if (own < 0.5 || own <= neighbor || ratio < 0.6 || ratio > 1.5)
      problems.push(`${l.id} が台本と合わない（一致度 ${own.toFixed(2)}／長さ比 ${ratio.toFixed(2)}）聞こえた内容: 「${heard[i]}」`);
  });
  return problems;
}

const toClip = (src, cut = []) => {
  const f = join(tmpdir(), `verify-${process.pid}-${Math.random().toString(36).slice(2)}.wav`);
  execFileSync("ffmpeg", ["-v", "error", "-y", ...cut, "-i", src, "-ar", "16000", "-ac", "1", f]);
  const b = readFileSync(f);
  rmSync(f);
  return b;
};

/** 1話分の音声を区間 [start, end]（秒）で切り出して照合する */
export async function verifySegments(rawWav, segs, lines) {
  return check(segs.map(([s, e]) => toClip(rawWav, ["-ss", String(s), "-to", String(e)])), lines);
}

/** 保存済みの1文ずつの音声（public/audio/<ep>/NN.wav）を照合する */
export async function verifyFiles(files, lines) {
  return check(files.map((f) => toClip(f)), lines);
}

// 保存済みの音声を確かめる: node scripts/verify.mjs ep01 ep07
if (import.meta.url === `file://${process.argv[1]}`) {
  const root = join(import.meta.dirname, "..");
  let bad = 0;
  for (const ep of process.argv.slice(2)) {
    const n = JSON.parse(readFileSync(join(root, "src/episodes", ep, "narration.json"), "utf8"));
    const problems = await verifyFiles(n.lines.map((l) => join(root, "public/audio", ep, `${l.id}.wav`)), n.lines);
    console.log(`${ep}: ${problems.length ? "NG" : "OK"}（${n.lines.length}文）`);
    for (const p of problems) console.log(`  - ${p}`);
    bad += problems.length;
  }
  process.exit(bad ? 1 : 0);
}
