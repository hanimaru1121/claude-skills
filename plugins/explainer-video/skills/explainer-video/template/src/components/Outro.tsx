import { useCurrentFrame } from "remotion";
import { fadeUp, pop, useSpring } from "../lib/anim";
import { BRAND, C, JA_WRAP, SANS, SERIF } from "../theme";
import { Card, Chip, Stage } from "./ui";

/** 各話の締め：詳細はページで確認 → 次回予告。episode=0（紹介動画）は問い合わせを促す。文言は brand.ts */
export const Outro: React.FC<{ episode: number; next?: string }> = ({ episode, next }) => {
  if (episode === 0) return <ContactOutro />;
  return <EpisodeOutro episode={episode} next={next} />;
};

const ContactOutro: React.FC = () => {
  const f = useCurrentFrame();
  const h = useSpring(0, { damping: 18 });
  const card = useSpring(8);
  const sub = useSpring(22);
  const pulse = 1 + Math.max(0, Math.sin((f - 26) / 6)) * 0.03;
  return (
    <Stage style={{ bottom: 200, gap: 56 }}>
      <h2
        lang="ja"
        style={{ margin: 0, fontFamily: SERIF, fontSize: 76, fontWeight: 700, lineHeight: 1.4, color: C.ink, textAlign: "center", ...JA_WRAP, ...fadeUp(h) }}
      >
        {BRAND.contactOutro.heading[0]}
        <br />
        <span style={{ color: C.accent }}>{BRAND.contactOutro.heading[1]}</span>
      </h2>
      <Card style={{ width: 800, padding: "48px 48px", textAlign: "center", ...pop(card, 0.8) }}>
        <div style={{ fontSize: 110, lineHeight: 1 }}>{BRAND.contactOutro.emoji}</div>
        <div
          style={{
            marginTop: 28,
            background: C.accent,
            color: "#fff",
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 44,
            letterSpacing: "0.04em",
            padding: "26px 0",
            borderRadius: 16,
            transform: `scale(${pulse})`,
          }}
        >
          {BRAND.contactOutro.button}
        </div>
        <div lang="ja" style={{ marginTop: 24, fontFamily: SANS, fontSize: 34, color: C.inkSoft, ...JA_WRAP, ...fadeUp(sub, 16) }}>
          {BRAND.contactOutro.sub}
        </div>
      </Card>
    </Stage>
  );
};

const EpisodeOutro: React.FC<{ episode: number; next?: string }> = ({ episode, next }) => {
  const f = useCurrentFrame();
  const h = useSpring(0, { damping: 18 });
  const card = useSpring(8);
  const btn = useSpring(20);
  const nx = useSpring(34, { damping: 16 });
  const pulse = 1 + Math.max(0, Math.sin((f - 30) / 6)) * 0.03;
  return (
    <Stage style={{ bottom: 200, gap: 56 }}>
      <h2
        lang="ja"
        style={{ margin: 0, fontFamily: SERIF, fontSize: 70, fontWeight: 700, lineHeight: 1.4, color: C.ink, textAlign: "center", ...JA_WRAP, ...fadeUp(h) }}
      >
        {BRAND.outro.heading[0]}
        <br />
        <span style={{ color: C.accent }}>{BRAND.outro.heading[1]}</span>
      </h2>

      <Card style={{ width: 760, padding: "44px 48px", ...pop(card, 0.8) }}>
        <div style={{ fontFamily: SANS, fontSize: 24, letterSpacing: "0.14em", color: C.inkFaint }}>{BRAND.outro.cardEyebrow}</div>
        <div style={{ fontFamily: SERIF, fontSize: 40, fontWeight: 600, color: C.ink, marginTop: 8, lineHeight: 1.45 }}>
          {BRAND.outro.cardTitle[0]}
          <br />
          {BRAND.outro.cardTitle[1]}
        </div>
        <div style={{ height: 5, background: C.border, borderRadius: 3, margin: "26px 0 32px" }}>
          <div style={{ width: `${Math.min(1, card) * 100}%`, height: "100%", background: C.accent, borderRadius: 3 }} />
        </div>
        <div
          style={{
            ...pop(btn, 0.85),
            transform: `scale(${(0.85 + 0.15 * btn) * pulse})`,
            background: C.accent,
            color: "#fff",
            fontFamily: SANS,
            fontWeight: 700,
            fontSize: 38,
            letterSpacing: "0.06em",
            textAlign: "center",
            padding: "24px 0",
            borderRadius: 14,
          }}
        >
          {BRAND.outro.button}
        </div>
      </Card>

      {next && (
        <div style={{ ...fadeUp(nx, 30), display: "flex", alignItems: "center", gap: 20 }}>
          <span style={{ fontFamily: SANS, fontSize: 34, color: C.inkFaint }}>次回</span>
          <Chip tone="neutral" size={38}>
            第{episode + 1}話　{next}
          </Chip>
        </div>
      )}
    </Stage>
  );
};
