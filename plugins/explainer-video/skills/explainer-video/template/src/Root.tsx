import { Composition } from "remotion";
import ep01 from "./episodes/ep01";
import { FPS } from "./lib/timeline";
import { H, W } from "./theme";

// 話を足したら import してここに並べる（intro＝単発の紹介動画は episode: 0）
const EPISODES = [ep01];

export const RemotionRoot: React.FC = () => (
  <>
    {EPISODES.filter((e) => e.complete).map((e) => (
      <Composition key={e.id} id={e.id} component={e.Component} durationInFrames={e.timeline.total} fps={FPS} width={W} height={H} />
    ))}
    {/* 音声なしの見た目確認用（音声を作る前にレイアウト崩れを見つける） */}
    {EPISODES.map((e) => (
      <Composition key={`${e.id}Preview`} id={`${e.id}Preview`} component={e.Preview} durationInFrames={e.previewTimeline.total} fps={FPS} width={W} height={H} />
    ))}
  </>
);
