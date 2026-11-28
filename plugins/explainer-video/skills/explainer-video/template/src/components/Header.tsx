import { Easing, interpolate, useCurrentFrame } from "remotion";
import { clamp } from "../lib/anim";
import { BRAND, C, PAD, SANS, SERIF, TOTAL_EPISODES } from "../theme";

/** ヘッダー（ブランド＋進捗バー）。バーはシリーズ内の位置を示す。episode=0 は紹介動画 */
export const Header: React.FC<{ episode: number }> = ({ episode }) => {
  const intro = episode === 0;
  const f = useCurrentFrame();
  const inP = interpolate(f, [0, 18], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const fill = interpolate(f, [8, 40], [(episode - 1) / TOTAL_EPISODES, episode / TOTAL_EPISODES], {
    ...clamp,
    easing: Easing.inOut(Easing.cubic),
  });
  return (
    <div style={{ position: "absolute", top: 96, left: PAD, right: PAD, opacity: inP }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <div style={{ fontFamily: SANS, fontSize: 24, letterSpacing: "0.16em", color: C.inkFaint }}>
            {BRAND.eyebrow}
          </div>
          <div style={{ fontFamily: SERIF, fontSize: 34, fontWeight: 600, color: C.ink, marginTop: 6 }}>
            {intro ? BRAND.intro.title : BRAND.seriesTitle}
          </div>
        </div>
        <div style={{ fontFamily: SANS, fontSize: 28, color: C.inkFaint, textAlign: "right" }}>
          {intro ? (
            <span style={{ color: C.accent, fontWeight: 700, fontSize: 34 }}>{BRAND.intro.badge}</span>
          ) : (
            <>
              <span style={{ color: C.accent, fontWeight: 700, fontSize: 34 }}>第{episode}話</span>
              <span> / 全{TOTAL_EPISODES}話</span>
            </>
          )}
        </div>
      </div>
      <div style={{ height: 6, background: C.border, borderRadius: 3, marginTop: 22, overflow: "hidden" }}>
        <div style={{ width: `${(intro ? 1 : fill) * 100}%`, height: "100%", background: C.accent, borderRadius: 3 }} />
      </div>
    </div>
  );
};
