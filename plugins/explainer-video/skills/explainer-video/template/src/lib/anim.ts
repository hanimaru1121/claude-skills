import type { CSSProperties } from "react";
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** delay フレーム後に 0→1（少しオーバーシュートする）バネ値 */
export function useSpring(delay = 0, config: { damping?: number; stiffness?: number; mass?: number } = {}) {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping: 13, stiffness: 120, mass: 0.8, ...config } });
}

/** delay から length フレームかけて 0→1（イーズアウト） */
export function useProgress(delay: number, length: number, easing = Easing.out(Easing.cubic)) {
  const frame = useCurrentFrame();
  return interpolate(frame, [delay, delay + length], [0, 1], { ...clamp, easing });
}

/** フック外（map の中など）で使うバネ値 */
export function springAt(frame: number, fps: number, delay: number, config: { damping?: number; stiffness?: number; mass?: number } = {}) {
  return spring({ frame: frame - delay, fps, config: { damping: 13, stiffness: 120, mass: 0.8, ...config } });
}

export const fadeUp = (p: number, dist = 48): CSSProperties => ({
  opacity: Math.min(1, Math.max(0, p)),
  transform: `translateY(${(1 - p) * dist}px)`,
});

export const pop = (p: number, from = 0.55): CSSProperties => ({
  opacity: Math.min(1, Math.max(0, p * 1.6)),
  transform: `scale(${from + (1 - from) * p})`,
});

/** SVG の線を描いていく（pathLength=1 を前提） */
export const draw = (p: number) => ({ strokeDasharray: 1, strokeDashoffset: 1 - Math.min(1, Math.max(0, p)) });

export { clamp };
