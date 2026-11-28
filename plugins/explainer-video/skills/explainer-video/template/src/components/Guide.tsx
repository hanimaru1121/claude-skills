import { useAudioData, visualizeAudio } from "@remotion/media-utils";
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { BRAND } from "../brand";
import { clamp } from "../lib/anim";

/** ポーズ名 → 画像番号（brand.ts の guide.poses） */
export const POSES = BRAND.guide.poses;
export type PoseName = keyof typeof POSES;
export const GUIDE_ON = BRAND.guide.enabled;

export const GUIDE_H = 470; // 画面下端から立ち上がる高さ
export const GUIDE_CX = 214; // 立ち位置の中心 x

type GuideProps = { pose: PoseName; entrance?: boolean; changed?: boolean; talk?: number };

/** 話している文の音量（0〜1）に合わせて小さく弾む版。offset は音声がシーケンス内で始まるフレーム */
export const TalkingGuide: React.FC<Omit<GuideProps, "talk"> & { audio: string; offset: number }> = ({ audio, offset, ...rest }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const data = useAudioData(audio);
  let talk = 0;
  if (data && frame >= offset) {
    // 1フレームごとの音量だとガタつくので、前後2フレームを平均してなめらかにする
    const level = (fr: number) => {
      if (fr < 0) return 0;
      const bins = visualizeAudio({ fps, frame: fr, audioData: data, numberOfSamples: 16, optimizeFor: "speed" });
      return bins.slice(0, 8).reduce((s, v) => s + v, 0) / 8;
    };
    const local = frame - offset;
    const avg = [-2, -1, 0, 1, 2].reduce((s, d) => s + level(local + d), 0) / 5;
    talk = Math.min(1, avg * 6);
  }
  return <Guide {...rest} talk={talk} />;
};

/**
 * 案内役。文ごとにポーズを切り替え、切り替え時は少しつぶれて戻る。
 * - entrance: 最初の登場（下からせり上がる）
 * - changed: 直前の文とポーズが違うときだけポンと弾ませる
 */
export const Guide: React.FC<GuideProps> = ({ pose, entrance = false, changed = true, talk = 0 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rise = entrance ? spring({ frame: frame - 2, fps, config: { damping: 14, stiffness: 90 } }) : 1;
  const bounce = changed ? spring({ frame, fps, config: { damping: 9, stiffness: 220, mass: 0.6 } }) : 1;
  const t = frame / fps;

  const squashY = 1 - (1 - bounce) * 0.1 + talk * 0.012;
  const squashX = 1 + (1 - bounce) * 0.06;
  const sway = Math.sin(t * 1.3) * 0.9;
  const breathe = 1 + Math.sin(t * 2.1) * 0.006;
  const lift = interpolate(rise, [0, 1], [GUIDE_H + 60, 0], clamp) - talk * 8;

  return (
    <div
      style={{
        position: "absolute",
        left: GUIDE_CX - 260,
        width: 520,
        bottom: -18, // シート下端の切れ目を画面外に逃がす
        height: GUIDE_H,
        display: "flex",
        alignItems: "flex-end",
        justifyContent: "center",
        transformOrigin: "50% 100%",
        transform: `translateY(${lift}px) rotate(${sway}deg) scale(${squashX * breathe}, ${squashY * breathe})`,
      }}
    >
      <Img src={staticFile(`${BRAND.guide.dir}/pose-${POSES[pose]}.png`)} style={{ height: GUIDE_H, width: "auto", maxWidth: 520, objectFit: "contain", objectPosition: "bottom" }} />
    </div>
  );
};
