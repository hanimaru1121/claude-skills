import { EpisodeShell, type SceneMap } from "../components/EpisodeShell";
import { buildTimeline, type Narration, type Timings } from "./timeline";

/** 台本・音声の長さ・シーンから1話分を組み立てる。音声が全文そろっていなければ complete=false（Root で登録しない） */
export function defineEpisode(ep: string, narrationJson: unknown, timings: Timings, scenes: SceneMap) {
  const narration = narrationJson as Narration;
  const complete = narration.lines.every((l) => l.id in timings.lines);
  const timeline = buildTimeline(narration, timings, { draft: !complete });
  const Component: React.FC = () => <EpisodeShell ep={ep} narration={narration} timeline={timeline} scenes={scenes} />;

  // 見た目確認用：音声なし・文字数から見積もった長さで流す（音声生成の前にレイアウト崩れを見つけるため）
  const estimated: Timings = { lines: Object.fromEntries(narration.lines.map((l) => [l.id, { duration: l.tts.length * 0.14, hash: "" }])) };
  const previewTimeline = buildTimeline(narration, estimated);
  const Preview: React.FC = () => <EpisodeShell ep={ep} narration={narration} timeline={previewTimeline} scenes={scenes} silent />;

  const id = ep.startsWith("ep") ? `Ep${ep.slice(2)}` : ep[0].toUpperCase() + ep.slice(1);
  return { id, ep, narration, timeline, complete, Component, previewTimeline, Preview };
}
