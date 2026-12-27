"""
総務省 e-Stat API v3 スターター（標準ライブラリのみ）
使い方:
  python estat_sample.py --keyword "消費者物価指数" --limit 5
環境変数:
  ESTAT_APP_ID（.env または環境変数に設定）
詳細ガイド:
  https://aicompass-guide.com/estat-api-guide-free-python-and-ai-analysis/
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://api.e-stat.go.jp/rest/3.0/app/json/getStatsList"


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def ensure_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def fetch_stats_list(app_id: str, keyword: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode({
        "appId": app_id,
        "searchWord": keyword,
        "limit": limit,
        "lang": "J",
    })
    url = f"{BASE_URL}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "jp-gov-api-starter-python/1.0"})
    with urllib.request.urlopen(req, timeout=20) as res:
        data = json.loads(res.read().decode("utf-8"))

    root = data.get("GET_STATS_LIST", {})
    status = root.get("RESULT", {}).get("STATUS")
    if status not in (0, 1):
        msg = root.get("RESULT", {}).get("ERROR_MSG", "Unknown error")
        raise RuntimeError(f"e-Stat API error (status={status}): {msg}")

    tables = ensure_list(root.get("DATALIST_INF", {}).get("TABLE_INF"))
    results = []
    for t in tables:
        title = t.get("TITLE")
        if isinstance(title, dict):
            title = title.get("$", "")
        stat_name = t.get("STAT_NAME")
        if isinstance(stat_name, dict):
            stat_name = stat_name.get("$", "")
        results.append({
            "id": t.get("@id", ""),
            "stat_name": stat_name or "",
            "title": title or "",
            "updated_date": t.get("UPDATED_DATE", ""),
        })
    return results


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    parser = argparse.ArgumentParser(description="e-Stat API v3 統計表検索サンプル")
    parser.add_argument("--keyword", default="消費者物価指数", help="検索キーワード")
    parser.add_argument("--limit", type=int, default=5, help="取得件数上限")
    args = parser.parse_args()

    app_id = os.environ.get("ESTAT_APP_ID", "").strip()
    if not app_id:
        print("エラー: 環境変数 ESTAT_APP_ID を設定してください（.env.example 参照）。", file=sys.stderr)
        sys.exit(1)

    items = fetch_stats_list(app_id, args.keyword, args.limit)
    print(json.dumps(items, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
