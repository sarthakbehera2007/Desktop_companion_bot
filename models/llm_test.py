import requests
import json

LLM_URL = "http://127.0.0.1:8080/completion"

prompt = """
You are a cybersecurity risk analyzer.

Analyze this Wi-Fi finding:

SSID: CYBER-LAB-OPEN
Security: OPEN
Authentication: None
Encryption: None

Return ONLY this format:

Risk Level: [1-3]
Risk Score: [1-5]
Explanation: [short explanation]
Mitigation Strategy: [short mitigation]

Scale:
Risk Level 1 = Low
Risk Level 2 = Medium
Risk Level 3 = High

Risk Score:
1 = Very Low
2 = Low
3 = Medium
4 = High
5 = Very High
"""

payload = {
    "prompt": prompt,
    "n_predict": 150,
    "temperature": 0.1,
    "stream": False
}

try:
    print("[AI] Connecting to local Qwen...")

    response = requests.post(
        LLM_URL,
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    result = response.json()

    answer = result.get("content", "").strip()

    print("\n========== CYBER AI RESULT ==========\n")
    print(answer)
    print("\n=====================================\n")

except requests.exceptions.ConnectionError:
    print("[ERROR] Qwen server is not running.")
    print("Start llama-server on 127.0.0.1:8080")

except requests.exceptions.Timeout:
    print("[ERROR] Qwen response timed out.")

except Exception as e:
    print("[ERROR]", e)