import { AbsoluteFill, useCurrentFrame } from "remotion";
import { C } from "../theme";

/** クリーム地にゆっくり漂う淡い円。静止画に見えない程度の動きだけ付ける */
export const Background: React.FC = () => {
  const f = useCurrentFrame();
  const blobs = [
    { x: 880, y: 420, r: 420, color: C.hl, sx: 0.011, sy: 0.009, ax: 60, ay: 40 },
    { x: 140, y: 1280, r: 380, color: "#efe7dc", sx: 0.008, sy: 0.012, ax: 50, ay: 70 },
    { x: 960, y: 1650, r: 260, color: C.hl, sx: 0.013, sy: 0.007, ax: 40, ay: 30 },
  ];
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg, overflow: "hidden" }}>
      {blobs.map((b, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: b.x - b.r + Math.sin(f * b.sx + i) * b.ax,
            top: b.y - b.r + Math.cos(f * b.sy + i * 2) * b.ay,
            width: b.r * 2,
            height: b.r * 2,
            borderRadius: "50%",
            background: b.color,
            opacity: 0.75,
            filter: "blur(40px)",
          }}
        />
      ))}
    </AbsoluteFill>
  );
};
