"""
データアクセス抽象化層。
フェーズ2でSnowparkに差し替える際の差分を最小化するための抽象層。
"""
import pandas as pd


def get_session():
    """Snowparkセッションを返す。ローカルではNoneを返す。"""
    return None  # Snowparkセッション不使用


def is_snowflake_environment() -> bool:
    """SiS環境かどうかを判定"""
    try:
        from snowflake.snowpark.context import get_active_session  # type: ignore
        get_active_session()
        return True
    except Exception:
        return False


# フェーズ2でのSiS対応イメージ（実装不要・コメントで記載）
# def run_query(sql: str) -> pd.DataFrame:
#     """SQLを実行してDataFrameを返す。
#     SiS環境ではSnowparkセッション経由で実行。
#     ローカルではダミーデータを返す。
#     """
#     if is_snowflake_environment():
#         session = get_active_session()
#         return session.sql(sql).to_pandas()
#     else:
#         return get_mock_dataframe(sql)  # ローカルのダミーデータを返す

# def get_mock_dataframe(sql: str) -> pd.DataFrame:
#     """SQLに応じてローカルのダミーデータを返すスタブ。
#     フェーズ1ではmock_responses.pyで直接DataFrameを生成するため未使用。
#     フェーズ2移行期にローカルテスト用として活用する想定。
#
#     例:
#     if "ORDERS" in sql.upper():
#         return pd.DataFrame({...})  # ORDERSテーブルのダミーデータ
#     elif "CUSTOMERS" in sql.upper():
#         return pd.DataFrame({...})  # CUSTOMERSテーブルのダミーデータ
#     """
#     raise NotImplementedError("get_mock_dataframe is not implemented yet")
