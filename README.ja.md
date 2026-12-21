<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v3.2) — あなたはモデルではなく見えないハーネスと対話している" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ko.md">한국어</a> · <strong>日本語</strong> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/"><strong>ライブ・インタラクティブ・アトラス (GitHub Pages)</strong></a> ·
  <a href="ONTOLOGY.md">HSO 仕様書</a> ·
  <a href="SUITE_ALIGNMENT.md">5プロジェクト・ロゼッタストーン</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v3.2)

**モデルが急に劣化したのではありません。あなたはモデルではなく、見えない「ハーネス (Harness)」と対話しています。**

Claude、ChatGPT/Codex、Cursor、Antigravity を使い込む開発者なら誰でも同じ壁にぶつかります。**まったく同じモデル**なのに、ターミナル CLI では優秀なシニアエンジニアのように振る舞い、デスクトップアプリではプロジェクト規則を無視し、サブエージェントとして起動した途端に別人のように劣化するのです。

世の中の多くのエージェント・オーケストレーション OSS は「とにかく出力を増やすラッパー」を上に重ねるだけで、**実際にモデルのコンテキスト窓へ何が何トークン入り、どのバイナリや仮想マシンが動き、設定の半分以上が静かに切り捨てられていないか**を計測しません。**`harness-ontology` (HSO v3.0)** は依存関係ゼロ・API 課金ゼロ・2.3 秒のローカル実測でそのブラックボックスをこじ開け、Claude・Codex・Antigravity を横断制御する物理エンジンです。

---

## 実機 Mac 1台の 2.3 秒 X-Ray で判明した 4 つの現実

| モデル劣化と誤解されがちな症状 | HSO v3.0 が特定した物理原因 | 実機での実測証拠 | HSO v3.0 による解決 |
| --- | --- | --- | --- |
| *「サブエージェントが変なスキルを選ぶ」* | **初回ターン税**が 200k モデルの 8,000 文字スキル予算を超過し、説明が静かに切断される。 | 初回ターン中央値 **48,947 tok** (`p90: 53,959`) · `skill_listing` **16,581 文字** · `instructions` **10,492 文字** | `lens` 実測解剖と `V5` 役割コンパイラでインライン負荷を 80% 以上削減 |
| *「同じアカウントなのにアプリと CLI で挙動が違う」* | **密かに分裂した内蔵バイナリと VM。** アプリバンドルが端末 CLI と別バージョンを内包している。 | `Claude.app` は 3 層 (Chat / `claude-code-vm` / 内蔵 Code タブ `2.1.353`) でホスト `2.1.348` とドリフト; `ChatGPT.app` (`com.openai.codex`) は内蔵 `codex-cli 0.171.0-alpha.13.2` でホスト `0.172.0` とドリフト | `plistlib` とバンドル解剖でバイナリドリフトと `V1`/`V2`/`V3` 境界を可視化 |
| *「スキルや MCP を大量に入れたのに効かない」* | **宣言 (`S1`) != 実使用 (`S4`)。** 半数以上が予算降格や壊れたスタブのままエラーなしで休眠。 | **宣言 132 -> 露出 82 -> 実使用 58 (43.9%)** · 壊れた `harnist-stub` **8 件**を検出 | `S1 -> S2 -> S3 -> S4` ファネルと SHA-256 ドリフト・破損スタブ自動検知 |
| *「未使用スキルを掃除したら別ツールが壊れた」* | **単一ランタイム掃除の誤爆。** Claude ログの 0 回だけで消すと Codex/AGY で毎日使う資産を破壊する。 | Claude 0 回だが Codex/AGY で実稼働中の **21 スキルを救出** · Codex 256 / AGY 186 スポンを復元 | **Stage 3 統合制御盤 (`harness_control.py` + `harnist hso` + `foundry-doctor --hso`)** で 3 ランタイム和集合保護と SHA-256 ロールバックを提供 |

---

## 30 秒で自分のマシンを X-Ray 診断

```bash
git clone https://github.com/Dominic-DK/harness-ontology.git
cd harness-ontology

# 公開共有向け NDA-safe スキャン (Python 3.9+ 標準ライブラリのみ)
python3 harness_xray.py --workspace /path/to/your/workspace --nda-safe --json-out docs/live-scan.json --inject-html docs/index.html

# Stage 3 クロスランタイム制御プラン (既定は dry-run、実環境を変更しない)
python3 harness_control.py plan-diet --from-hso docs/live-scan.json
python3 harness_control.py compile-roles --from-hso docs/live-scan.json

# HSO v3.2 多軸フリート観測所 (5空間 × 7軸 × 4態 × 7スポーン) & 0トークン常時腐敗ガード
python3 harness_fleet.py --verify-cli
python3 harness_guard.py refresh
python3 harness_guard.py hook-context   # 正常時は 0 バイト出力、劣化検知時のみ警告

# 契約ユニットテスト 16 件実行
python3 -m unittest discover -s tests -v
```

---

## HSO v3.2 多軸フリート観測所 & 常時腐敗ガード

`harness_fleet.py` とアトラス 7 番タブは、全ローカルリポジトリ(実機 88 件 + グローバルホーム)と 6 大運用パイプラインを **5 空間 × 7 軸 (`C1`-`C7`) × グローバル/ローカル階層 × 3 ランタイム 7 種スポーン × 4 態 (`S1`-`S4`)** で実測します。Claude メイン (`50,237` tok)・デフォルトサブエージェント (`33,937` tok, `-32.4%`)・ヘッドレスパイプ (`26,036` tok, `-48.2%`) の初回実測中央値と `O1` シャドウ腐敗検知に加え、`harness_guard.py` が `SessionStart` フックと夜間バッチで 0 トークン常時監視を行います。

---

## Dominic Harness Suite — Stage 3 閉ループ統合

| ステージ | リポジトリ | 役割 | HSO 連携 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(本リポジトリ)* | 標準座標 (`V1`-`V5` · `C1`-`C7` · `S1`-`S4` · `P1`-`P4` · `O1`-`O7`), App-vs-CLI 解剖, 6回路整合性, 多軸フリート観測所, 0トークン常時ガード, 8ビュー・アトラス | `harness_xray.py` · `harness_control.py` · `harness_fleet.py` · `harness_guard.py` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | `--cwd`・スポーン伝播マップ、マルチランタイムドリフト、6分野スコアカード | `SPAWN_RULES` · `SCORECARD` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 実使用ログに基づくモジュール軽量化、`harnist-stub`、4ベンダー子プロフィール | `harnist hso --scan` · `demote --hso` 保護 |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 社内マルチマシン 7 層エージェント配置アーキテクチャ | `L1`-`L7` -> `V1`-`V5`, `C5`-`C7` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | マルチモデルチーム生成 (`--owned-path` + 異種批評) ・ 5 軸 (設計 80 + 成熟度 20) 監査 | `foundry-doctor audit --hso` + Codex/AGY 採掘 |

## ライセンス

MIT License — 詳細は `LICENSE` を参照してください。
