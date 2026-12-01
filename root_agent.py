import requests

QWEN_URL = "http://127.0.0.1:8080/v1/chat/completions"

def ask_root(text):
    payload = {
        "messages": [
            {
                "role": "system",
                "content": "You are ROOT, a local AI companion robot. Be concise, friendly, and practical."
            },
            {
                "role": "user",
                "content": text
            }
        ],
        "temperature": 0.7,
        "max_tokens": 256
    }

    response = requests.post(
        QWEN_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()
    return data["choices"][0]["message"]["content"]

if __name__ == "__main__":
    while True:
        user_text = input("\nYou: ")

        if user_text.lower() in ["exit", "quit"]:
            break

        print("\nROOT:", ask_root(user_text))
