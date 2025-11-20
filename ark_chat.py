import os
import sys
import json
import requests

def main():
    base_url = os.getenv("ARK_BASE_URL", "https://ark.cn-beijing.volces.com/api/v3")
    model = os.getenv("ARK_MODEL_ID")
    api_key = os.getenv("ARK_API_KEY")

    if not api_key or not model:
        print("缺少环境变量: ARK_API_KEY 或 ARK_MODEL_ID", file=sys.stderr)
        sys.exit(1)

    endpoint = base_url.rstrip("/") + "/chat/completions"
    user_text = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "你好"

    payload = {
        "model": model,
        "messages": [
            {"role": "user", "content": user_text}
        ],
    }

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    try:
        resp = requests.post(endpoint, headers=headers, data=json.dumps(payload), timeout=60)
    except requests.RequestException as e:
        print(f"请求失败: {e}", file=sys.stderr)
        sys.exit(2)

    try:
        data = resp.json()
    except ValueError:
        print(f"响应非JSON: 状态码 {resp.status_code}", file=sys.stderr)
        print(resp.text)
        sys.exit(3)

    if resp.status_code >= 400 or "error" in data:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        sys.exit(4)

    choices = data.get("choices") or []
    if not choices:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        sys.exit(5)

    content = choices[0].get("message", {}).get("content", "")
    print(content)

if __name__ == "__main__":
    main()