import { BigNumber, Steps, TitleBlock } from "../../components/blocks";
import type { SceneMap } from "../../components/EpisodeShell";

// サンプル：narration.json の scene 名ごとに1つずつ場面を定義する。
// 各部品の at は「この場面の中で何文目が話し始めたら出すか」（0 始まり）。
export const scenes: SceneMap = {
  title: (p) => <TitleBlock {...p} ep={1} title={["はじめての", "使い方"]} sub="1分でわかるご案内" emojis={["📝", "📞", "✨"]} />,
  steps: (p) => (
    <Steps
      {...p}
      heading="申し込みの流れ"
      steps={[
        { emoji: "📝", text: "フォームから申し込み", at: 0 },
        { emoji: "📞", text: "担当者からご連絡", at: 1 },
      ]}
    />
  ),
  price: (p) => (
    <BigNumber
      {...p}
      heading="料金は月"
      value={3000}
      prefix="¥"
      unit="最初の1か月は無料"
      unitTone="ok"
    />
  ),
};
