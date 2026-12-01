import datetime
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG_DIR = ROOT / "lab-catalog"
APPS_DIR = CATALOG_DIR / "apps"
THEMES_DIR = CATALOG_DIR / "themes"
OUT_DIR = ROOT / "dist"


def load_json_items(directory: pathlib.Path, item_kind: str) -> list[dict]:
    items: list[dict] = []
    seen_ids: set[str] = set()

    if not directory.exists():
        return items

    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"[ERROR] JSON構文エラー ({path}): {exc}", file=sys.stderr)
            sys.exit(1)

        item_id = data.get("id")
        if not item_id or not isinstance(item_id, str):
            print(f"[ERROR] {item_kind} に有効な 'id' がありません ({path})", file=sys.stderr)
            sys.exit(1)

        if item_id in seen_ids:
            print(f"[ERROR] 重複した 'id' '{item_id}' が見つかりました ({path})", file=sys.stderr)
            sys.exit(1)

        seen_ids.add(item_id)
        items.append(data)

    return items


def validate_apps(apps: list[dict]) -> None:
    required_keys = ["id", "name", "series", "icon", "summary", "latestVersion", "executableName"]
    for app in apps:
        missing = [k for k in required_keys if not app.get(k)]
        if missing:
            print(f"[ERROR] アプリ '{app.get('id')}' の必須項目が不足: {missing}", file=sys.stderr)
            sys.exit(1)


def validate_themes(themes: list[dict], valid_purpose_ids: set[str]) -> None:
    required_keys = ["id", "name", "purposeIds", "minMemoryMb", "containerCount", "difficulty", "composeTemplate"]
    for theme in themes:
        missing = [k for k in required_keys if k not in theme or theme[k] in (None, "")]
        if missing:
            print(f"[ERROR] テーマ '{theme.get('id')}' の必須項目が不足: {missing}", file=sys.stderr)
            sys.exit(1)

        purposes = theme.get("purposeIds", [])
        if not isinstance(purposes, list) or not purposes:
            print(f"[ERROR] テーマ '{theme.get('id')}' の purposeIds が空です", file=sys.stderr)
            sys.exit(1)

        unknown = [p for p in purposes if p not in valid_purpose_ids]
        if unknown:
            print(f"[ERROR] テーマ '{theme.get('id')}' に未定義の目的IDがあります: {unknown}", file=sys.stderr)
            sys.exit(1)


def main() -> None:
    purposes = [
        {"id": "home-server", "title": "自宅サーバー", "subtitle": "ファイル共有等", "icon": "🏠", "order": 1},
        {"id": "personal-dev", "title": "個人開発環境", "subtitle": "Web + DB 構成", "icon": "👨‍💻", "order": 2},
        {"id": "web-publish", "title": "Web公開環境", "subtitle": "Reverse Proxy付き", "icon": "🚀", "order": 3},
        {"id": "learning-lab", "title": "学習環境", "subtitle": "Redis等を含む", "icon": "🧪", "order": 4},
    ]
    valid_purpose_ids = {p["id"] for p in purposes}

    apps = load_json_items(APPS_DIR, "app")
    themes = load_json_items(THEMES_DIR, "theme")

    validate_apps(apps)
    validate_themes(themes, valid_purpose_ids)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    now_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    manifest = {
        "schemaVersion": "1.0",
        "channel": "stable",
        "publishedAt": now_utc,
        "purposes": purposes,
        "apps": apps,
        "themes": themes,
    }

    manifest_path = OUT_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] 生成完了: {manifest_path} (apps={len(apps)}, themes={len(themes)})")


if __name__ == "__main__":
    main()
