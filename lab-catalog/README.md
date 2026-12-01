# 🧸 EasyLab Platform Catalog (`lab-catalog`)

**簡単Lab Platform（EasyLabPlatform）** が参照するテーマテンプレートおよびクマシリーズアプリ一覧のマニフェストソースです。

## 配信先 URL（固定ローリングリリース `lab-catalog-latest`）

```text
https://github.com/kumatarosasaki3891-art/kuma-master-data/releases/download/lab-catalog-latest/manifest.json
```

## ディレクトリ構成

- `apps/*.json`: クマシリーズ各アプリのメタデータ（1アプリ1JSON）
- `themes/*.json`: 目的別 Docker Compose テーマテンプレート（1テーマ1JSON）
- `../scripts/build_lab_manifest.py`: 個別 JSON を検証・統合して `dist/manifest.json` を生成
- `../.github/workflows/publish-lab-catalog.yml`: `main` プッシュ時に `lab-catalog-latest` リリースへ `manifest.json` を自動アップロード（他のリリースとは独立タグで共存）
