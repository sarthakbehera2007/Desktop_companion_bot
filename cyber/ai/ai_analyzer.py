import requests
import json
import sys


LLM_URL = "http://127.0.0.1:8080/v1/chat/completions"


def analyze_with_llm(findings):

    prompt = f"""
You are ROOT, a defensive cybersecurity analyst.

Analyze the Windows telemetry below.

Rules:
- PowerShell alone is NOT malicious.
- Do not claim malware without sufficient evidence.
- Be conservative.
- Do not recommend destructive actions.
- Do not execute commands.

Return ONLY JSON:

{{
  "risk": "LOW|MEDIUM|HIGH",
  "reason": "short explanation",
  "recommendation": "safe next step"
}}

Telemetry:
{json.dumps(findings, indent=2)}
"""

    payload = {
        "model": "Qwen3-4B",
        "messages": [
            {
                "role": "system",
                "content": "You are a defensive cybersecurity analyst."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.1,
        "max_tokens": 300
    }

    response = requests.post(
        LLM_URL,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    data = response.json()

    return data["choices"][0]["message"]["content"]


def get_real_findings():

    # Import our existing detector
    sys.path.insert(0, r"E:\ROOT\cyber\checkers")

    from process_risk import scan_processes

    return scan_processes()


if __name__ == "__main__":

    print("\n==============================")
    print("       ROOT CYBER AI")
    print("==============================\n")

    print("Collecting Windows telemetry...")

    findings = get_real_findings()

    print(f"Security events found: {len(findings)}")

    if not findings:
        print("\nNo security indicators detected.")
        sys.exit(0)

    print("\nSending findings to local Llama/Qwen...\n")

    try:

        result = analyze_with_llm(findings)

        print("===== AI ANALYSIS =====")
        print(result)

    except requests.exceptions.ConnectionError:

        print("ERROR: Local Llama/Qwen server is not running.")
        print("Expected server: http://127.0.0.1:8080")

    except Exception as e:

        print(f"ERROR: {e}")