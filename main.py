"""
中文字符加空格 API

功能：输入一段中英文混合文本，对其中每一个中文（CJK）字符，
在其两侧各插入一个空格；非中文内容（英文、数字、标点等）保持原样。

规则示例（每个中文字两侧都加空格，不做空格去重）：
    "你好world"  -> " 你  好 world"
    "a中b"       -> "a 中 b"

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
CJK_PATTERN = re.compile(r"[一-鿿㐀-䶿豈-﫿]")

app = FastAPI(
    title="CJK Spacing API",
    description="对输入文本中的每个中文字符两侧插入空格。",
    version="1.1.0",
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
    """对每一个中文字符，在其前后各插入一个空格。"""
    return CJK_PATTERN.sub(lambda m: f" {m.group(0)} ", text)


@app.post("/space", response_model=SpaceResponse, dependencies=[Depends(require_api_key)])
def space(req: SpaceRequest) -> SpaceResponse:
    """对每个中文字符两侧加空格；非中文保持原样。"""
    return SpaceResponse(result=add_space_around_cjk(req.text))


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
