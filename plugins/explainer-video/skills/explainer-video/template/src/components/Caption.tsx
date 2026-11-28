import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp } from "../lib/anim";
import { C, JA_WRAP, SANS } from "../theme";
import { GUIDE_ON } from "./Guide";

const LEFT = GUIDE_ON ? 436 : 36; // 案内役がいるときはその右隣から
const RIGHT = 36;
const BOTTOM = 168;

/**
 * 案内役の吹き出しとして出す字幕。音を出さずに見ても内容が伝わるように常に表示する。
 * 文ごとに吹き出しがポンと出て、次の文の直前に消える。
 */
export const Caption: React.FC<{ text: string; duration: number }> = ({ text, duration }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inP = spring({ frame: f, fps, config: { damping: 15, stiffness: 200, mass: 0.6 } });
  const outP = interpolate(f, [duration - 4, duration], [1, 0], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: LEFT,
        right: RIGHT,
        bottom: BOTTOM,
        opacity: Math.min(1, inP * 1.5) * outP,
        transformOrigin: "0% 80%",
        transform: `scale(${0.88 + 0.12 * inP})`,
      }}
    >
      <div
        style={{
          position: "relative",
          padding: "28px 34px",
          minHeight: 150,
          display: "flex",
          alignItems: "center",
          background: C.paper,
          border: `3px solid ${C.accentLine}`,
          borderRadius: 30,
          boxShadow: "0 10px 34px rgba(42,37,34,0.10)",
        }}
      >
        {/* しっぽ（案内役の口元へ） */}
        {GUIDE_ON && <div
          style={{
            position: "absolute",
            left: -17,
            bottom: 46,
            width: 30,
            height: 30,
            background: C.paper,
            borderLeft: `3px solid ${C.accentLine}`,
            borderBottom: `3px solid ${C.accentLine}`,
            transform: "rotate(45deg)",
          }}
        />}
        <p
          lang="ja"
          style={{
            margin: 0,
            width: "100%",
            fontFamily: SANS,
            fontSize: 42,
            fontWeight: 500,
            lineHeight: 1.55,
            color: C.ink,
            ...JA_WRAP,
          }}
        >
          {text}
        </p>
      </div>
    </div>
  );
};
