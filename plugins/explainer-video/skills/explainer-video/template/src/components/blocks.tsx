/**
 * 各話で使い回すシーンの部品。台本の各文（cues）に合わせて、要素ごとに出るタイミングを `at`（シーン内の何文目か）で指定する。
 * アイコンは絵文字をバッジに入れて使う。
 */
import type { CSSProperties, ReactNode } from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp, draw, fadeUp, pop, springAt } from "../lib/anim";
import { C, JA_WRAP, SANS, SERIF } from "../theme";
import type { SceneProps } from "./EpisodeShell";
import { Card, Chip, Heading, Note, Stage, TONES, type Tone } from "./ui";

/** シーン内 i 文目が始まる少し前のフレーム */
const cueAt = (cues: number[], i = 0) => Math.max(0, (cues[Math.min(i, cues.length - 1)] ?? 0) - 4);

/** 今どの文を話しているか（シーン内の番号） */
const activeCue = (cues: number[], frame: number) => cues.reduce((acc, c, i) => (frame >= c - 4 ? i : acc), 0);

const useAnim = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return { frame, sp: (delay: number, config?: Parameters<typeof springAt>[3]) => springAt(frame, fps, delay, config) };
};

export const Emoji: React.FC<{ e: string; size?: number; ring?: boolean; style?: CSSProperties }> = ({ e, size = 110, ring = true, style }) => (
  <div
    style={{
      width: size,
      height: size,
      flexShrink: 0,
      borderRadius: "50%",
      background: ring ? C.paper : "transparent",
      border: ring ? `3px solid ${C.accentLine}` : "none",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontSize: size * 0.54,
      lineHeight: 1,
      ...style,
    }}
  >
    {e}
  </div>
);

const Text: React.FC<{ children: ReactNode; size: number; weight?: number; color?: string; style?: CSSProperties; serif?: boolean }> = ({
  children,
  size,
  weight = 700,
  color = C.ink,
  style,
  serif,
}) => (
  <div lang="ja" style={{ fontFamily: serif ? SERIF : SANS, fontSize: size, fontWeight: weight, color, lineHeight: 1.35, ...JA_WRAP, ...style }}>
    {children}
  </div>
);

export type CalloutSpec = { emoji: string; text: ReactNode; sub?: ReactNode; tone?: Tone; at?: number; /** 文の頭からさらに遅らせるフレーム数 */ delay?: number };

/** 補足の強調カード（注意・ポイント） */
export const Callout: React.FC<{ spec: CalloutSpec; cues: number[] }> = ({ spec, cues }) => {
  const { sp } = useAnim();
  const p = sp(cueAt(cues, spec.at ?? 0) + (spec.delay ?? 0), { damping: 12 });
  const t = TONES[spec.tone ?? "neutral"];
  return (
    <Card
      tone={spec.tone === "accent" ? "neutral" : spec.tone}
      style={{
        width: 900,
        padding: "26px 34px",
        display: "flex",
        alignItems: "center",
        gap: 26,
        border: `3px solid ${spec.tone && spec.tone !== "neutral" ? t.fg : C.accent}`,
        ...pop(p, 0.7),
      }}
    >
      <Emoji e={spec.emoji} size={92} />
      <div style={{ flex: 1 }}>
        <Text size={40} color={spec.tone && spec.tone !== "neutral" && spec.tone !== "accent" ? t.fg : C.ink}>
          {spec.text}
        </Text>
        {spec.sub && (
          <Text size={28} weight={500} color={C.inkSoft} style={{ marginTop: 6 }}>
            {spec.sub}
          </Text>
        )}
      </div>
    </Card>
  );
};

/** 各話のタイトル */
export const TitleBlock: React.FC<
  SceneProps & { ep: number; chip?: string; title: string[]; accent?: number; sub: string; emojis?: string[]; extra?: ReactNode }
> = ({
  ep,
  chip,
  title,
  accent = title.length - 1,
  sub,
  emojis = [],
  extra,
}) => {
  const { frame, sp } = useAnim();
  return (
    <Stage style={{ gap: 30 }}>
      <Chip tone="accent" size={40} style={pop(sp(2))}>
        {chip ?? `第${ep}話`}
      </Chip>
      <h1 lang="ja" style={{ margin: 0, fontFamily: SERIF, fontWeight: 700, textAlign: "center", lineHeight: 1.2 }}>
        {title.map((t, i) => {
          const big = i === accent;
          const size = Math.min(big ? 168 : 112, Math.floor(880 / t.length));
          return (
            <div key={i} style={{ fontSize: size, color: big ? C.accent : C.ink, ...fadeUp(sp(6 + i * 6, { damping: big ? 12 : 18 }), big ? 70 : 48) }}>
              {t}
            </div>
          );
        })}
      </h1>
      <p lang="ja" style={{ margin: 0, fontFamily: SANS, fontSize: 40, color: C.inkSoft, ...JA_WRAP, ...fadeUp(sp(20, { damping: 18 }), 24) }}>
        {sub}
      </p>
      {extra ?? (
        <div style={{ display: "flex", gap: 44, marginTop: 30 }}>
          {emojis.map((e, i) => (
            <Emoji
              key={e}
              e={e}
              size={170}
              style={{ ...pop(sp(22 + i * 6, { damping: 10 }), 0.3), translate: `0 ${Math.sin(frame / 14 + i * 1.7) * 8}px` }}
            />
          ))}
        </div>
      )}
    </Stage>
  );
};

/** 大きな数字（0 から数え上げる）。ring で円のゲージを付ける */
export const BigNumber: React.FC<
  SceneProps & {
    heading?: ReactNode;
    value: number;
    prefix?: string;
    suffix?: string;
    unit?: ReactNode;
    unitTone?: Tone;
    ring?: boolean;
    chips?: { text: string; tone?: Tone; at?: number }[];
    note?: string;
    callout?: CalloutSpec;
  }
> = ({ cues, heading, value, prefix = "", suffix = "", unit, unitTone, ring = true, chips = [], note, callout }) => {
  const { frame, sp } = useAnim();
  const count = interpolate(frame, [4, 40], [0, value], { ...clamp, easing: Easing.out(Easing.cubic) });
  const shown = Number.isInteger(value) ? Math.round(count) : Math.round(count * 10) / 10;
  const R = 220;
  // 円の内側（約380px）に「数字＋単位」が収まる大きさにする
  const em = String(value).length * 0.6 + [...suffix].length * 0.37 + [...prefix].length * 0.55;
  const numSize = Math.min(230, Math.floor((ring ? 370 : 760) / em));
  const numberEl = (
    <div style={{ display: "flex", alignItems: "baseline", justifyContent: "center", fontFamily: SERIF, fontWeight: 700, color: C.accent, lineHeight: 1 }}>
      {prefix && <span style={{ fontSize: numSize * 0.55 }}>{prefix}</span>}
      <span style={{ fontSize: numSize, fontVariantNumeric: "tabular-nums" }}>{shown}</span>
      {suffix && <span style={{ fontSize: numSize * 0.36, marginLeft: 6 }}>{suffix}</span>}
    </div>
  );
  return (
    <Stage style={{ gap: 34 }}>
      {heading && <Heading size={62}>{heading}</Heading>}
      {ring ? (
        <div style={{ position: "relative", width: R * 2 + 40, height: R * 2 + 40, ...pop(sp(0, { damping: 16 }), 0.8) }}>
          <svg width={R * 2 + 40} height={R * 2 + 40} style={{ position: "absolute", inset: 0, transform: "rotate(-90deg)" }}>
            <circle cx={R + 20} cy={R + 20} r={R} stroke={C.border} strokeWidth="18" fill={C.paper} />
            <circle
              cx={R + 20}
              cy={R + 20}
              r={R}
              stroke={C.accent}
              strokeWidth="18"
              fill="none"
              strokeLinecap="round"
              pathLength={1}
              {...draw(interpolate(frame, [4, 44], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) }))}
            />
          </svg>
          <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center" }}>{numberEl}</div>
        </div>
      ) : (
        <div style={pop(sp(0, { damping: 12 }), 0.5)}>{numberEl}</div>
      )}
      {unit && (
        <Text size={50} color={unitTone ? TONES[unitTone].fg : C.ink} style={{ textAlign: "center", ...fadeUp(sp(26), 24) }}>
          {unit}
        </Text>
      )}
      {chips.length > 0 && (
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 18 }}>
          {chips.map((c, i) => (
            <Chip key={c.text} tone={c.tone} size={38} style={pop(sp(cueAt(cues, c.at ?? 0) + 34 + i * 6))}>
              {c.text}
            </Chip>
          ))}
        </div>
      )}
      {note && <Note style={fadeUp(sp(50, { damping: 18 }), 16)}>{note}</Note>}
      {callout && <Callout spec={callout} cues={cues} />}
    </Stage>
  );
};

export type RowSpec = { emoji?: string; title: ReactNode; sub?: ReactNode; value?: ReactNode; tone?: Tone; at?: number };

/** 項目のリスト。focus=true なら、いま話している文に対応する行を強調する */
export const Rows: React.FC<SceneProps & { heading: ReactNode; rows: RowSpec[]; focus?: boolean; note?: string; callout?: CalloutSpec }> = ({
  cues,
  heading,
  rows,
  focus = false,
  note,
  callout,
}) => {
  const { frame, sp } = useAnim();
  const spoken = activeCue(cues, frame);
  const active = Math.max(0, ...rows.map((r) => r.at ?? 0).filter((a) => a <= spoken));
  const perCue: Record<number, number> = {};
  return (
    <Stage style={{ gap: 24 }}>
      <Heading size={60}>{heading}</Heading>
      {rows.map((r, i) => {
        const at = r.at ?? 0;
        const order = (perCue[at] = (perCue[at] ?? -1) + 1);
        const p = sp(cueAt(cues, at) + (at === 0 ? 10 : 0) + order * 7, { damping: 14 });
        const t = TONES[r.tone ?? "neutral"];
        const dim = focus && cues.length > 1 && at !== active && frame >= cueAt(cues, at) ? 0.55 : 1;
        return (
          <Card
            key={i}
            tone={r.tone}
            style={{
              width: 900,
              padding: "22px 30px",
              display: "flex",
              alignItems: "center",
              gap: 24,
              opacity: Math.min(1, p * 1.6) * dim,
              transform: `translateX(${(1 - p) * 110}px)`,
              boxShadow: focus && at === active ? "0 16px 44px rgba(42,37,34,0.13)" : undefined,
            }}
          >
            {r.emoji && <Emoji e={r.emoji} size={84} />}
            <div style={{ flex: 1, minWidth: 0 }}>
              <Text size={36} color={r.tone && r.tone !== "neutral" ? t.fg : C.ink}>
                {r.title}
              </Text>
              {r.sub && (
                <Text size={26} weight={500} color={C.inkFaint} style={{ marginTop: 4 }}>
                  {r.sub}
                </Text>
              )}
            </div>
            {r.value && (
              <Text size={40} color={r.tone && r.tone !== "neutral" ? t.fg : C.accent} style={{ flexShrink: 0, textAlign: "right", maxWidth: 380 }}>
                {r.value}
              </Text>
            )}
          </Card>
        );
      })}
      {note && <Note style={fadeUp(sp(cueAt(cues, 0) + 40, { damping: 18 }), 16)}>{note}</Note>}
      {callout && <Callout spec={callout} cues={cues} />}
    </Stage>
  );
};

/** チップを並べる */
export const ChipCloud: React.FC<
  SceneProps & { heading: ReactNode; chips: { text: string; emoji?: string; tone?: Tone; at?: number }[]; note?: string; callout?: CalloutSpec; size?: number }
> = ({ cues, heading, chips, note, callout, size = 42 }) => {
  const { sp } = useAnim();
  return (
    <Stage style={{ gap: 40 }}>
      <Heading size={64}>{heading}</Heading>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 20, maxWidth: 900 }}>
        {chips.map((c, i) => (
          <Chip key={c.text} tone={c.tone} size={size} style={pop(sp(cueAt(cues, c.at ?? 0) + 10 + i * 5, { damping: 11 }), 0.4)}>
            {c.emoji && <span style={{ fontSize: size * 1.1 }}>{c.emoji}</span>}
            {c.text}
          </Chip>
        ))}
      </div>
      {note && <Note style={fadeUp(sp(cueAt(cues, 0) + 40, { damping: 18 }), 16)}>{note}</Note>}
      {callout && <Callout spec={callout} cues={cues} />}
    </Stage>
  );
};

export type SideSpec = { emoji: string; title: ReactNode; big?: string; lines: { text: ReactNode; at?: number; strong?: boolean }[]; tone?: Tone; at?: number };

/** 2つを並べて比べる */
export const Versus: React.FC<SceneProps & { heading?: ReactNode; left: SideSpec; right: SideSpec; note?: { text: string; at?: number } }> = ({
  cues,
  heading,
  left,
  right,
  note,
}) => {
  const { sp } = useAnim();
  const side = (s: SideSpec, i: number) => {
    const p = sp(cueAt(cues, s.at ?? 0) + 8 + i * 8, { damping: 13 });
    const t = TONES[s.tone ?? "neutral"];
    const colored = s.tone && s.tone !== "neutral";
    return (
      <Card
        key={i}
        tone={s.tone === "accent" ? "neutral" : s.tone}
        style={{
          width: 440,
          padding: "34px 28px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 16,
          textAlign: "center",
          border: s.tone === "accent" ? `3px solid ${C.accent}` : undefined,
          opacity: Math.min(1, p * 1.6),
          transform: `translateY(${(1 - p) * 90}px)`,
        }}
      >
        <Emoji e={s.emoji} size={120} />
        <Text size={40} color={colored && s.tone !== "accent" ? t.fg : C.ink} style={{ textAlign: "center" }}>
          {s.title}
        </Text>
        {s.big && <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 130, lineHeight: 1, color: C.accent }}>{s.big}</div>}
        {s.lines.map((l, j) => (
          <Text
            key={j}
            size={32}
            weight={l.strong ? 700 : 500}
            color={l.strong && colored ? t.fg : C.inkSoft}
            style={{ textAlign: "center", ...fadeUp(sp(cueAt(cues, l.at ?? s.at ?? 0) + 14 + j * 5), 16) }}
          >
            {l.text}
          </Text>
        ))}
      </Card>
    );
  };
  return (
    <Stage style={{ gap: 36 }}>
      {heading && <Heading size={62}>{heading}</Heading>}
      <div style={{ display: "flex", gap: 32, alignItems: "stretch" }}>
        {side(left, 0)}
        {side(right, 1)}
      </div>
      {note && <Note style={{ fontSize: 32, color: C.inkSoft, ...fadeUp(sp(cueAt(cues, note.at ?? 0) + 30, { damping: 18 }), 16) }}>{note.text}</Note>}
    </Stage>
  );
};

/** 番号付きの手順。縦線が上から伸びる */
export const Steps: React.FC<SceneProps & { heading: ReactNode; steps: { emoji?: string; text: ReactNode; sub?: ReactNode; at?: number }[]; callout?: CalloutSpec }> = ({
  cues,
  heading,
  steps,
  callout,
}) => {
  const { sp } = useAnim();
  const perCue: Record<number, number> = {};
  return (
    <Stage style={{ gap: 28 }}>
      <Heading size={60}>{heading}</Heading>
      <div style={{ display: "flex", flexDirection: "column", gap: 20, width: 900 }}>
        {steps.map((s, i) => {
          const at = s.at ?? 0;
          const order = (perCue[at] = (perCue[at] ?? -1) + 1);
          const p = sp(cueAt(cues, at) + 10 + order * 9, { damping: 14 });
          return (
            <div key={i} style={{ display: "flex", alignItems: "center", gap: 22, ...fadeUp(p, 40) }}>
              <div
                style={{
                  width: 64,
                  height: 64,
                  borderRadius: "50%",
                  background: C.ink,
                  color: "#fff",
                  fontFamily: SANS,
                  fontWeight: 700,
                  fontSize: 34,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                {i + 1}
              </div>
              <Card style={{ flex: 1, padding: "20px 26px", display: "flex", alignItems: "center", gap: 20 }}>
                {s.emoji && <Emoji e={s.emoji} size={76} />}
                <div style={{ flex: 1 }}>
                  <Text size={36}>{s.text}</Text>
                  {s.sub && (
                    <Text size={27} weight={500} color={C.inkFaint} style={{ marginTop: 4 }}>
                      {s.sub}
                    </Text>
                  )}
                </div>
              </Card>
            </div>
          );
        })}
      </div>
      {callout && <Callout spec={callout} cues={cues} />}
    </Stage>
  );
};

/** 強い注意（禁止事項・期限・罰則など） */
export const Alert: React.FC<SceneProps & { emoji: string; heading: ReactNode; lines: { text: ReactNode; at?: number }[]; tone?: Tone; note?: string }> = ({
  cues,
  emoji,
  heading,
  lines,
  tone = "ng",
  note,
}) => {
  const { frame, sp } = useAnim();
  const t = TONES[tone];
  const e = sp(0, { damping: 8, stiffness: 170 });
  const shake = frame > 8 && frame < 28 ? Math.sin(frame * 1.9) * (28 - frame) * 0.6 : 0;
  return (
    <Stage style={{ gap: 30 }}>
      <div style={{ fontSize: 190, lineHeight: 1, transform: `scale(${e}) rotate(${shake}deg)` }}>{emoji}</div>
      <Heading size={70}>
        <span style={{ color: t.fg }}>{heading}</span>
      </Heading>
      {lines.map((l, i) => (
        <Card key={i} tone={tone} style={{ width: 900, padding: "26px 34px", ...pop(sp(cueAt(cues, l.at ?? 0) + 14 + i * 8, { damping: 12 }), 0.75) }}>
          <Text size={42} color={t.fg} style={{ textAlign: "center" }}>
            {l.text}
          </Text>
        </Card>
      ))}
      {note && <Note style={fadeUp(sp(40, { damping: 18 }), 16)}>{note}</Note>}
    </Stage>
  );
};

/** 足し算・掛け算の式を組み立てる */
export const Equation: React.FC<
  SceneProps & {
    heading?: ReactNode;
    terms: { label: string; value: string; at?: number }[];
    op: string;
    result: { label: string; value: string; at?: number };
    after?: { text: string; tone?: Tone; at?: number };
    note?: string;
    callout?: CalloutSpec;
  }
> = ({ cues, heading, terms, op, result, after, note, callout }) => {
  const { sp } = useAnim();
  const term = (t: { label: string; value: string; at?: number }, i: number) => (
    <Card key={i} style={{ width: 400, padding: "26px 20px", textAlign: "center", ...pop(sp(cueAt(cues, t.at ?? 0) + 8 + i * 12, { damping: 12 }), 0.6) }}>
      <Text size={32} weight={500} color={C.inkSoft} style={{ textAlign: "center" }}>
        {t.label}
      </Text>
      <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: t.value.length > 6 ? 54 : 64, color: C.ink, marginTop: 6, whiteSpace: "nowrap" }}>{t.value}</div>
    </Card>
  );
  const termsAt = terms[terms.length - 1].at ?? 0;
  const rAt = result.at !== undefined && result.at !== termsAt ? cueAt(cues, result.at) + 4 : cueAt(cues, termsAt) + 8 + terms.length * 12 + 6;
  const r = sp(rAt, { damping: 10 });
  return (
    <Stage style={{ gap: 26 }}>
      {heading && <Heading size={62}>{heading}</Heading>}
      <div style={{ display: "flex", alignItems: "center", gap: 20 }}>
        {term(terms[0], 0)}
        <span style={{ fontFamily: SERIF, fontSize: 80, fontWeight: 700, color: C.accent, ...pop(sp(cueAt(cues, terms[1].at ?? 0) + 14)) }}>{op}</span>
        {term(terms[1], 1)}
      </div>
      <div style={{ fontFamily: SERIF, fontSize: 80, fontWeight: 700, color: C.accent, lineHeight: 1, ...pop(sp(rAt - 4)) }}>＝</div>
      <Card style={{ width: 900, padding: "30px 20px", textAlign: "center", border: `4px solid ${C.accent}`, ...pop(r, 0.5) }}>
        <Text size={38} weight={500} color={C.inkSoft} style={{ textAlign: "center" }}>
          {result.label}
        </Text>
        <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 120, lineHeight: 1.1, color: C.accent }}>{result.value}</div>
      </Card>
      {after && (
        <Chip tone={after.tone ?? "accent"} size={44} style={pop(sp(cueAt(cues, after.at ?? 1) + 6, { damping: 11 }))}>
          {after.text}
        </Chip>
      )}
      {note && <Note style={fadeUp(sp(rAt + 10, { damping: 18 }), 16)}>{note}</Note>}
      {callout && <Callout spec={callout} cues={cues} />}
    </Stage>
  );
};

/** 横棒グラフ（ランク表） */
export const Bars: React.FC<
  SceneProps & { heading: ReactNode; intro?: string; bars: { label: string; sub: string; value: number; display: string; at?: number }[]; note?: string }
> = ({ cues, heading, intro, bars, note }) => {
  const { frame, sp } = useAnim();
  const max = Math.max(...bars.map((b) => b.value));
  const perCue: Record<number, number> = {};
  return (
    <Stage style={{ gap: 26 }}>
      <Heading size={64}>{heading}</Heading>
      {intro && (
        <Text size={34} weight={500} color={C.inkSoft} style={{ textAlign: "center", ...fadeUp(sp(8, { damping: 18 }), 20) }}>
          {intro}
        </Text>
      )}
      <Card style={{ width: 900, padding: "30px 30px", display: "flex", flexDirection: "column", gap: 26 }}>
        {bars.map((b, i) => {
          const at = b.at ?? 0;
          const order = (perCue[at] = (perCue[at] ?? -1) + 1);
          const start = cueAt(cues, at) + 6 + order * 10;
          const grow = interpolate(frame, [start, start + 26], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
          const shown = frame >= start;
          return (
            <div key={b.label} style={{ display: "flex", alignItems: "center", gap: 18, opacity: shown ? 1 : 0.18 }}>
              <div style={{ width: 170, flexShrink: 0 }}>
                <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 46, color: C.ink, lineHeight: 1.1 }}>{b.label}</div>
                <div style={{ fontFamily: SANS, fontSize: 22, color: C.inkFaint, marginTop: 4 }}>{b.sub}</div>
              </div>
              <div style={{ flex: 1, height: 58, background: "#f3f0ec", borderRadius: 12, overflow: "hidden" }}>
                <div
                  style={{
                    width: `${(b.value / max) * 100 * grow}%`,
                    height: "100%",
                    borderRadius: 12,
                    background: i === 0 ? `linear-gradient(90deg, ${C.accent}, #b0707c)` : C.accentLine,
                  }}
                />
              </div>
              <div style={{ width: 170, flexShrink: 0, textAlign: "right", fontFamily: SANS, fontWeight: 700, fontSize: 40, color: i === 0 ? C.accent : C.ink }}>
                {b.display}
              </div>
            </div>
          );
        })}
      </Card>
      {note && <Note style={fadeUp(sp(cueAt(cues, 0) + 30, { damping: 18 }), 16)}>{note}</Note>}
    </Stage>
  );
};

const DAYS = ["月", "火", "水", "木", "金", "土", "日"];

/** 1週間のカレンダー。marks の曜日に色とラベルを付ける */
export const WeekStrip: React.FC<{ cues: number[]; marks: { day: number; label: string; tone?: Tone; at?: number }[]; delay?: number }> = ({
  cues,
  marks,
  delay = 16,
}) => {
  const { sp } = useAnim();
  return (
    <div style={{ display: "flex", gap: 16 }}>
      {DAYS.map((d, i) => {
        const m = marks.find((x) => x.day === i);
        const p = sp(delay + i * 3, { damping: 12 });
        const mp = m ? sp(cueAt(cues, m.at ?? 0) + delay + 22 + marks.indexOf(m) * 6, { damping: 9 }) : 0;
        const t = TONES[m?.tone ?? "accent"];
        return (
          <div key={d} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 12, ...pop(p, 0.5) }}>
            <div
              style={{
                width: 108,
                height: 108,
                borderRadius: 24,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                fontFamily: SANS,
                fontWeight: 700,
                fontSize: 46,
                background: m && mp > 0.05 ? t.bg : C.paper,
                color: m && mp > 0.05 ? t.fg : i >= 5 ? C.accent : C.ink,
                border: `3px solid ${m && mp > 0.05 ? t.border : C.border}`,
                transform: m ? `scale(${1 + 0.1 * Math.min(1, mp)})` : undefined,
              }}
            >
              {d}
            </div>
            <div style={{ height: 40, fontFamily: SANS, fontWeight: 700, fontSize: 28, color: t.fg === "#fff" ? C.accent : t.fg, opacity: m ? Math.min(1, mp) : 0 }}>
              {m?.label}
            </div>
          </div>
        );
      })}
    </div>
  );
};

/** A と B の間を車が走る（送迎・振込など） */
export const Route: React.FC<
  SceneProps & {
    heading: ReactNode;
    from: { emoji: string; label: string };
    to: { emoji: string; label: string };
    mover?: string;
    big?: string;
    chips?: { text: string; tone?: Tone; at?: number }[];
    note?: string;
    both?: boolean;
  }
> = ({ cues, heading, from, to, mover = "🚗", big, chips = [], note, both }) => {
  const { frame, sp } = useAnim();
  const line = interpolate(frame, [12, 40], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const loop = both ? (frame % 90) / 90 : interpolate(frame, [18, 56], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const back = both && Math.floor(frame / 90) % 2 === 1;
  const x = back ? 1 - loop : loop;
  // 車の絵文字は左向き、飛行機は右向き。進む向きに合わせて反転する
  const facesLeft = ["🚗", "🚕", "🚙"].includes(mover);
  const flip = back ? !facesLeft : facesLeft;
  const node = (n: { emoji: string; label: string }, d: number) => (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, ...pop(sp(d)) }}>
      <Emoji e={n.emoji} size={170} />
      <Text size={38} style={{ textAlign: "center" }}>
        {n.label}
      </Text>
    </div>
  );
  return (
    <Stage style={{ gap: 44 }}>
      <Heading size={66}>{heading}</Heading>
      <div style={{ position: "relative", width: 900, height: 250, display: "flex", justifyContent: "space-between" }}>
        <div style={{ position: "absolute", left: 180, right: 180, top: 82, height: 6, clipPath: `inset(0 ${(1 - line) * 100}% 0 0)`, backgroundImage: `repeating-linear-gradient(90deg, ${C.accentLine} 0 18px, transparent 18px 32px)` }} />
        {node(from, 4)}
        {node(to, 10)}
        <div
          style={{
            position: "absolute",
            top: 30,
            left: 180 + x * (900 - 360 - 110),
            fontSize: 90,
            lineHeight: 1,
            opacity: both ? (frame > 16 ? 1 : 0) : interpolate(loop, [0, 0.06, 0.9, 1], [0, 1, 1, 0], clamp),
            transform: flip ? "scaleX(-1)" : undefined,
          }}
        >
          {mover}
        </div>
      </div>
      {big && <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 160, lineHeight: 1, color: C.accent, ...pop(sp(40, { damping: 10 }), 0.3) }}>{big}</div>}
      {chips.length > 0 && (
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 18 }}>
          {chips.map((c, i) => (
            <Chip key={c.text} tone={c.tone} size={38} style={pop(sp(cueAt(cues, c.at ?? 0) + 50 + i * 6))}>
              {c.text}
            </Chip>
          ))}
        </div>
      )}
      {note && <Note style={{ fontSize: 32, color: C.inkSoft, ...fadeUp(sp(60, { damping: 18 }), 16) }}>{note}</Note>}
    </Stage>
  );
};

/** 締めのメッセージ */
export const Message: React.FC<SceneProps & { lines: string[]; emojis: string[] }> = ({ lines, emojis }) => {
  const { frame, sp } = useAnim();
  return (
    <Stage style={{ gap: 40 }}>
      <div style={{ display: "flex", gap: 30 }}>
        {emojis.map((e, i) => (
          <div key={e} style={{ fontSize: 150, lineHeight: 1, ...pop(sp(4 + i * 6, { damping: 9 }), 0.3), translate: `0 ${Math.sin(frame / 12 + i) * 10}px` }}>
            {e}
          </div>
        ))}
      </div>
      {lines.map((l, i) => (
        <Text key={l} size={82} serif style={{ textAlign: "center", color: i === lines.length - 1 ? C.accent : C.ink, ...fadeUp(sp(12 + i * 8, { damping: 16 }), 40) }}>
          {l}
        </Text>
      ))}
    </Stage>
  );
};
