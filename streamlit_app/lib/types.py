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
