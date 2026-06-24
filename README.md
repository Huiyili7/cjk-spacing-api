# CJK Spacing API

输入一段中英文混合文本，对其中**每一个中文字符两侧各插入一个空格**；
英文、数字、标点等非中文内容保持原样。

## 规则

- 处理对象：CJK 中文字符（统一汉字 + 扩展 A + 兼容汉字）
- 处理方式：每个中文字符前后各加 1 个空格，**不做空格去重**
  - `"你好world"` → `" 你  好 world"`（相邻中文之间出现 2 个空格）
  - `"a中b"` → `"a 中 b"`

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
{ "result": " 你  好 world" }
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
pip install pytest
pytest
```
