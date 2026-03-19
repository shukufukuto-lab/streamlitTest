# Snowflake AI Analytics Chat — 画面仕様書

## 概要

Snowflake Streamlit in Snowflake（SiS）を最終デプロイ先とした、
AIチャット型データ解析画面のモックアップ。

- **フェーズ1（本実装対象）**: ローカルStreamlitでダミーデータによるモック動作
- **フェーズ2（将来）**: SiSへのデプロイ＋Snowpark/Cortex AIへの差し替え

---

## 技術スタック

| 項目 | 採用技術 | 理由 |
|------|----------|------|
| UI フレームワーク | Streamlit | SiS互換 |
| チャート | Plotly Express | SiS対応・表現力豊富 |
| データ操作 | Pandas | SiS標準 |
| 型ヒント | TypedDict / dataclasses | 可読性 |
| 状態管理 | st.session_state | SiS互換 |

> **SiS非対応のため使用禁止**: `st.set_page_config` (SiSでは無効)、
> ファイルI/O、外部HTTP通信（モック内）、`subprocess`

---

## ファイル構成

```
streamlit_app/
├── app.py                      # メインエントリポイント（SiSはここを指定）
├── components/
│   ├── __init__.py
│   ├── sidebar.py              # サイドバーUI
│   ├── chat_area.py            # チャット表示エリア
│   └── message_renderer.py    # メッセージ種別ごとのレンダリング
├── lib/
│   ├── __init__.py
│   ├── types.py                # 型定義
│   ├── mock_responses.py       # モック応答ロジック（フェーズ1用）
│   └── data_layer.py           # データアクセス抽象化（フェーズ2で差し替え）
├── requirements.txt            # ローカル開発用
└── environment.yml             # SiS用パッケージ定義（参考）
```

---

## 画面レイアウト

```
┌──────────────────────────────────────────────────────────────────┐
│  🔷 Snowflake AI Analytics                    接続先: DEMO_DB ▼  │
├─────────────────┬────────────────────────────────────────────────┤
│ サイドバー       │ チャットエリア                                  │
│                  │                                                │
│ ▼ クイック       │  ╭──────────────────────────────────────╮      │
│   クエリ         │  │ 🤖 AI                                │      │
│                  │  │ 売上の月次推移を分析しました。        │      │
│  ・月次推移      │  │                                      │      │
│  ・上位顧客      │  │  [折れ線グラフ]                      │      │
│  ・地域構成比    │  │  [メトリクスカード × 3]              │      │
│  ・在庫状況      │  ╰──────────────────────────────────────╯      │
│                  │                                                │
│ ▼ スキーマ       │           ╭──────────────────────────╮         │
│   ブラウザ       │           │ 売上の月次推移を教えて 👤 │         │
│                  │           ╰──────────────────────────╯         │
│  📁 DEMO_DB      │                                                │
│   📁 PUBLIC      │  ╭──────────────────────────────────────╮      │
│    📄 ORDERS     │  │ 🤖 AI (ローディング中...)            │      │
│    📄 CUSTOMERS  │  ╰──────────────────────────────────────╯      │
│    📄 PRODUCTS   │                                                │
│                  ├────────────────────────────────────────────────┤
│                  │  [質問を入力してください...     ] [送信 ▶]     │
└─────────────────┴────────────────────────────────────────────────┘
```

---

## コンポーネント仕様

### app.py（エントリポイント）

- `st.session_state` で以下を初期化:
  - `messages: list[Message]` — チャット履歴
  - `is_loading: bool` — AI応答待ち状態
- `st.columns([1, 3])` でサイドバー/メインを2カラム配置
- ウェルカムメッセージを初回のみAIメッセージとして自動追加

### sidebar.py

**クイッククエリ集**（`st.button`）:
```
・売上の月次推移を教えて
・上位10顧客を表示して
・地域別の売上構成比を見せて
・在庫切れ商品の一覧を出して
・先月と今月の売上を比較して
```
ボタンクリック時: `st.session_state.pending_query` にテキストをセットして `st.rerun()`

**スキーマブラウザ**（`st.expander`）:
```
▼ DEMO_DB
  ▼ PUBLIC
    • ORDERS       — 受注テーブル (受注ID, 顧客ID, 商品ID, 金額, 日付, 地域)
    • CUSTOMERS    — 顧客テーブル (顧客ID, 名前, 地域, ランク)
    • PRODUCTS     — 商品テーブル (商品ID, 商品名, カテゴリ, 在庫数)
```

### chat_area.py

- `st.container()` でチャット履歴を上から下に表示
- ユーザーメッセージ: `st.chat_message("user")`
- AIメッセージ: `st.chat_message("assistant")`
- 最下部に `st.chat_input()` を配置（SiS互換・Shift+Enterで改行）
- `st.session_state.pending_query` が存在する場合、自動的に送信処理を実行

### message_renderer.py

AIメッセージのコンテンツブロックを種別に応じてレンダリング:

| ブロック種別 | Streamlit API | 備考 |
|-------------|---------------|------|
| `text` | `st.markdown()` | 太字・リスト対応 |
| `sql` | `st.code(lang="sql")` | シンタックスハイライト |
| `table` | `st.dataframe()` | ソート・スクロール対応 |
| `chart_line` | `st.plotly_chart()` | Plotly Express line |
| `chart_bar` | `st.plotly_chart()` | Plotly Express bar |
| `chart_pie` | `st.plotly_chart()` | Plotly Express pie |
| `chart_area` | `st.plotly_chart()` | Plotly Express area |
| `metrics` | `st.metric()` × N | `st.columns()` で横並び |

---

## 型定義（lib/types.py）

```python
from typing import Literal, Any
from dataclasses import dataclass, field

ContentBlockType = Literal["text", "sql", "table", "chart_line",
                            "chart_bar", "chart_pie", "chart_area", "metrics"]

@dataclass
class ContentBlock:
    type: ContentBlockType
    # type="text"/"sql"  → content: str
    # type="table"       → content: list[dict]
    # type="chart_*"     → content: list[dict], x_key: str, y_key: str / names_col / values_col
    # type="metrics"     → content: list[{"label": str, "value": str, "delta": str}]
    content: Any
    x_key: str = ""
    y_key: str = ""
    names_col: str = ""
    values_col: str = ""
    chart_title: str = ""

@dataclass
class Message:
    role: Literal["user", "assistant"]
    blocks: list[ContentBlock] = field(default_factory=list)

    @staticmethod
    def user(text: str) -> "Message":
        return Message(role="user", blocks=[ContentBlock(type="text", content=text)])

    @staticmethod
    def assistant(blocks: list[ContentBlock]) -> "Message":
        return Message(role="assistant", blocks=blocks)
```

---

## モックAI応答パターン（lib/mock_responses.py）

キーワードマッチングで応答パターンを選択。

### キーワードマッピング

| キーワード（含む） | 応答パターン |
|-------------------|-------------|
| 月次, 推移, トレンド | MONTHLY_TREND |
| 顧客, 上位, ランキング | TOP_CUSTOMERS |
| 地域, 構成比, 円 | REGION_PIE |
| 在庫, 商品, 欠品 | INVENTORY |
| 比較, 前月, 前年 | COMPARISON |
| （上記以外） | DEFAULT |

### 各パターンの応答ブロック構成

**MONTHLY_TREND**:
1. `text`: 「過去12ヶ月の売上推移を分析しました。特に直近3ヶ月で**前年比+18%**の成長が確認できます。」
2. `sql`: 12ヶ月集計クエリ
3. `chart_line`: x=月, y=売上（12ヶ月ダミーデータ）
4. `metrics`: [合計売上 ¥2.4B △+18%, 最高月 9月 ¥280M, 平均月商 ¥200M]

**TOP_CUSTOMERS**:
1. `text`: 「購入金額上位10顧客を抽出しました。」
2. `sql`: TOP 10クエリ
3. `table`: 10行（顧客名, 地域, 購入金額, ランク）
4. `chart_bar`: 横棒グラフ（顧客名 vs 購入金額）

**REGION_PIE**:
1. `text`: 「地域別の売上構成比です。関東が全体の**42%**を占めています。」
2. `chart_pie`: 関東42% / 関西28% / 中部15% / 九州10% / その他5%
3. `table`: 地域別サマリー

**INVENTORY**:
1. `text`: 「在庫切れ・低在庫商品の一覧です。**8商品**で即時補充が必要です。」
2. `sql`: 在庫切れクエリ
3. `metrics`: [在庫切れ 8件 ↑+2, 低在庫 23件, 正常 189件]
4. `table`: 在庫切れ商品一覧

**COMPARISON**:
1. `text`: 「先月と今月の売上比較です。」
2. `chart_bar`: 先月 vs 今月（カテゴリ別グループ棒グラフ）
3. `metrics`: [今月売上 ¥220M △+12%, 前月差 +¥24M, 達成率 88%]

**DEFAULT**:
1. `text`: 「ご質問を承りました。Snowflakeのデータに基づき分析します。\n（※本画面はモックです。本番環境ではCortex AIが回答します）」
2. `metrics`: [総受注数 12,847 △+5%, 総顧客数 3,421, 稼働商品数 220]

---

## データ抽象化（lib/data_layer.py）

フェーズ2でSnowparkに差し替える際の差分を最小化するための抽象層。

```python
# ローカル（モック）モード
def get_session():
    return None  # Snowparkセッション不使用

def is_snowflake_environment() -> bool:
    """SiS環境かどうかを判定"""
    try:
        from snowflake.snowpark.context import get_active_session
        get_active_session()
        return True
    except Exception:
        return False

# フェーズ2でのSiS対応イメージ（実装不要・コメントで記載）
# def run_query(sql: str) -> pd.DataFrame:
#     if is_snowflake_environment():
#         session = get_active_session()
#         return session.sql(sql).to_pandas()
#     else:
#         return get_mock_dataframe(sql)  # ローカルのダミーデータを返す
```

---

## カラーテーマ

Snowflakeブランドカラーに準拠。Streamlitのカスタムテーマ（`.streamlit/config.toml`）で設定。

```toml
[theme]
primaryColor = "#29B5E8"
backgroundColor = "#0F172A"
secondaryBackgroundColor = "#1E293B"
textColor = "#F1F5F9"
font = "sans serif"
```

---

## ローカル起動方法

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

## SiSデプロイ時の変更点（フェーズ2）

1. `environment.yml` に記載のパッケージをSnowflakeのパッケージセレクタで追加
2. `lib/data_layer.py` の `get_session()` を `get_active_session()` に変更
3. `lib/mock_responses.py` の各パターンを実際のSnowparkクエリ結果で置換
4. Cortex AI (`COMPLETE` 関数) をキーワードマッチの代わりに使用
5. `app.py` の `st.set_page_config` 行を削除（SiSでは不要・エラーになる）

---

## requirements.txt

```
streamlit>=1.35.0
plotly>=5.20.0
pandas>=2.0.0
```

## environment.yml（SiS用参考）

```yaml
name: sf_env
channels:
  - snowflake
dependencies:
  - streamlit
  - plotly
  - pandas
```
