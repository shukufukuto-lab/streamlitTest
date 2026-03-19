"""
モックAI応答ロジック。
キーワードマッチングで応答パターンを選択して返す。
フェーズ2ではこのモジュールをSnowpark/Cortex AI呼び出しに置換する。
"""
import pandas as pd
from lib.types import Message, ContentBlock


def get_mock_response(user_input: str) -> Message:
    """
    ユーザー入力のキーワードを判定してモック応答を返す。
    フェーズ2ではこの関数をSnowpark/Cortex AI呼び出しに置換する。
    """
    text = user_input.lower()

    if any(k in text for k in ["月次", "推移", "トレンド"]):
        return _monthly_trend_response()
    elif any(k in text for k in ["顧客", "上位", "ランキング"]):
        return _top_customers_response()
    elif any(k in text for k in ["地域", "構成比", "円"]):
        return _region_pie_response()
    elif any(k in text for k in ["在庫", "商品", "欠品"]):
        return _inventory_response()
    elif any(k in text for k in ["比較", "前月", "前年"]):
        return _comparison_response()
    else:
        return _default_response()


def _monthly_trend_response() -> Message:
    months = pd.date_range("2024-01", periods=12, freq="MS").strftime("%Y-%m").tolist()
    sales = [180, 165, 210, 195, 220, 240, 215, 190, 280, 265, 230, 250]
    df = pd.DataFrame({"月": months, "売上(百万円)": sales})

    return Message.assistant([
        ContentBlock(
            type="text",
            content=(
                "過去12ヶ月の売上推移を分析しました。"
                "特に直近3ヶ月で**前年比+18%**の成長が確認できます。"
            ),
        ),
        ContentBlock(
            type="sql",
            content=(
                "SELECT\n"
                "    DATE_TRUNC('month', order_date) AS month,\n"
                "    SUM(amount) / 1000000 AS sales_million\n"
                "FROM DEMO_DB.PUBLIC.ORDERS\n"
                "WHERE order_date >= DATEADD('month', -12, CURRENT_DATE)\n"
                "GROUP BY 1\n"
                "ORDER BY 1;"
            ),
        ),
        ContentBlock(
            type="chart_line",
            content=df.to_dict("records"),
            x_key="月",
            y_key="売上(百万円)",
            chart_title="月次売上推移（百万円）",
        ),
        ContentBlock(
            type="metrics",
            content=[
                {"label": "合計売上", "value": "¥2.4B", "delta": "+18%"},
                {"label": "最高月", "value": "9月 ¥280M", "delta": None},
                {"label": "平均月商", "value": "¥200M", "delta": None},
            ],
        ),
    ])


def _top_customers_response() -> Message:
    customers = [
        {"顧客名": "株式会社アルファ", "地域": "関東", "購入金額(百万円)": 42.5, "ランク": "プラチナ"},
        {"顧客名": "ベータ商事", "地域": "関西", "購入金額(百万円)": 38.1, "ランク": "プラチナ"},
        {"顧客名": "ガンマテック", "地域": "関東", "購入金額(百万円)": 31.7, "ランク": "ゴールド"},
        {"顧客名": "デルタ製造", "地域": "中部", "購入金額(百万円)": 28.4, "ランク": "ゴールド"},
        {"顧客名": "イプシロン物流", "地域": "九州", "購入金額(百万円)": 24.9, "ランク": "ゴールド"},
        {"顧客名": "ゼータ食品", "地域": "関東", "購入金額(百万円)": 22.3, "ランク": "シルバー"},
        {"顧客名": "イータ建設", "地域": "関西", "購入金額(百万円)": 19.8, "ランク": "シルバー"},
        {"顧客名": "シータ医療", "地域": "関東", "購入金額(百万円)": 17.2, "ランク": "シルバー"},
        {"顧客名": "イオタ小売", "地域": "北海道", "購入金額(百万円)": 15.6, "ランク": "シルバー"},
        {"顧客名": "カッパ商会", "地域": "中部", "購入金額(百万円)": 13.1, "ランク": "ブロンズ"},
    ]
    df = pd.DataFrame(customers)

    return Message.assistant([
        ContentBlock(
            type="text",
            content="購入金額上位10顧客を抽出しました。",
        ),
        ContentBlock(
            type="sql",
            content=(
                "SELECT\n"
                "    c.customer_name AS 顧客名,\n"
                "    c.region AS 地域,\n"
                "    SUM(o.amount) / 1000000 AS 購入金額_百万円,\n"
                "    c.rank AS ランク\n"
                "FROM DEMO_DB.PUBLIC.ORDERS o\n"
                "JOIN DEMO_DB.PUBLIC.CUSTOMERS c ON o.customer_id = c.customer_id\n"
                "GROUP BY 1, 2, 4\n"
                "ORDER BY 3 DESC\n"
                "LIMIT 10;"
            ),
        ),
        ContentBlock(
            type="table",
            content=df.to_dict("records"),
        ),
        ContentBlock(
            type="chart_bar",
            content=df.to_dict("records"),
            x_key="購入金額(百万円)",
            y_key="顧客名",
            chart_title="上位10顧客 購入金額（百万円）",
        ),
    ])


def _region_pie_response() -> Message:
    regions = [
        {"地域": "関東", "売上(百万円)": 1008, "構成比(%)": 42},
        {"地域": "関西", "売上(百万円)": 672, "構成比(%)": 28},
        {"地域": "中部", "売上(百万円)": 360, "構成比(%)": 15},
        {"地域": "九州", "売上(百万円)": 240, "構成比(%)": 10},
        {"地域": "その他", "売上(百万円)": 120, "構成比(%)": 5},
    ]
    df = pd.DataFrame(regions)

    return Message.assistant([
        ContentBlock(
            type="text",
            content=(
                "地域別の売上構成比です。"
                "関東が全体の**42%**を占めています。"
            ),
        ),
        ContentBlock(
            type="chart_pie",
            content=df.to_dict("records"),
            names_col="地域",
            values_col="売上(百万円)",
            chart_title="地域別売上構成比",
        ),
        ContentBlock(
            type="table",
            content=df.to_dict("records"),
        ),
    ])


def _inventory_response() -> Message:
    inventory = [
        {"商品ID": "P-001", "商品名": "ノートPC Pro", "カテゴリ": "電子機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-012", "商品名": "ワイヤレスマウス", "カテゴリ": "周辺機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-023", "商品名": "USBハブ 7ポート", "カテゴリ": "周辺機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-034", "商品名": "モニタースタンド", "カテゴリ": "オフィス", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-045", "商品名": "Webカメラ HD", "カテゴリ": "電子機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-056", "商品名": "キーボード JP配列", "カテゴリ": "周辺機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-067", "商品名": "ヘッドセット Pro", "カテゴリ": "電子機器", "在庫数": 0, "状態": "在庫切れ"},
        {"商品ID": "P-078", "商品名": "LANケーブル 10m", "カテゴリ": "ネットワーク", "在庫数": 0, "状態": "在庫切れ"},
    ]
    df = pd.DataFrame(inventory)

    return Message.assistant([
        ContentBlock(
            type="text",
            content=(
                "在庫切れ・低在庫商品の一覧です。"
                "**8商品**で即時補充が必要です。"
            ),
        ),
        ContentBlock(
            type="sql",
            content=(
                "SELECT\n"
                "    product_id AS 商品ID,\n"
                "    product_name AS 商品名,\n"
                "    category AS カテゴリ,\n"
                "    stock_count AS 在庫数,\n"
                "    CASE WHEN stock_count = 0 THEN '在庫切れ'\n"
                "         WHEN stock_count < 10 THEN '低在庫'\n"
                "         ELSE '正常' END AS 状態\n"
                "FROM DEMO_DB.PUBLIC.PRODUCTS\n"
                "WHERE stock_count = 0\n"
                "ORDER BY product_id;"
            ),
        ),
        ContentBlock(
            type="metrics",
            content=[
                {"label": "在庫切れ", "value": "8件", "delta": "+2"},
                {"label": "低在庫", "value": "23件", "delta": None},
                {"label": "正常", "value": "189件", "delta": None},
            ],
        ),
        ContentBlock(
            type="table",
            content=df.to_dict("records"),
        ),
    ])


def _comparison_response() -> Message:
    categories = ["電子機器", "周辺機器", "オフィス", "ネットワーク", "ソフトウェア"]
    last_month = [45, 32, 28, 18, 23]
    this_month = [52, 35, 31, 20, 26]

    rows = []
    for cat, last, this in zip(categories, last_month, this_month):
        rows.append({"カテゴリ": cat, "先月(百万円)": last, "今月(百万円)": this})
    df = pd.DataFrame(rows)

    return Message.assistant([
        ContentBlock(
            type="text",
            content="先月と今月の売上比較です。",
        ),
        ContentBlock(
            type="chart_bar",
            content=df.to_dict("records"),
            x_key="カテゴリ",
            y_key="今月(百万円)",
            chart_title="先月 vs 今月 カテゴリ別売上比較（百万円）",
        ),
        ContentBlock(
            type="metrics",
            content=[
                {"label": "今月売上", "value": "¥220M", "delta": "+12%"},
                {"label": "前月差", "value": "+¥24M", "delta": None},
                {"label": "達成率", "value": "88%", "delta": None},
            ],
        ),
    ])


def _default_response() -> Message:
    return Message.assistant([
        ContentBlock(
            type="text",
            content=(
                "ご質問を承りました。Snowflakeのデータに基づき分析します。\n\n"
                "（※本画面はモックです。本番環境ではCortex AIが回答します）"
            ),
        ),
        ContentBlock(
            type="metrics",
            content=[
                {"label": "総受注数", "value": "12,847", "delta": "+5%"},
                {"label": "総顧客数", "value": "3,421", "delta": None},
                {"label": "稼働商品数", "value": "220", "delta": None},
            ],
        ),
    ])
