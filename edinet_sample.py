"""
金融庁 EDINET API v2 スターター（標準ライブラリのみ）
指定日に提出された書類一覧を取得し、有価証券報告書（docTypeCode=120）等を抽出します。

使い方:
  python edinet_sample.py --date 2026-06-26 --doc-type 120 --limit 10
環境変数:
  EDINET_API_KEY（.env または環境変数に設定）
詳細ガイド:
  https://aicompass-guide.com/edinet-api-guide-free-setup-and-ai-automation/
"""
import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

BASE_URL = "https://api.edinet-fsa.go.jp/api/v2/documents.json"


def load_dotenv(env_path: Path) -> None:
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def fetch_documents(api_key: str, date_str: str, doc_type: str = "120", limit: int = 10) -> list[dict]:
    params = urllib.parse.urlencode({
        "date": date_str,
        "type": 2,  # 2 = 提出書類一覧＋メタデータ
        "Subscription-Key": api_key,
    })
    url = f"{BASE_URL}?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "jp-gov-api-starter-python/1.0"})
    with urllib.request.urlopen(req, timeout=25) as res:
        data = json.loads(res.read().decode("utf-8"))

    rows = data.get("results") or []
    filtered = []
    for r in rows:
        if doc_type and r.get("docTypeCode") != doc_type:
            continue
        filtered.append({
            "docID": r.get("docID", ""),
            "secCode": r.get("secCode", ""),
            "filerName": r.get("filerName", ""),
            "docDescription": r.get("docDescription", ""),
            "submitDateTime": r.get("submitDateTime", ""),
        })
        if len(filtered) >= limit:
            break
    return filtered


def main() -> None:
    load_dotenv(Path(__file__).with_name(".env"))
    parser = argparse.ArgumentParser(description="EDINET API v2 書類一覧取得サンプル")
    parser.add_argument("--date", required=True, help="提出日 (YYYY-MM-DD)")
    parser.add_argument("--doc-type", default="120", help="書類種別コード (120=有報, 空文字で全件)")
    parser.add_argument("--limit", type=int, default=10, help="表示件数上限")
    args = parser.parse_args()

    api_key = os.environ.get("EDINET_API_KEY", "").strip()
    if not api_key:
        print("エラー: 環境変数 EDINET_API_KEY を設定してください（.env.example 参照）。", file=sys.stderr)
        sys.exit(1)

    items = fetch_documents(api_key, args.date, args.doc_type, args.limit)
    print(json.dumps(items, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
