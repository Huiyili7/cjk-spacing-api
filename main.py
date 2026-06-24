"""
中文字符加空格 API

功能：输入一段中英文混合文本，为其中的每个中文（CJK）字符两侧加空格，
使每个中文字与相邻字符之间恰好有一个空格；非中文内容（英文、数字、
标点等）原样保留，且不改动英文内部已有的空格、不产生首尾多余空格。

规则示例：
    "你好world"   -> "你 好 world"
    "a中b"        -> "a 中 b"
    "价格99元!"    -> "价 格 99 元 !"
    "中"          -> "中"          （独立中文字，两侧无相邻字符，不加空格）

安全：
    - API Key 鉴权：请求头 X-API-Key，密钥取自环境变量 API_KEY。
      未配置 API_KEY 时鉴权关闭（仅用于本地调试）。
    - 请求体长度限制：text 字段最大 MAX_TEXT_LENGTH 字符（默认 10000）。
"""

import os
import re

from fastapi import Depends, FastAPI, Header, HTTPException, status
from pydantic import BaseModel, Field

# ---- 配置（从环境变量读取）----
API_KEY = os.getenv("API_KEY")  # 未设置则关闭鉴权
MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "10000"))

# CJK 中文字符范围：
#   一-鿿  CJK 统一汉字（最常用）
#   㐀-䶿  CJK 扩展 A
#   豈-﫿  CJK 兼容汉字
_CJK = r"一-鿿㐀-䶿豈-﫿"

# 在中文字符“后面”补空格：当其后紧跟非空白字符时（含另一个中文字）。
_AFTER_CJK = re.compile(rf"(?<=[{_CJK}])(?=\S)")
# 在中文字符“前面”补空格：当其前面紧挨非空白字符时。
_BEFORE_CJK = re.compile(rf"(?<=\S)(?=[{_CJK}])")

app = FastAPI(
    title="CJK Spacing API",
    description="为输入文本中的每个中文字符两侧补一个空格（相邻合并为单空格）。",
    version="2.0.0",
)


def require_api_key(x_api_key: str | None = Header(default=None)) -> None:
    """校验请求头 X-API-Key。未配置 API_KEY 时跳过校验。"""
    if API_KEY is None:
        return
    if x_api_key != API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )


class SpaceRequest(BaseModel):
    text: str = Field(
        ...,
        max_length=MAX_TEXT_LENGTH,
        description="待处理的中英文混合文本",
        examples=["你好world"],
    )


class SpaceResponse(BaseModel):
    result: str = Field(..., description="处理后的文本")


def add_space_around_cjk(text: str) -> str:
    """为每个中文字符两侧加空格，相邻处合并为单个空格，不留首尾空格。

    仅在“中文字符”与“紧邻的非空白字符”之间插入空格，因此：
      - 两个中文之间得到 1 个空格；
      - 中文与英文/数字/标点之间得到 1 个空格；
      - 不会产生双空格，不会改动英文内部已有空格，不会加首尾空格。
    """
    text = _AFTER_CJK.sub(" ", text)
    text = _BEFORE_CJK.sub(" ", text)
    return text


@app.post("/space", response_model=SpaceResponse, dependencies=[Depends(require_api_key)])
def space(req: SpaceRequest) -> SpaceResponse:
    """为每个中文字符两侧加空格（相邻合并为单空格）；非中文保持原样。"""
    return SpaceResponse(result=add_space_around_cjk(req.text))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
