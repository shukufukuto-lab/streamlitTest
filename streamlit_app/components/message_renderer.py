import streamlit as st
import plotly.express as px
import pandas as pd
from lib.types import Message, ContentBlock


def render_message(message: Message):
    role = message.role
    avatar = "🔷" if role == "assistant" else "👤"
    with st.chat_message(role, avatar=avatar):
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
            fig = px.line(
                df, x=block.x_key, y=block.y_key,
                title=block.chart_title,
                color_discrete_sequence=["#29B5E8"],
            )
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "chart_bar":
            df = pd.DataFrame(block.content)
            # 顧客ランキングなど横棒グラフ用（y_keyが顧客名など縦軸が文字列の場合）
            if block.y_key and block.y_key in df.columns and df[block.y_key].dtype == object:
                fig = px.bar(
                    df, x=block.x_key, y=block.y_key,
                    orientation="h",
                    title=block.chart_title,
                    color_discrete_sequence=["#29B5E8"],
                )
            else:
                fig = px.bar(
                    df, x=block.x_key, y=block.y_key,
                    title=block.chart_title,
                    color_discrete_sequence=["#29B5E8"],
                )
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "chart_pie":
            df = pd.DataFrame(block.content)
            fig = px.pie(
                df, names=block.names_col, values=block.values_col,
                title=block.chart_title,
                color_discrete_sequence=["#29B5E8", "#10B981", "#F59E0B", "#8B5CF6", "#EF4444"],
            )
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "chart_area":
            df = pd.DataFrame(block.content)
            fig = px.area(
                df, x=block.x_key, y=block.y_key,
                title=block.chart_title,
                color_discrete_sequence=["#29B5E8"],
            )
            _apply_dark_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        case "metrics":
            cols = st.columns(len(block.content))
            for col, metric in zip(cols, block.content):
                with col:
                    st.metric(
                        label=metric["label"],
                        value=metric["value"],
                        delta=metric.get("delta"),
                    )


def _apply_dark_theme(fig):
    """Plotlyチャートにダークテーマを適用"""
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#F1F5F9",
    )
