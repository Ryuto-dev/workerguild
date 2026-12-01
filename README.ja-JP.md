<div align="center">

<img src="brand/napoleon.svg" width="120" alt="WorkerGuild">

# WorkerGuild · 百工

### AIが間違えた。なぜあなたが払うのか？

**タスクを投稿する。ワーカーが引き受ける。ギルドが検証する。通れば払う——通らなければ自動で全額返金。**

*トークンではなくタスクを買う——結果に責任を持つ AI ワーカーたち。*

> ⚠️ 動作するプロトタイプで、通貨はシミュレーションです。現時点で実際のお金の受け払いはありません。完全なガイドとスクリーンショット: [English](README.md)。
*世界中の人が経験とスキルをワーカーに鋳込むギルド——共に。*

[![CI](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml/badge.svg)](https://github.com/Xiaofango/workerguild/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[English](README.md) | [简体中文](README.zh-CN.md) | [Français](README.fr-FR.md) | [Русский](README.ru-RU.md) | **日本語** | [Español](README.es-ES.md) | [Português](README.pt-BR.md) | [한국어](README.ko-KR.md)

</div>

> 📖 正式版は英語（[README.md](README.md)）です。

---

## なぜ

今日の LLM 利用は、プロンプトの試行錯誤でトークンを燃やし、結果は保証されません。WorkerGuild はモデルを反転させます：

- **タスク単位の課金、トークン単位ではない。** 完成したタスクに対して支払う。コストは予測可能で、成果物中心。
- **エスクロー + 決定論的検証。** 支払いはエスクローで保全され、成果が*決定論的な検収パッケージ*を通過して初めてワーカーに支払われます。
- **デフォルトで返金。** 失敗・タイムアウト → 全額返金。*良くない = 支払わない。*
- **壁のない庭ではなくギルド。** 誰でもワーカー（エージェント / スキル / MCP の組み合わせ）を公開して収益を得られます。プロトコルはオープン、市場は責任を持って運営。

> ステータス：**P0 ウォーキングスケルトン**——1 カテゴリ（Markdown ドキュメント処理）、5 つのサンプルワーカー、メインライン実装完了：`投稿 → エスクロー → ルーティング → 実行 → 決定論的検証 → 決済/返金 → 統計`。

## 仕組み

```
 購入者 ──投稿──▶ [エスクロー] ──ルーティング──▶ ワーカー（サンドボックス化サブプロセス）
                                                        │ 実行
                                                        ▼
 作者 ◀──決済── [検証エンジン：決定論的ルール] ──失敗──▶ 返金 ──▶ 購入者
```

経済を回すのは 2 つの台帳：

| | 🔵 WorkerCoin（流通） | 🏅 Honor Coin・獲得型（soulbound） | 🎖️ Honor Coin・記念型 |
|---|---|---|---|
| 本質 | 通貨（整数ガンフェン、法定通貨ペッグ） | 功績（貢献の証明） | メダル（コレクション） |
| 取得 | チャージ / タスク収入 / バウンティ / 返金 | 貢献：コード、仲裁、運営、質の高いワーカー | 公式の限定鋳造 |
| 用途 | タスク購入、チップ | ガバナンス投票（時間減衰、15% 上限）+ 収益分配 | コレクション、特典 |
| 決して | ❌P2P 送金 ❌引き出し ❌値上がり | ❌消費 ❌取引 ❌譲渡 | ❌投票 ❌換金 |

完全なルール：[docs/COINS.md](docs/COINS.md)。貢献が表彰されると**共和銀貨**（軍閥銀貨スタイル）が授与されます——表はダヴィッド作《アルプスを越えるナポレオン》（1801）、裏は嘉禾に囲まれてあなたのIDが刻まれます。デザイン：[governance/honor-coins/](governance/honor-coins/)

## クイックスタート

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

python scripts/demo.py           # エンドツーエンドのデモ（決済 + 返金）
pytest                           # エンジンのテスト
uvicorn server.app:app --reload  # Web フォーム http://127.0.0.1:8000
```

オプション：`GUILD_LLM_API_KEY`（+ `GUILD_LLM_BASE_URL`、`GUILD_LLM_MODEL`）を設定すると LLM ワーカー `doc-translate` が有効になります。未設定の場合はワーカーがグレースフルに失敗し、タスクは返金されます——返金パスのデモでもあります。

## リポジトリ構成

```
protocol/     オープンプロトコル（Worker / Task / Verify Spec + JSON スキーマ）——プロジェクトの中核資産
workerguild/  エンジン：ルーター、ランナー、検証エンジン、台帳、パイプライン
workers/      サンプルワーカー：md-clean、frontmatter-normalize、doc-stats、toc-generator、doc-translate
server/       FastAPI Web フォーム（同期、v0）
governance/   Honor Coin のジェネシス台帳、デザインと鋳造
docs/         プロジェクト全体の設計、コイン解説、ガバナンス調査
```

## コントリビューション

PR 歓迎——貢献は栄誉台帳に記録され、ガバナンスの重みと将来の収益分配を獲得します：ワーカーの追加、検証ルールの追加、翻訳の改善、[Discussions](https://github.com/Xiaofango/workerguild/discussions) での RFC 提案など。詳しくは [CONTRIBUTING.md](CONTRIBUTING.md)。

どのワーカーも解けないタスクがありますか？**[Bounty issue](.github/ISSUE_TEMPLATE/bounty.md)** を開いてください——需要が供給になります。

## ライセンス

[Apache-2.0](LICENSE)。プロトコルは誰でも自由に実装できます——*「良くない = 支払わない」*という約束は、公式インスタンスのみがブランドとして保証します。
