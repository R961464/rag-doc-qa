# 大模型 API 调用规范

## 一、请求地址

主流厂商都兼容 OpenAI 格式，接口路径统一为：

```
{BASE_URL}/chat/completions
```

不同平台的 BASE_URL 不同：

| 平台 | BASE_URL | 常用模型 |
|---|---|---|
| DeepSeek | https://api.deepseek.com/v1 | deepseek-chat |
| 阿里云百炼 | https://dashscope.aliyuncs.com/compatible-mode/v1 | qwen-plus |

## 二、请求头

```
Authorization: Bearer sk-xxxxxxxx
Content-Type: application/json
```

`Bearer` 和密钥之间必须有一个空格，缺少空格会导致 401。

## 三、请求体

```json
{
  "model": "deepseek-chat",
  "messages": [
    {"role": "system", "content": "你是一个简洁的助手"},
    {"role": "user", "content": "你好"}
  ],
  "temperature": 0.7,
  "max_tokens": 500
}
```

### role 只能取三个值

- `system`：系统设定，控制模型行为
- `user`：用户输入
- `assistant`：模型回复

role 不是"身份名称"。想在提示词里让模型扮演"严厉的老师"，那个描述要放进 `content`，role 仍然写 `system`。

### temperature 控制什么

temperature 不控制"对不对"，它控制"这次的回答和上次像不像"。

- `0`：几乎不随机，适合输出 JSON、抽取字段、分类
- `0.7`：日常对话
- `1.2 以上`：创意写作、起名

### max_tokens 控制什么

只控制**输出**长度，不控制输入。设得过小会导致回答被截断在半句话上。设大不会多花钱，因为按实际用量计费。

## 四、响应结构

```json
{
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "你好，有什么可以帮你？"
      }
    }
  ],
  "usage": {
    "prompt_tokens": 24,
    "completion_tokens": 12,
    "total_tokens": 36
    }
}
```

取值路径：

```python
answer = data["choices"][0]["message"]["content"]
```

`choices` 是复数，因为可以一次要求多个候选回答（请求体里加 `"n": 3`）。

## 五、状态码含义

| 状态码 | 含义 | 常见原因 |
|---|---|---|
| 200 | 成功 | — |
| 401 | 未认证 | 密钥错误、Bearer 后缺空格、密钥已失效 |
| 402 | 余额不足 | 账户没充值 |
| 404 | 找不到 | BASE_URL 少了 /v1，或模型名写错 |
| 422 | 请求体不合法 | 缺少必填字段、键名拼错、messages 格式不对 |
| 429 | 请求过频 | 触发限流，需要退避重试 |

## 六、计费说明

按 token 计费，输入和输出分别计价，输出单价通常更高。

`prompt_tokens` 是你发过去的内容，`completion_tokens` 是模型生成的内容，`total_tokens` 是两者之和。

多轮对话时，每一轮都要把历史全部发过去，所以 prompt_tokens 会一轮比一轮大。这是上下文成本持续增长的根本原因。
