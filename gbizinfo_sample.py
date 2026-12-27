"""
経済産業省 gBizINFO API v1 スターター（標準ライブラリのみ）
法人名から法人番号・基本情報・所在地を検索します。

使い方:
  python gbizinfo_sample.py --name "トヨタ自動車" --limit 5
環境変数:
  GBIZINFO_API_TOKEN（.env または環境変数に設定）
詳細ガイド:
  https://aicompass-guide.com/gbizinfo-api-guide-free-python-and-ai-automation/
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://info.gbiz.go.jp/hojin/v1/hojin"


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def search_company(token: str, name: str, limit: int = 5) -> list[dict]:
    params = urllib.parse.urlencode({
        "name": name,
        "limit": limit,
    })
    url = f"{BASE_URL}?{params}"
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "X-hojinInfo-api-token": token,
            "User-Agent": "jp-gov-api-starter-python/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as res:
        data = json.loads(res.read().decode("utf-8"))

    rows = data.get("hojin-infos") or []
    return [
        {
            "corporate_number": r.get("corporate_number", ""),
            "name": r.get("name", ""),
            "location": r.get("location", ""),
            "status": r.get("status", ""),
            "update_date": r.get("update_date", ""),
        }
        for r in rows[:limit]
    ]


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    parser = argparse.ArgumentParser(description="gBizINFO API v1 法人検索サンプル")
    parser.add_argument("--name", required=True, help="検索する法人名")
    parser.add_argument("--limit", type=int, default=5, help="取得件数上限")
    args = parser.parse_args()

    token = os.environ.get("GBIZINFO_API_TOKEN", "").strip()
    if not token:
        print("エラー: 環境変数 GBIZINFO_API_TOKEN を設定してください（.env.example 参照）。", file=sys.stderr)
        sys.exit(1)

    items = search_company(token, args.name, args.limit)
    print(json.dumps(items, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
