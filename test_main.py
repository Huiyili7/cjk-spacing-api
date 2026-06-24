"""单元测试 + 接口测试（含鉴权与长度限制）。"""

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

import main
from main import add_space_around_cjk, app

client = TestClient(app)


# ---- 核心逻辑：中文字之间恰好一个空格，不产生双空格/首尾空格 ----
def test_pure_english_unchanged():
    assert add_space_around_cjk("hello world") == "hello world"


def test_lone_chinese_char_unchanged():
    # 独立中文字，两侧无相邻字符，不加空格
    assert add_space_around_cjk("中") == "中"


def test_two_chinese_single_space():
    assert add_space_around_cjk("你好") == "你 好"


def test_mixed():
    assert add_space_around_cjk("你好world") == "你 好 world"


def test_english_between_chinese():
    assert add_space_around_cjk("a中b") == "a 中 b"


def test_empty():
    assert add_space_around_cjk("") == ""


def test_digits_and_punct():
    assert add_space_around_cjk("价格99元!") == "价 格 99 元 !"


def test_no_double_space_between_chinese():
    # 关键回归点：相邻中文之间只能有 1 个空格
    result = add_space_around_cjk("好好好")
    assert result == "好 好 好"
    assert "  " not in result


def test_existing_english_spacing_preserved():
    # 不改动英文内部已有空格
    assert add_space_around_cjk("foo  bar 中") == "foo  bar 中"


def test_no_leading_or_trailing_space():
    out = add_space_around_cjk("好abc好")
    assert out == "好 abc 好"
    assert out == out.strip()


def test_reviewer_example():
    # 来自评审反馈的真实样例
    src = "好adsf asdf12 a!你a aa好好! !好2 好好好world好"
    expected = "好 adsf asdf12 a! 你 a aa 好 好 ! ! 好 2 好 好 好 world 好"
    assert add_space_around_cjk(src) == expected


# ---- 鉴权 ----
def test_no_key_required_when_unset(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", None)
    resp = client.post("/space", json={"text": "你好"})
    assert resp.status_code == 200
    assert resp.json() == {"result": "你 好"}


def test_valid_key_accepted(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "secret")
    resp = client.post("/space", json={"text": "a中b"}, headers={"X-API-Key": "secret"})
    assert resp.status_code == 200
    assert resp.json() == {"result": "a 中 b"}


def test_invalid_key_rejected(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "secret")
    resp = client.post("/space", json={"text": "中"}, headers={"X-API-Key": "wrong"})
    assert resp.status_code == 401


def test_missing_key_rejected(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "secret")
    resp = client.post("/space", json={"text": "中"})
    assert resp.status_code == 401


# ---- 长度限制 ----
def test_text_too_long_rejected(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", None)
    too_long = "中" * (main.MAX_TEXT_LENGTH + 1)
    resp = client.post("/space", json={"text": too_long})
    assert resp.status_code == 422  # pydantic 校验失败


def test_text_at_limit_accepted(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", None)
    at_limit = "a" * main.MAX_TEXT_LENGTH
    resp = client.post("/space", json={"text": at_limit})
    assert resp.status_code == 200
