import type { CSSProperties, ReactNode } from "react";
import { AbsoluteFill } from "remotion";
import { fadeUp, useSpring } from "../lib/anim";
import { C, JA_WRAP, PAD, SANS, SERIF } from "../theme";

/** ヘッダーと字幕の間の舞台 */
export const Stage: React.FC<{ children: ReactNode; style?: CSSProperties }> = ({ children, style }) => (
  <AbsoluteFill
    style={{
      top: 290,
      bottom: 500, // 下は案内役と字幕の場所
      left: PAD,
      right: PAD,
      width: "auto",
      height: "auto",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      gap: 40,
      ...style,
    }}
  >
    {children}
  </AbsoluteFill>
);

/** シーンの見出し（明朝＋下線はページの card-title と同じ） */
export const Heading: React.FC<{ children: ReactNode; delay?: number; size?: number }> = ({ children, delay = 0, size = 72 }) => {
  const p = useSpring(delay, { damping: 18 });
  return (
    <h2
      lang="ja"
      style={{
        margin: 0,
        fontFamily: SERIF,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.35,
        color: C.ink,
        textAlign: "center",
        ...JA_WRAP,
        ...fadeUp(p),
      }}
    >
      {children}
    </h2>
  );
};

export type Tone = "neutral" | "accent" | "ok" | "ng" | "wait" | "warn";
export const TONES: Record<Tone, { bg: string; fg: string; border: string }> = {
  neutral: { bg: C.paper, fg: C.ink, border: C.border },
  accent: { bg: C.accent, fg: "#fff", border: C.accent },
  ok: { bg: C.okBg, fg: C.okText, border: "#c5dcc9" },
  ng: { bg: C.ngBg, fg: C.ngText, border: "#ecc9bd" },
  wait: { bg: C.waitBg, fg: C.waitText, border: "#eadcb4" },
  warn: { bg: C.warnBg, fg: C.warn, border: C.warnBorder },
};

export const Chip: React.FC<{ children: ReactNode; tone?: Tone; size?: number; style?: CSSProperties }> = ({
  children,
  tone = "neutral",
  size = 42,
  style,
}) => {
  const t = TONES[tone];
  return (
    <span
      style={{
        display: "inline-flex",
        alignItems: "center",
        gap: 12,
        padding: `${size * 0.3}px ${size * 0.6}px`,
        borderRadius: 999,
        background: t.bg,
        color: t.fg,
        border: `2px solid ${t.border}`,
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.3,
        whiteSpace: "nowrap",
        ...style,
      }}
    >
      {children}
    </span>
  );
};

export const Card: React.FC<{ children: ReactNode; style?: CSSProperties; tone?: Tone }> = ({ children, style, tone = "neutral" }) => {
  const t = TONES[tone];
  return (
    <div
      style={{
        background: tone === "neutral" ? C.paper : t.bg,
        border: `2px solid ${t.border}`,
        borderRadius: 24,
        boxShadow: "0 12px 40px rgba(42,37,34,0.07)",
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const Note: React.FC<{ children: ReactNode; style?: CSSProperties }> = ({ children, style }) => (
  <p lang="ja" style={{ margin: 0, fontFamily: SANS, fontSize: 30, color: C.inkFaint, textAlign: "center", ...JA_WRAP, ...style }}>
    {children}
  </p>
);
