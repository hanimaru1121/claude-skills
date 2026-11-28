// 各シーンの終わり際（要素が出そろったところ）の静止画をまとめて書き出し、1枚の一覧画像にする。
// 1回のバンドルで全話分を撮るので速い。見た目確認用。
//
//   node scripts/stills.mjs ep02 ep03        # 音声なし（見積もりの長さ）の Preview を撮る
//   node scripts/stills.mjs --final ep01     # 音声ありの本番コンポジションを撮る
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";

const ROOT = resolve(import.meta.dirname, "..");
const args = process.argv.slice(2);
const final = args.includes("--final");
const eps = args.filter((a) => !a.startsWith("--"));

// src/lib/timeline.ts と同じ計算（シーンの境目を求める）
const FPS = 30, LEAD_IN = 0.7, GAP = 0.38, SCENE_LEAD = 5;
function sceneEnds(ep) {
  const n = JSON.parse(readFileSync(join(ROOT, "src/episodes", ep, "narration.json"), "utf8"));
  const t = JSON.parse(readFileSync(join(ROOT, "src/episodes", ep, "timings.json"), "utf8"));
  let cursor = LEAD_IN;
  const lines = n.lines.map((l) => {
    const d = final ? t.lines[l.id].duration : l.tts.length * 0.14;
    const start = Math.round(cursor * FPS);
    cursor += d + GAP;
    return { ...l, start };
  });
  const outroStart = Math.round((cursor + 0.2) * FPS);
  const firsts = lines.filter((l, i) => i === 0 || lines[i - 1].scene !== l.scene);
  const frames = firsts.map((l, i) => ({
    scene: l.scene,
    frame: (i < firsts.length - 1 ? firsts[i + 1].start - SCENE_LEAD : outroStart) - 12,
  }));
  frames.push({ scene: "outro", frame: outroStart + 80 });
  return frames;
}

const serveUrl = await bundle({ entryPoint: join(ROOT, "src/index.ts") });
const outDir = join(ROOT, "out/check");
mkdirSync(outDir, { recursive: true });

for (const ep of eps) {
  const base = ep.startsWith("ep") ? `Ep${ep.slice(2)}` : ep[0].toUpperCase() + ep.slice(1);
  const id = `${base}${final ? "" : "Preview"}`;
  const composition = await selectComposition({ serveUrl, id });
  const shots = sceneEnds(ep);
  const files = [];
  for (const [i, s] of shots.entries()) {
    const output = join(outDir, `${ep}-${String(i).padStart(2, "0")}-${s.scene}.png`);
    await renderStill({ composition, serveUrl, output, frame: Math.min(s.frame, composition.durationInFrames - 1), scale: 1 / 3 });
    files.push(output);
  }
  const sheet = join(outDir, `${ep}-sheet.png`);
  const cols = 5;
  execFileSync("ffmpeg", [
    "-v", "error", "-y",
    ...files.flatMap((f) => ["-i", f]),
    "-filter_complex",
    `${files.map((_, i) => `[${i}:v]`).join("")}xstack=inputs=${files.length}:layout=${files
      .map((_, i) => `${(i % cols) === 0 ? "0" : Array.from({ length: i % cols }, () => "w0").join("+")}_${Math.floor(i / cols) === 0 ? "0" : Array.from({ length: Math.floor(i / cols) }, () => "h0").join("+")}`)
      .join("|")}:fill=white`,
    sheet,
  ]);
  console.log(`${ep}: ${files.length}枚 → ${sheet}${existsSync(sheet) ? "" : "（失敗）"}`);
}
