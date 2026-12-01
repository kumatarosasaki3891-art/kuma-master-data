# ai-memory（🐬簡単AI思い出集計 マスターデータ）

**簡単AI思い出集計（EasyAiMemorySummary）** が ChatGPT・Meta Muse 等のエクスポートログをオフライン解析する際に参照する、動的抽出ルール・クレンジング正規表現・グローバルストップワード定義です。

## 配信URL（固定リリースタグ）

```text
https://github.com/kumatarosasaki3891-art/kuma-master-data/releases/download/ai-memory-master-latest/ai-parsers.json
```

- **リリースタグ**: `ai-memory-master-latest`
- **自動公開ワークフロー**: `.github/workflows/publish-ai-memory-master.yml`
- **検証スクリプト**: `scripts/validate_ai_memory_parsers.py`

## スキーマ概要（`ai-parsers.json`）

- `schemaVersion` (string): スキーマバージョン（例: `"1.0"`）
- `updatedAt` (ISO 8601 UTC): ルール定義の最終更新日時
- `parsers` (array): AIごとの抽出ルール配列
  - `aiId`, `displayName`, `format`
  - `mappingProperty`, `titleProperty`, `createTimeProperty`（ChatGPT ツリー形式向け）
  - `turnsArrayProperty`, `roleProperty`, `contentProperty`, `timestampProperty`, `threadGroupProperty`, `textLineRegex`（Meta Muse 形式向け）
  - `noiseRegexPatterns`: 除去対象のシステムタグ正規表現一覧
- `globalStopwords` (array): 頻出キーワード集計から除外するストップワード一覧
