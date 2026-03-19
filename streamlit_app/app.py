import streamlit as st
from lib.types import Message, ContentBlock
from components.sidebar import render_sidebar
from components.chat_area import render_chat_area

# [SiS移行時削除] ↓この行はSiSでは不要・削除すること
st.set_page_config(
    page_title="Snowflake AI Analytics",
    page_icon="🔷",
    layout="wide",
    initial_sidebar_state="expanded",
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
                ),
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
