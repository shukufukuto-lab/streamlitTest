import time
import streamlit as st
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

    # ユーザーメッセージを即時表示
    render_message(st.session_state.messages[-1])

    # AI応答生成（ローディング表示）
    with st.chat_message("assistant", avatar="🔷"):
        with st.spinner("分析中..."):
            time.sleep(1.2)  # ローディング演出
            response = get_mock_response(user_input)

    st.session_state.messages.append(response)
