# jp-gov-api-starter-python

日本の主要3大政府公式API（**e-Stat v3** / **EDINET v2** / **gBizINFO v1**）を、外部ライブラリなし（Python標準ライブラリのみ）で最短疎通するためのスターターキット＆ハマりどころメモです。

## 対象API 比較早見表

| API名 | 提供元 | 認証方式 | 主に取れるデータ | 詳細解説（AI活用・セットアップ） |
| :--- | :--- | :--- | :--- | :--- |
| **e-Stat API v3** | 総務省統計局 | クエリ `appId` | 人口・賃金・物価指数（CPI）・家計調査など政府統計全般 | [e-Stat API無料取得＆Python/AI分析ガイド](https://aicompass-guide.com/estat-api-guide-free-python-and-ai-analysis/) |
| **EDINET API v2** | 金融庁 | クエリ `Subscription-Key` | 上場企業の有価証券報告書・平均年収・財務データ | [EDINET API v2無料設定＆Python自動化ガイド](https://aicompass-guide.com/edinet-api-guide-free-setup-and-ai-automation/) |
| **gBizINFO API v1** | 経済産業省 | ヘッダー `X-hojinInfo-api-token` | 法人基本情報・公的認定・補助金採択・調達情報 | [gBizINFO API無料取得＆Python自動化ガイド](https://aicompass-guide.com/gbizinfo-api-guide-free-python-and-ai-automation/) |

## コードを書かずにブラウザで試せる無料Webツール版

APIの取得データをフロントエンドからすぐ試したい方向けに、登録不要の無料Webツールも公開しています（[うしろぽっけ](https://ushiro-pocke.com/)）。

- [上場企業の平均年収・勤続年数チェッカー（EDINET連動）](https://ushiro-pocke.com/lp/listed-company-salary-edinet-checker/)
- [47都道府県×年代別 年収偏差値チェッカー（e-Stat連動）](https://ushiro-pocke.com/lp/prefecture-age-salary-deviation-estat/)
- [実質賃金・物価上昇目減りチェッカー（e-Stat CPI連動）](https://ushiro-pocke.com/lp/inflation-real-wage-loss-calculator/)

---

## クイックスタート

Python 3.9+ 環境であれば追加パッケージのインストール不要（標準ライブラリのみ）で動きます。

```bash
git clone https://github.com/ushiro-pocke/jp-gov-api-starter-python.git
cd jp-gov-api-starter-python
cp .env.example .env
# .env に各APIの無料キーを設定
```

### 1. e-Stat API v3（統計表のキーワード検索）

```bash
python estat_sample.py --keyword "消費者物価指数" --limit 5
```

### 2. EDINET API v2（指定日の有価証券報告書一覧）

```bash
python edinet_sample.py --date 2026-06-26 --limit 10
```

### 3. gBizINFO API v1（法人名で企業情報・公的認定を検索）

```bash
python gbizinfo_sample.py --name "トヨタ自動車" --limit 5
```

---

## よくあるハマりどころメモ

1. **認証パラメータの渡し方が3つとも違う**
   - e-Stat：`appId`（クエリ）
   - EDINET v2：`Subscription-Key`（クエリ／v1時代は不要だったがv2で必須化）
   - gBizINFO：`X-hojinInfo-api-token`（HTTPヘッダー）
2. **レスポンスの入れ子・配列化揺らぎ**
   - e-Stat の `TABLE_INF` はヒット件数が1件のとき `dict`、複数件のとき `list` になることがあるため、`ensure_list()` で正規化してから処理するのが安全です（`estat_sample.py` に実装済み）。
3. **EDINETの書類種別フィルタ**
   - `docTypeCode == "120"` が有価証券報告書、`140` が四半期/半期報告書です。全書類が返るためフィルタリング必須です。

## ライセンス

MIT License
