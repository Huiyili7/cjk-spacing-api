"""单元测试 + 接口测试（含鉴权与长度限制）。"""

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

import main
from main import add_space_around_cjk, app

client = TestClient(app)


# ---- 核心逻辑 ----
def test_pure_english_unchanged():
    assert add_space_around_cjk("hello world") == "hello world"


def test_single_chinese_char():
    assert add_space_around_cjk("中") == " 中 "


def test_mixed():
    # 每个中文字两侧都加空格，相邻中文之间会产生两个空格
    assert add_space_around_cjk("你好world") == " 你  好 world"


def test_english_between_chinese():
    assert add_space_around_cjk("a中b") == "a 中 b"


def test_empty():
    assert add_space_around_cjk("") == ""


def test_digits_and_punct_unchanged():
    assert add_space_around_cjk("价格99元!") == " 价  格 99 元 !"


# ---- 鉴权 ----
def test_no_key_required_when_unset(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", None)
    resp = client.post("/space", json={"text": "你好"})
    assert resp.status_code == 200
    assert resp.json() == {"result": " 你  好 "}


def test_valid_key_accepted(monkeypatch):
    monkeypatch.setattr(main, "API_KEY", "secret")
    resp = client.post("/space", json={"text": "中"}, headers={"X-API-Key": "secret"})
    assert resp.status_code == 200
    assert resp.json() == {"result": " 中 "}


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
