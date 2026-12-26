import httpx

from app.core.config import settings


class ModelError(RuntimeError):
    """Safe to display without disclosing provider payloads."""


def generate_text(system: str, prompt: str) -> str:
    base = settings.llm_base_url.rstrip("/")
    key = settings.llm_api_key.strip()
    if not settings.llm_model.strip() or not base:
        raise ModelError("请配置后端模型地址和名称。")
    headers = {}
    data = {
        "model": settings.llm_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        "stream": False,
    }
    if httpx.URL(base).host == "api.deepseek.com":
        if not key:
            raise ModelError("请在后端 .env 填写 CREATORMIND_LLM_API_KEY 并重启后端。")
        data["thinking"] = {"type": "disabled"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    try:
        response = httpx.post(f"{base}/chat/completions", headers=headers, json=data, timeout=90)
        response.raise_for_status()
        choice = response.json()["choices"][0]
        if choice.get("finish_reason") == "length":
            raise ModelError("生成内容超出限制，请减少目标字数。")
        text = choice["message"]["content"]
    except httpx.TimeoutException:
        raise ModelError("模型请求超时，请重试。") from None
    except httpx.HTTPStatusError as exc:
        message = {
            401: "模型密钥无效，请检查后端配置。",
            402: "模型账户余额不足。",
            429: "模型请求频繁，请稍后重试。",
        }.get(exc.response.status_code, "模型服务暂不可用。")
        raise ModelError(message) from None
    except (httpx.HTTPError, ValueError, IndexError, TypeError, KeyError, AttributeError):
        raise ModelError("模型连接失败或响应格式异常。") from None
    if not isinstance(text, str) or not text.strip():
        raise ModelError("模型没有返回正文，请重试。")
    return text.strip()
