/**
 * プロジェクトごとに書き換える設定。見た目の色は theme.ts の C、文言と案内役はここ。
 * 新しいプロジェクトでは、まずこのファイルと theme.ts の色を依頼元のサイト・資料に合わせる。
 */
export const BRAND = {
  /** ヘッダー左上の小さい英字（会社名・ブランド名など） */
  eyebrow: "YOUR BRAND",
  /** ヘッダーの見出し（シリーズ名） */
  seriesTitle: "サービスのご案内",
  /** シリーズの話数（ヘッダーの「第N話 / 全M話」と進捗バー） */
  totalEpisodes: 3,
  /** episode=0（単発の紹介動画）のときのヘッダー */
  intro: { title: "はじめての方へ", badge: "1分でわかる" },

  /** 各話の最後（締め） */
  outro: {
    heading: ["詳しくは", "公式ページで"], // 2行。2行目が強調色
    cardEyebrow: "YOUR BRAND",
    cardTitle: ["サービスの", "ご案内ページ"],
    button: "詳しく見る",
  },
  /** 単発の紹介動画（episode=0）の締め */
  contactOutro: {
    heading: ["気になったら", "お気軽に"], // 2行目が強調色
    emoji: "💬",
    button: "お問い合わせはこちら",
    sub: "担当者からご連絡します",
  },

  /**
   * 案内役（しゃべるキャラクター）。enabled=false なら出さず、字幕を横幅いっぱいにする。
   * 画像は public/guide/pose-<番号>.png（下端に足元・背景透過）。スタンプシート1枚から
   * scripts/split-stickers.py で切り出せる。poses は「台本で使う名前: 画像の番号」。
   */
  guide: {
    enabled: false,
    dir: "guide",
    poses: {
      wave: 1, // 手を振る（あいさつ）
      welcome: 2, // 歓迎
      bow: 3, // お辞儀（締め）
      wink: 4, // ウインク（安心させる）
      cheer: 5, // ガッツポーズ・お祝い
      yay: 6, // 喜ぶ
      cheek: 7, // 困った・注意
      present: 8, // 手で指し示す（説明）
      chin: 9, // あごに手（ここがポイント）
    },
  },
} as const;
