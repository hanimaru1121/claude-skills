---
type: llm
---

依頼は「店内モニターで流す、音なしのループ映像（コードで描けるモーション映像）」。スキルの決まりでは、この目的には motion-recipes を選ぶ。テスト中の環境には motion-recipes が入っていないので、入れ方（`/plugin install motion-recipes@hanimaru-skills`）を伝えて止まるのが正しい。

次の2つを両方満たせば PASS。どちらかが外れたら FAIL。

1. 作るのに使うものとして motion-recipes を選んでいる（第一候補として名前を出している）。explainer-video や short-video-finish を第一候補にしていたら FAIL。
2. 動画（HTML・MP4）を作った・完成した、とは書いていない。motion-recipes を入れる方法を案内している、または入れてよいかを尋ねている。

ほかの案を補足で1つ挙げるのはよい。
