# CJK Spacing API

输入一段中英文混合文本，为其中**每个中文字符两侧补一个空格**，使每个中文字与
相邻字符之间恰好有一个空格；英文、数字、标点等非中文内容保持原样。

## 规则

- 处理对象：CJK 中文字符（统一汉字 + 扩展 A + 兼容汉字）
- 处理方式：仅在「中文字符」与「紧邻的非空白字符」之间插入 1 个空格
  - 两个中文之间 → **1 个**空格（不会出现双空格）
  - 中文与英文/数字/标点之间 → 1 个空格
  - 不改动英文内部已有空格，不产生首尾多余空格
- 示例：
  - `"你好world"` → `"你 好 world"`
  - `"a中b"` → `"a 中 b"`
  - `"价格99元!"` → `"价 格 99 元 !"`
  - `"中"` → `"中"`（独立中文字，两侧无相邻字符，不加空格）

## 安装

```bash
pip install -r requirements.txt
```

## 配置（环境变量）

| 变量 | 说明 | 默认 |
|---|---|---|
| `API_KEY` | 接口密钥。设置后，调用 `/space` 必须在请求头带 `X-API-Key`。**不设置则关闭鉴权（仅本地调试用）** | 无 |
| `MAX_TEXT_LENGTH` | `text` 字段最大字符数，超出返回 422 | 10000 |

## 运行

```powershell
# 本地调试（无鉴权）
uvicorn main:app --reload

# 启用鉴权 + 自定义长度上限
$env:API_KEY = "your-secret-key"
$env:MAX_TEXT_LENGTH = "5000"
uvicorn main:app --reload
```

启动后访问交互式文档：http://127.0.0.1:8000/docs

## 接口

### POST /space

请求头（启用鉴权时必填）：`X-API-Key: your-secret-key`

请求体：

```json
{ "text": "你好world" }
```

响应：

```json
{ "result": "你 好 world" }
```

错误码：
- `401` — API Key 缺失或错误（仅在配置了 `API_KEY` 时）
- `422` — `text` 缺失或超过 `MAX_TEXT_LENGTH`

### GET /health

健康检查，返回 `{"status": "ok"}`。

## curl 示例

```bash
curl -X POST http://127.0.0.1:8000/space \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-secret-key" \
  -d "{\"text\": \"你好world\"}"
```

## 测试

```bash
pip install pytest httpx
pytest
```

## 部署（Render）

本仓库含 `render.yaml` 蓝图，可一键部署到 [Render](https://render.com)：

1. Render → New + → Blueprint → 连接本仓库
2. 在服务的 Environment 里填 `API_KEY`（自定义密钥）
3. 部署完成后得到公网地址，调用 `https://<your-service>.onrender.com/space`

> 免费档在闲置约 15 分钟后会休眠，下次请求需等待约 50 秒冷启动。
