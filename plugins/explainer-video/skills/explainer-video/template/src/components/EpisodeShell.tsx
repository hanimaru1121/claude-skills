import { AbsoluteFill, Html5Audio, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { clamp } from "../lib/anim";
import type { Narration, Timeline } from "../lib/timeline";
import { Background } from "./Background";
import { Caption } from "./Caption";
import { Header } from "./Header";
import { Guide, GUIDE_ON, TalkingGuide } from "./Guide";
import { Outro } from "./Outro";

export type SceneProps = { cues: number[]; duration: number };
export type SceneMap = Record<string, React.FC<SceneProps>>;

/** シーンの出口（最後の数フレームでふわっと消える）を共通で付ける */
const SceneFrame: React.FC<{ duration: number; children: React.ReactNode }> = ({ duration, children }) => {
  const f = useCurrentFrame();
  const out = interpolate(f, [duration - 9, duration], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ opacity: 1 - out, transform: `translateY(${-28 * out}px) scale(${1 - 0.02 * out})` }}>
      {children}
    </AbsoluteFill>
  );
};

export const EpisodeShell: React.FC<{ ep: string; narration: Narration; timeline: Timeline; scenes: SceneMap; silent?: boolean }> = ({
  ep,
  narration,
  timeline,
  scenes,
  silent = false,
}) => {
  const { lines, outroStart, total } = timeline;
  return (
    <AbsoluteFill>
      <Background />

      {timeline.scenes.map((s, i) => {
        const Scene = scenes[s.key];
        if (!Scene) throw new Error(`scene "${s.key}" が未定義`);
        return (
          <Sequence key={`${s.key}-${i}`} from={s.from} durationInFrames={s.duration} name={`scene:${s.key}`}>
            <SceneFrame duration={s.duration}>
              <Scene cues={s.cues} duration={s.duration} />
            </SceneFrame>
          </Sequence>
        );
      })}

      <Sequence from={outroStart} durationInFrames={total - outroStart} name="outro">
        <Outro episode={narration.episode} next={narration.next} />
      </Sequence>

      {lines.map((l, i) => {
        const until = i < lines.length - 1 ? lines[i + 1].start : outroStart;
        return (
          <Sequence key={`cap-${l.id}`} from={l.start} durationInFrames={until - l.start} name={`caption:${l.id}`}>
            <Caption text={l.caption} duration={until - l.start} />
          </Sequence>
        );
      })}

      {!silent && lines.map((l) => (
        <Sequence key={`vo-${l.id}`} from={l.start} name={`vo:${l.id}`}>
          <Html5Audio src={staticFile(`audio/${ep}/${l.id}.wav`)} />
        </Sequence>
      ))}

      {/* 案内役：文ごとにポーズを切り替え、話している間は声に合わせて弾む。最初の文は冒頭から登場させる */}
      {GUIDE_ON && lines.map((l, i) => {
        const from = i === 0 ? 0 : l.start;
        const until = i < lines.length - 1 ? lines[i + 1].start : outroStart;
        return (
          <Sequence key={`guide-${l.id}`} from={from} durationInFrames={until - from} name={`guide:${l.pose}`}>
            {silent ? (
              <Guide pose={l.pose} entrance={i === 0} changed={i === 0 || lines[i - 1].pose !== l.pose} />
            ) : (
              <TalkingGuide
                pose={l.pose}
                audio={staticFile(`audio/${ep}/${l.id}.wav`)}
                offset={l.start - from}
                entrance={i === 0}
                changed={i === 0 || lines[i - 1].pose !== l.pose}
              />
            )}
          </Sequence>
        );
      })}
      {GUIDE_ON && <Sequence from={outroStart} name={`guide:${narration.outroPose}`}>
        <Guide pose={narration.outroPose} changed={lines[lines.length - 1].pose !== narration.outroPose} />
      </Sequence>}

      <Header episode={narration.episode} />
    </AbsoluteFill>
  );
};
