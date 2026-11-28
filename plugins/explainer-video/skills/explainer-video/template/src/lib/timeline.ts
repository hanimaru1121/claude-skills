import type { PoseName } from "../components/Guide";

export const FPS = 30;
const LEAD_IN = 0.7; // 最初の文の前（タイトルが出るまでの間）
const GAP = 0.38; // 文と文の間
const SCENE_LEAD = 5; // シーンの絵を声より少し先に出すフレーム数
const OUTRO = 3.4;

export type Line = { id: string; scene: string; tts: string; caption: string; pose: PoseName };
export type Narration = {
  episode: number;
  title: string;
  next?: string;
  voice: string;
  style: string;
  lines: Line[];
  outroPose: PoseName;
};
export type Timings = { lines: Record<string, { duration: number; hash: string }> };

export type TimedLine = Line & { start: number; end: number };
export type SceneSpan = {
  key: string;
  from: number;
  duration: number;
  /** シーン内の各文の開始フレーム（シーン先頭からの相対） */
  cues: number[];
};
export type Timeline = { lines: TimedLine[]; scenes: SceneSpan[]; outroStart: number; total: number };

/** draft=true のときは音声がまだ無い文を飛ばす（見た目確認用の下書きコンポジション専用） */
export function buildTimeline(n: Narration, t: Timings, { draft = false } = {}): Timeline {
  let cursor = LEAD_IN;
  const source = draft ? n.lines.filter((l) => t.lines[l.id]) : n.lines;
  const lines = source.map((l) => {
    const d = t.lines[l.id]?.duration;
    if (d === undefined) throw new Error(`timings.json に ${l.id} がありません（npm run tts を実行）`);
    const start = Math.round(cursor * FPS);
    cursor += d + GAP;
    return { ...l, start, end: start + Math.round(d * FPS) };
  });
  const outroStart = Math.round((cursor + 0.2) * FPS);

  const groups: TimedLine[][] = [];
  for (const l of lines) {
    const last = groups[groups.length - 1];
    if (last && last[0].scene === l.scene) last.push(l);
    else groups.push([l]);
  }
  const scenes = groups.map((g, i) => {
    const from = i === 0 ? 0 : g[0].start - SCENE_LEAD;
    const to = i < groups.length - 1 ? groups[i + 1][0].start - SCENE_LEAD : outroStart;
    return { key: g[0].scene, from, duration: to - from, cues: g.map((l) => l.start - from) };
  });

  return { lines, scenes, outroStart, total: outroStart + Math.round(OUTRO * FPS) };
}
