<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite 統合ハブ" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ko.md">한국어</a> · <strong>日本語</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/">ライブ・インタラクティブ・アトラス (GitHub Pages)</a> ·
  <a href="ONTOLOGY.md">HSO v2.0 仕様書</a> ·
  <a href="SUITE_ALIGNMENT.md">スイート統合 &amp; ロゼッタストーン</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v2.1)

**Harness Standard Ontology (HSO v2.1)** は、曖昧で捉えにくかった **「AIエージェント・ハーネス (Harness)」** という概念を抽象論から引き下ろし、決定論的な直交オントロジーと Stage 2 動的実測 X-Ray スキャナー（macOS アプリバンドル対ホスト CLI バイナリドリフト解剖・Claude `lens` / Codex `state_5.sqlite` / Antigravity ログによる `S1`-`S4` 実測）として標準化したプロジェクトです。

同じモデルであっても、コンシューマー向けデスクトップアプリ（ChatGPT / Claude Desktop）、エージェンティック IDE（Antigravity / Cursor）、ファーストパーティ主権型 CLI（`claude`、`agy`、`codex`）、マルチプレクサ・監督基板（`herdr`、`tmux`、Harnel L5）、派生サブエージェントのどれで実行されるかによって、影響を与えるコーパスと制御境界は大きく変わります。HSO v2.0 はこれらを単一の座標系に固定します。

- **5大実行ベッセル (`V1`-`V5`)**: コンシューマー GUI アプリ、エージェンティック IDE、ファーストパーティ主権型 CLI、マルチプレクサ・監督基板、派生・隔離サブエージェント。
- **7大固定コーパス・制御軸 (`C1`-`C7`)**: ベンダー基幹コーパス、階層型指示コーパス、段階的公開スキル、ツール・外部知覚サーフェス、記憶・状態・アーティファクト台帳、実行境界・権限エンベロープ、ライフサイクルフック・マルチモデルループ制御。
- **4段階実在状態 (`S1`-`S4`)**: `Declared`（宣言） -> `Applied`（適用） -> `Exposed`（露出） -> `Used`（実使用）。
- **4大スポーン伝播規則 (`P1`-`P4`)**: `Carry`、`Reload`、`Cond`、`Cut`（`harness-map` の `SPAWN_RULES` と 1:1 対応）。
- **7大結合・変異演算子 (`O1`-`O7`)**: 上書き、階層連結、拒否優先マージ、フック全実行、予算降格・遅延ロード、プレフィックス固定、環境洗浄・スポーン切断。

## Dominic Harness Suite — 5段階統合パイプライン

| ステージ | リポジトリ | パイプライン内の役割 | 担当 HSO 座標 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(本リポジトリ)* | 標準語彙、JSON Schema/JSON-LD、ローカル X-Ray スキャナー、オフライン・アトラス | `V1`-`V5`, `C1`-`C7`, `S1`-`S3`, `O1`-`O7` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | 起動フォルダ (`--cwd`)・スポーン伝播マップ、マルチランタイムドリフト診断、6分野スコアカード | `V3`, `V5`, `S1`-`S3`, `P1`-`P4`, `O1`-`O4` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 実使用ログに基づくスキル軽量化、`base`/`domain`/`project` モジュール、`harnist-stub`・`roles:` 最適化 | `V3`, `V5`, `C2`-`C4`, `S3`-`S4`, `O5`, `O7` |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 社内マルチマシン 7層アーキテクチャ（入口、ゲートウェイ、観測、監督プロセス、隔離ホスト、知識 Wiki） | `V1`-`V5`, `C5`-`C7`, `S4` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | マルチモデルチーム生成（`--owned-path` + 異種モデル相互批評）および決定論 5軸 (設計 80 + 成熟度 20) 監査・修復 | `V3`-`V5`, `C6`-`C7`, `S1`-`S4`, `O7` |

## クイックスタート

```bash
# 公開向け NDA-safe スキャン（非公開スキル・ローカル MCP・ローカルパスを自動匿名化）
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 契約ユニットテスト実行
python3 -m unittest discover -s tests -v
```

## ライセンス

MIT License — 詳細は `LICENSE` を参照してください。
