import streamlit as st


QUICK_QUERIES = [
    "売上の月次推移を教えて",
    "上位10顧客を表示して",
    "地域別の売上構成比を見せて",
    "在庫切れ商品の一覧を出して",
    "先月と今月の売上を比較して",
]


def render_sidebar():
    with st.sidebar:
        # ヘッダー
        st.markdown(
            """
            <div style="
                background: linear-gradient(135deg, #29B5E8 0%, #0072B5 100%);
                padding: 16px;
                border-radius: 8px;
                margin-bottom: 16px;
                text-align: center;
            ">
                <h2 style="color: white; margin: 0; font-size: 1.2rem;">
                    🔷 Snowflake<br>AI Analytics
                </h2>
                <p style="color: #E0F4FF; margin: 4px 0 0; font-size: 0.75rem;">
                    接続先: DEMO_DB
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # クイッククエリ
        st.markdown("#### ⚡ クイッククエリ")
        for query in QUICK_QUERIES:
            if st.button(query, use_container_width=True, key=f"quick_{query}"):
                st.session_state["pending_query"] = query
                st.rerun()

        st.divider()

        # スキーマブラウザ
        st.markdown("#### 🗄️ スキーマブラウザ")
        with st.expander("📁 DEMO_DB", expanded=True):
            with st.expander("📁 PUBLIC", expanded=True):
                st.markdown(
                    """
                    **📄 ORDERS**
                    受注テーブル
                    `受注ID, 顧客ID, 商品ID, 金額, 日付, 地域`

                    **📄 CUSTOMERS**
                    顧客テーブル
                    `顧客ID, 名前, 地域, ランク`

                    **📄 PRODUCTS**
                    商品テーブル
                    `商品ID, 商品名, カテゴリ, 在庫数`
                    """
                )

        st.divider()

        # モード表示
        st.markdown(
            """
            <div style="
                background-color: #1E293B;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 10px;
                font-size: 0.8rem;
                color: #94A3B8;
            ">
                ⚠️ <strong>モックモード</strong><br>
                本番環境ではSnowflake<br>Cortex AIが回答します。
            </div>
            """,
            unsafe_allow_html=True,
        )
