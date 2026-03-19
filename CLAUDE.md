# CLAUDE.md — Snowflake AI Analytics Chat（Streamlit）実装指示

## このファイルの目的

Claude Codeが本プロジェクトを実装するための指示書です。
詳細な画面仕様・型定義・モックデータ仕様は **`SPEC.md`** を必ず参照してください。

---

## 実装の大原則

1. **SPEC.mdを先に全文読んでから実装を開始する**
2. **Snowflake Streamlit in Snowflake（SiS）との互換性を常に意識する**
   - `st.set_page_config()` はローカルのみで使用し、SiS移行時に削除しやすいよう `# [SiS移行時削除]` コメントを付与すること
   - ファイルI/O・外部HTTP通信・subprocess は使用しない
   - 使用パッケージは `streamlit`, `plotly`, `pandas` のみ（SiS対応パッケージ）
3. **データ層は必ず `lib/data_layer.py` 経由でアクセスする**（将来のSnowpark差し替えのため）
4. タスクは番号順に実装し、各タスク完了後に動作確認できる状態を保つ

---

## プロジェクト構成

```
streamlit_app/
├── app.py
├── .streamlit/
│   └── config.toml
├── components/
│   ├── __init__.py
│   ├── sidebar.py
│   ├── chat_area.py
│   └── message_renderer.py
├── lib/
│   ├── __init__.py
│   ├── types.py
│   ├── mock_responses.py
│   └── data_layer.py
└── requirements.txt
```

---

## TASK-01: プロジェクト基盤のセットアップ

```bash
mkdir -p streamlit_app/components streamlit_app/lib streamlit_app/.streamlit
touch streamlit_app/components/__init__.py
touch streamlit_app/lib/__init__.py
```

**`.streamlit/config.toml`** を作成:

```toml
[theme]
primaryColor = "#29B5E8"
backgroundColor = "#0F172A"
secondaryBackgroundColor = "#1E293B"
textColor = "#F1F5F9"
font = "sans serif"

[server]
headless = true
```

**`requirements.txt`** を作成:

```
streamlit>=1.35.0
plotly>=5.20.0
pandas>=2.0.0
```

---

## TASK-02: 型定義（lib/types.py）

SPEC.mdの「型定義」セクションを参照して完全に実装する。

実装のポイント:
- `ContentBlock` は `dataclass` を使用
- `Message.user()` と `Message.assistant()` は staticmethod として実装
- `ContentBlockType` は `Literal` 型で定義

---

## TASK-03: データ抽象化層（lib/data_layer.py）

SPEC.mdの「データ抽象化」セクションを参照。

実装のポイント:
- `is_snowflake_environment()` は try/except で判定（importエラーをキャッチ）
- フェーズ2の実装イメージをコメントで詳細に記載すること
- `get_mock_dataframe()` のスタブをコメントで示す

---

## TASK-04: モック応答ロジック（lib/mock_responses.py）

SPEC.mdの「モックAI応答パターン」セクションを参照して全パターン実装する。

```python
import time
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
    # ... 以下パターン継続
```

各パターン関数（`_monthly_trend_response()` 等）を実装する。
ダミーデータは `pd.DataFrame` で生成し、`.to_dict('records')` でブロックに渡す。

**月次データ生成例**:
```python
import pandas as pd
import numpy as np

months = pd.date_range("2024-01", periods=12, freq="MS").strftime("%Y-%m").tolist()
sales = [180, 165, 210, 195, 220, 240, 215, 190, 280, 265, 230, 250]
df = pd.DataFrame({"月": months, "売上(百万円)": sales})
```

---

## TASK-05: メッセージレンダラー（components/message_renderer.py）

SPEC.mdの「メッセージレンダリング」テーブルを参照。

```python
import streamlit as st
import plotly.express as px
import pandas as pd
from lib.types import Message, ContentBlock

def render_message(message: Message):
    role = message.role
    with st.chat_message(role, avatar="🔷" if role == "assistant" else "👤"):
        for block in message.blocks:
            render_block(block)

def render_block(block: ContentBlock):
    match block.type:
        case "text":
            st.markdown(block.content)
        case "sql":
            st.code(block.content, language="sql")
        case "table":
            df = pd.DataFrame(block.content)
            st.dataframe(df, use_container_width=True)
        case "chart_line":
            df = pd.DataFrame(block.content)
            fig = px.line(df, x=block.x_key, y=block.y_key,
                          title=block.chart_title,
                          color_discrete_sequence=["#29B5E8"])
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "chart_bar":
            # ... 同様に実装
        case "chart_pie":
            df = pd.DataFrame(block.content)
            fig = px.pie(df, names=block.names_col, values=block.values_col,
                         title=block.chart_title,
                         color_discrete_sequence=["#29B5E8","#10B981","#F59E0B","#8B5CF6","#EF4444"])
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "metrics":
            cols = st.columns(len(block.content))
            for col, metric in zip(cols, block.content):
                with col:
                    st.metric(
                        label=metric["label"],
                        value=metric["value"],
                        delta=metric.get("delta")
                    )

def _apply_dark_theme(fig):
    """Plotlyチャートにダークテーマを適用"""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#F1F5F9",
    )
```

---

## TASK-06: サイドバー（components/sidebar.py）

SPEC.mdの「sidebar.py」セクションを参照。

実装のポイント:
- `st.sidebar` を使用（`st.columns` ではなく）
- クイッククエリボタンは `st.button()` で実装
- ボタンクリック時は `st.session_state["pending_query"] = text` + `st.rerun()`
- スキーマブラウザは `st.expander()` でネスト表示
- サイドバー上部にSnowflakeロゴ的なヘッダーを `st.markdown()` で装飾

---

## TASK-07: チャットエリア（components/chat_area.py）

```python
import streamlit as st
import time
from lib.types import Message
from lib.mock_responses import get_mock_response
from components.message_renderer import render_message

def render_chat_area():
    # チャット履歴の表示
    for message in st.session_state.messages:
        render_message(message)

    # クイッククエリからの自動送信処理
    if st.session_state.get("pending_query"):
        user_input = st.session_state.pop("pending_query")
        _process_input(user_input)
        st.rerun()

    # ユーザー入力
    if prompt := st.chat_input("Snowflakeのデータについて質問してください..."):
        _process_input(prompt)
        st.rerun()

def _process_input(user_input: str):
    # ユーザーメッセージ追加
    st.session_state.messages.append(Message.user(user_input))
    
    # AI応答生成（ローディング表示）
    with st.chat_message("assistant", avatar="🔷"):
        with st.spinner("分析中..."):
            time.sleep(1.2)  # ローディング演出
            response = get_mock_response(user_input)
    
    st.session_state.messages.append(response)
```

---

## TASK-08: メインアプリ（app.py）

```python
import streamlit as st
from lib.types import Message, ContentBlock
from components.sidebar import render_sidebar
from components.chat_area import render_chat_area

# [SiS移行時削除] ↓この行はSiSでは不要・削除すること
st.set_page_config(
    page_title="Snowflake AI Analytics",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded"
)

def init_session_state():
    if "messages" not in st.session_state:
        # ウェルカムメッセージ
        welcome = Message.assistant([
            ContentBlock(
                type="text",
                content=(
                    "## 🔷 Snowflake AI Analytics へようこそ\n\n"
                    "Snowflakeのデータについて自然言語で質問できます。\n\n"
                    "**質問例:**\n"
                    "- 「売上の月次推移を教えて」\n"
                    "- 「上位10顧客を表示して」\n"
                    "- 「地域別の売上構成比を見せて」\n\n"
                    "> ⚠️ 現在はモックモードで動作しています。"
                    "本番環境ではSnowflake Cortex AIが回答します。"
                )
            )
        ])
        st.session_state.messages = [welcome]

def main():
    init_session_state()
    render_sidebar()
    
    st.title("🔷 Snowflake AI Analytics")
    st.caption("Powered by Snowflake Cortex AI（モックモード）")
    st.divider()
    
    render_chat_area()

if __name__ == "__main__":
    main()
```

---

## TASK-09: 動作確認

```bash
cd streamlit_app
pip install -r requirements.txt
streamlit run app.py
```

確認項目:
- [ ] ウェルカムメッセージが表示される
- [ ] クイッククエリボタンをクリックすると入力欄にセットされ送信される
- [ ] 各モックパターンでチャート・テーブル・メトリクスが表示される
- [ ] `st.chat_input` で自由入力ができる
- [ ] ダークテーマが適用されている
- [ ] サイドバーのスキーマブラウザが開閉できる

---

## SiS移行チェックリスト（フェーズ2向け・今は実装不要）

- [ ] `app.py` の `st.set_page_config` 行を削除
- [ ] `lib/data_layer.py` の `get_session()` を `get_active_session()` に変更
- [ ] Snowflakeパッケージセレクタで `plotly`, `pandas` を追加
- [ ] `lib/mock_responses.py` の各パターンをSnowparkクエリ結果で置換
- [ ] Cortex AI `COMPLETE` 関数でキーワードマッチを置換
- [ ] `environment.yml` をSnowflakeに登録

---

## 実装上の注意事項

1. **`st.rerun()` の使用**: クイッククエリボタン後の再描画に必要。SiS互換。
2. **`match/case`**: Python 3.10以上必須。`if/elif` で代替可。
3. **Plotlyのテーマ**: `paper_bgcolor="rgba(0,0,0,0)"` で透過背景にしStreamlitテーマに合わせる。
4. **`st.spinner` と `time.sleep`**: SiSでも動作するがCortex AI呼び出し時は不要になる。
5. **チャートの `use_container_width=True`**: 必ず指定してレスポンシブ対応にする。
