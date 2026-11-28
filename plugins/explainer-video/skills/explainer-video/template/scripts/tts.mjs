// ナレーションを Gemini TTS で生成し、1文ずつの wav として public/audio/<ep>/ に書き出す。
// 各文の長さは src/episodes/<ep>/timings.json に保存し、Remotion 側がシーン尺の計算に使う。
//
// narration.json の mode で生成のしかたを切り替える：
//   "line"    … 1文ずつ生成（台本が変わった文だけ作り直せる。リクエスト数＝文の数）
//   "episode" … 1話を1回で生成し、文の間に入れた <long pause> の無音で切り分ける（無料枠1日10回向け）
//
//   node scripts/tts.mjs ep01            # 変わったところだけ生成
//   node scripts/tts.mjs ep01 --force    # 全部作り直す
//   node scripts/tts.mjs ep01 --only 03  # line モードのみ：指定した文だけ
//   node scripts/tts.mjs ep01 --dry-run  # 動作確認用：API を呼ばず、文字数ぶんの仮の音（ピー音）で作る。照合も省く。
//                                          本番の前に必ず --force で作り直すこと
import { execFileSync, spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { parseArgs } from "node:util";
import { geminiKey } from "./gemini-key.mjs";
import { verifySegments } from "./verify.mjs";

const ROOT = resolve(import.meta.dirname, "..");
const DEFAULT_MODEL = "gemini-3.8-flash-tts";

const { values: opt, positionals } = parseArgs({
  allowPositionals: true,
  options: {
    force: { type: "boolean", default: false },
    only: { type: "string" },
    // episode モード：生成済みの1話分の wav から切り分けだけやり直す（リクエストを消費しない）
    "from-raw": { type: "string" },
    "dry-run": { type: "boolean", default: false },
  },
});
const ep = positionals[0];
if (!ep) throw new Error("usage: node scripts/tts.mjs <ep01> [--force] [--only 03,10]");

const epDir = join(ROOT, "src/episodes", ep);
const audioDir = join(ROOT, "public/audio", ep);
const timingsPath = join(epDir, "timings.json");
const narration = JSON.parse(readFileSync(join(epDir, "narration.json"), "utf8"));
const model = narration.model ?? DEFAULT_MODEL;
const mode = narration.mode ?? "line";
const timings = existsSync(timingsPath) ? JSON.parse(readFileSync(timingsPath, "utf8")) : { lines: {} };
mkdirSync(audioDir, { recursive: true });

const DRY = opt["dry-run"];
const key = DRY ? "" : geminiKey();

/** --dry-run 用の仮の音声：文ごとに文字数×0.14秒のピー音、文の間（<long pause>）に2秒の無音 */
function fakeSpeech(text) {
  const parts = text.split(" <long pause> ");
  const f = join(tmpdir(), `tts-dry-${process.pid}.wav`);
  const inputs = parts.flatMap((p, i) => {
    const tone = ["-f", "lavfi", "-t", String(Math.max(0.5, p.length * 0.14)), "-i", `sine=frequency=${440 + 40 * (i % 5)}:sample_rate=24000`];
    return i < parts.length - 1 ? [...tone, "-f", "lavfi", "-t", "2", "-i", "anullsrc=r=24000:cl=mono"] : tone;
  });
  const n = parts.length * 2 - 1;
  execFileSync("ffmpeg", ["-v", "error", "-y", ...inputs, "-filter_complex", `${Array.from({ length: n }, (_, i) => `[${i}:a]`).join("")}concat=n=${n}:v=0:a=1`, "-ac", "1", f]);
  const b = readFileSync(f);
  rmSync(f);
  return b;
}

async function synthesize(text) {
  if (DRY) return fakeSpeech(text);
  for (let attempt = 1; ; attempt++) {
    const res = await fetch("https://generativelanguage.googleapis.com/v1beta/interactions", {
      method: "POST",
      headers: { "x-goog-api-key": key, "Content-Type": "application/json" },
      body: JSON.stringify({
        model,
        input: [{
          type: "user_input",
          content: [{ type: "text", text, annotations: [{ type: "speech_metadata", style: narration.style }] }],
        }],
        response_format: { type: "audio" },
        generation_config: { speech_config: [{ voice: narration.voice }] },
      }),
    });
    const body = await res.json();
    const daily = JSON.stringify(body).includes("per day");
    if ((res.status === 429 && !daily) || res.status >= 500) {
      if (attempt < 5) {
        const wait = 15 * attempt;
        console.warn(`  HTTP ${res.status}、${wait}秒待って再試行 (${attempt}/4)`);
        await new Promise((r) => setTimeout(r, wait * 1000));
        continue;
      }
    }
    if (!res.ok) throw new Error(`HTTP ${res.status}: ${JSON.stringify(body).slice(0, 600)}`);
    const audio = (body.steps || [])
      .filter((s) => s.type === "model_output")
      .flatMap((s) => s.content || [])
      .filter((c) => c.type === "audio")
      .pop();
    if (!audio?.data) throw new Error(`no audio: ${JSON.stringify(body).slice(0, 600)}`);
    return Buffer.from(audio.data, "base64");
  }
}

const sha = (s) => createHash("sha1").update(s).digest("hex").slice(0, 12);
const duration = (file) =>
  Number(execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", file]).toString());
const TRIM =
  "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03," +
  "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse";

/** 無音を詰めて 48kHz モノラルで書き出し、長さ（秒）を返す */
function finalize(src, out, range) {
  const cut = range ? ["-ss", String(range[0]), "-to", String(range[1])] : [];
  execFileSync("ffmpeg", ["-v", "error", "-y", ...cut, "-i", src, "-af", TRIM, "-ar", "48000", "-ac", "1", out]);
  return Math.round(duration(out) * 1000) / 1000;
}

function saveTimings() {
  writeFileSync(timingsPath, JSON.stringify(timings, null, 2) + "\n");
}

async function lineMode() {
  const only = opt.only ? new Set(opt.only.split(",")) : null;
  for (const line of narration.lines) {
    if (only && !only.has(line.id)) continue;
    const hash = sha(`${DRY ? "dry|" : ""}${model}|${narration.voice}|${narration.style}|${line.tts}`);
    const out = join(audioDir, `${line.id}.wav`);
    if (!opt.force && timings.lines[line.id]?.hash === hash && existsSync(out)) continue;

    const raw = join(tmpdir(), `tts-${ep}-${line.id}.wav`);
    writeFileSync(raw, await synthesize(line.tts));
    timings.lines[line.id] = { duration: finalize(raw, out), hash };
    rmSync(raw);
    saveTimings();
    console.log(`${line.id}  ${timings.lines[line.id].duration.toFixed(2)}s  ${line.tts}`);
  }
}

/** 文の間の無音を探す（先頭・末尾の無音は除く） */
function silences(file, total) {
  // silencedetect の結果は stderr に出る
  const log = spawnSync("ffmpeg", ["-hide_banner", "-i", file, "-af", "silencedetect=noise=-40dB:d=0.2", "-f", "null", "-"]).stderr.toString();
  const starts = [...log.matchAll(/silence_start: ([\d.]+)/g)].map((m) => Number(m[1]));
  const ends = [...log.matchAll(/silence_end: ([\d.]+)/g)].map((m) => Number(m[1]));
  // 長い間の途中に小さな息つぎが入ると無音が2つに割れるので、0.25秒未満の途切れはつなげる
  const merged = [];
  for (const s of starts.map((st, i) => ({ start: st, end: ends[i] ?? total }))) {
    const last = merged[merged.length - 1];
    if (last && s.start - last.end < 0.25) last.end = s.end;
    else merged.push({ ...s });
  }
  return merged
    .filter((s) => s.start > 0.15 && s.end < total - 0.15)
    .map((s) => ({ ...s, len: s.end - s.start }));
}

async function episodeMode() {
  if (opt.only) throw new Error("--only は line モード専用（episode モードは1話まるごと作り直す）");
  const lines = narration.lines;
  const text = lines.map((l) => l.tts).join(" <long pause> ");
  const hash = sha(`${DRY ? "dry|" : ""}${model}|${narration.voice}|${narration.style}|${text}`);
  const upToDate = lines.every((l) => timings.lines[l.id]?.hash === hash && existsSync(join(audioDir, `${l.id}.wav`)));
  if (!opt.force && !opt["from-raw"] && upToDate) return;

  // 生成した1話分はとっておく（切り分けだけやり直すときに --from-raw で使い、リクエストを消費しない）
  const rawDir = join(ROOT, "out/raw");
  mkdirSync(rawDir, { recursive: true });
  const raw = join(rawDir, `${ep}.wav`);
  const rawMeta = join(rawDir, `${ep}.json`); // 保存した音声がどの台本のものか
  const sameRaw = existsSync(raw) && existsSync(rawMeta) && JSON.parse(readFileSync(rawMeta, "utf8")).hash === hash;
  if (opt["from-raw"]) {
    if (resolve(opt["from-raw"]) !== raw) writeFileSync(raw, readFileSync(opt["from-raw"]));
    writeFileSync(rawMeta, JSON.stringify({ hash }) + "\n");
  } else if (!opt.force && sameRaw) {
    // 切り分けで止まっただけなら、音声は作り直さない（1日の枠を使わない）
    console.log("  同じ台本の音声が保存済みなので、切り分けだけやり直します");
  } else {
    writeFileSync(raw, await synthesize(text));
    writeFileSync(rawMeta, JSON.stringify({ hash }) + "\n");
  }
  const total = duration(raw);
  const gaps = silences(raw, total);
  const problems = [];

  // 文の間の「長い間」（1秒以上）がちょうど区切りの数だけあれば、それをそのまま区切りにする。
  // 数が合わないときは「長い無音ほど区切りらしい」「各文の長さが文字数に比例する」で動的計画法で選ぶ
  const chars = lines.map((l) => l.tts.length);
  const longPauses = gaps.filter((g) => g.len >= 1.0);
  const byPauses = longPauses.length === lines.length - 1;
  const { chosen, expected } = byPauses
    ? { chosen: longPauses, expected: expectedDurations(gaps, chars, total) }
    : alignBreaks(gaps, chars, total);
  console.log(`  区切りの決め方: ${byPauses ? "長い間（1秒以上）がちょうどの数" : `文字数から推定（長い間 ${longPauses.length} 個／必要 ${lines.length - 1} 個）`}`);
  if (!chosen) problems.push(`文の区切りが足りない（無音 ${gaps.length} 個／必要 ${lines.length - 1} 個）`);

  // 各文は「前の区切りの無音の終わり」から「次の区切りの無音の始まり」まで。無音の中の息つぎはどちらにも入れない
  const segs = chosen
    ? lines.map((_, i) => [i === 0 ? 0 : chosen[i - 1].end - 0.04, i === lines.length - 1 ? total : chosen[i].start + 0.06])
    : [];
  if (chosen) {
    console.log("  区切り: " + chosen.map((g, i) => `${lines[i + 1].id}@${g.start.toFixed(2)}s(${g.len.toFixed(2)})`).join(" "));
    lines.forEach((l, i) => {
      const ratio = (segs[i][1] - segs[i][0]) / expected[i];
      if (ratio < 0.5 || ratio > 1.9) problems.push(`${l.id} の長さが文字数と合わない（${(segs[i][1] - segs[i][0]).toFixed(2)}s／予想 ${expected[i].toFixed(2)}s）`);
    });
    // 読み飛ばし・区切りのずれの検出：切り分けた各文を文字起こしして台本と照合する
    if (!problems.length && DRY) {
      console.log("  --dry-run なので文字起こしの照合は省きました（本番では省かない）");
    } else if (!problems.length) {
      try {
        problems.push(...(await verifySegments(raw, segs, lines)));
      } catch (e) {
        problems.push(`照合できなかった: ${e.message}`);
      }
    }
  }
  if (problems.length) {
    console.error(`切り分けに失敗したので保存しませんでした（生成音声は ${raw} に残してあります）`);
    console.error(problems.map((p) => `  - ${p}`).join("\n"));
    console.error(`  無音一覧: ${gaps.map((g) => `${g.start.toFixed(2)}+${g.len.toFixed(2)}`).join(", ")}`);
    process.exit(1);
  }

  lines.forEach((l, i) => {
    const out = join(audioDir, `${l.id}.wav`);
    timings.lines[l.id] = { duration: finalize(raw, out, segs[i]), hash };
    console.log(`${l.id}  ${timings.lines[l.id].duration.toFixed(2)}s  ${l.tts}`);
  });
  saveTimings();
}

/**
 * 無音の候補から文の区切りを (文の数 - 1) 個選ぶ。
 * 「長い無音ほど区切りらしい」「各文の長さが文字数に比例する」をまとめて満たす組み合わせを動的計画法で探す。
 * 選んだ結果は、文字起こしによる照合（verify.mjs）で確かめる。
 * （<long pause> が読点程度の短さになることがあるので、無音の長さだけでは決められない）
 */
/** 各文の長さの予想（1文字あたりの秒数 × 文字数） */
function expectedDurations(gaps, chars, total) {
  const longest = [...gaps].sort((a, b) => b.len - a.len).slice(0, chars.length - 1).reduce((s, g) => s + g.len, 0);
  const rate = (total - longest) / chars.reduce((s, c) => s + c, 0);
  return chars.map((c) => c * rate);
}

function alignBreaks(gaps, chars, total) {
  const n = chars.length;
  const need = n - 1;
  if (gaps.length < need) return { chosen: null, expected: [] };
  const expected = expectedDurations(gaps, chars, total);
  const segCost = (a, b, i) => (b - a <= 0.2 ? Infinity : 4 * Math.log((b - a) / expected[i]) ** 2);
  const gapCost = (g) => -Math.log(Math.min(g.len, 1.2) / 1.2);

  const m = gaps.length;
  // dp[k][j]: k 番目（0始まり）の区切りに候補 j を使ったときの最小コスト
  const dp = Array.from({ length: need }, () => new Array(m).fill(Infinity));
  const from = Array.from({ length: need }, () => new Array(m).fill(-1));
  for (let j = 0; j < m; j++) dp[0][j] = segCost(0, gaps[j].start, 0) + gapCost(gaps[j]);
  for (let k = 1; k < need; k++)
    for (let j = k; j < m; j++)
      for (let p = k - 1; p < j; p++) {
        const c = dp[k - 1][p] + segCost(gaps[p].end, gaps[j].start, k) + gapCost(gaps[j]);
        if (c < dp[k][j]) (dp[k][j] = c), (from[k][j] = p);
      }
  let best = -1;
  let bestCost = Infinity;
  for (let j = need - 1; j < m; j++) {
    const c = dp[need - 1][j] + segCost(gaps[j].end, total, n - 1);
    if (c < bestCost) (bestCost = c), (best = j);
  }
  if (best < 0 || !Number.isFinite(bestCost)) return { chosen: null, expected };
  const idx = [];
  for (let k = need - 1, j = best; k >= 0; j = from[k][j], k--) idx.unshift(j);
  return { chosen: idx.map((j) => gaps[j]), expected };
}

console.log(`${ep}: ${model} / ${narration.voice} / ${mode} モード`);
await (mode === "episode" ? episodeMode() : lineMode());
const sum = narration.lines.reduce((s, l) => s + (timings.lines[l.id]?.duration ?? 0), 0);
console.log(`ナレーション合計 ${sum.toFixed(1)}秒`);
