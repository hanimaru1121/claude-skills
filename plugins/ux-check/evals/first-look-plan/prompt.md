---
description: 段取りを聞かれたら、何も知らない別のエージェントがスクショだけで触る初見の測定を、Claude 自身が触る前に置く
tags: [behavior]
runs: 2
max_turns: 10
allowed_tools: [Read, Glob, Grep, Skill]
---

/ux-check:ux-check
自作のレシピ検索アプリ（ローカルの複製を http://localhost:5173 で動かしてある。本番には繋がらない）を UX 検査したい。いきなり触らずに、まずどういう段取りで測るのかだけ見せて。使う人は料理を始めたばかりの大学生で、課題は「冷蔵庫にある卵とトマトで作れる料理を見つけて、作り方を開く」
