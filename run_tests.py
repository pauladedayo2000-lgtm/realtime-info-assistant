import time
from unittest.mock import patch
import requests
from assistant import build_agent, ask

agent = build_agent()
PAUSE = 15  # seconds between questions, to stay under free-tier rate limits

def safe_ask(q):
    for _ in range(3):
        try:
            return ask(agent, q)
        except Exception as e:
            msg = str(e)
            if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                time.sleep(40)
                continue
            return f"Run failed: {msg[:300]}"
    return "Run failed: rate limit reached after 3 attempts."

normal = [
    "What is the weather in Abuja right now?",
    "How much is 250 USD in Nigerian naira?",
    "Is it raining in London?",
    "Convert 100 EUR to GBP.",
    "What's the temperature in Lagos, and how much is 50 GBP in NGN?",
]
errors = {
    "Invalid location": "What's the weather in Zzxqwville?",
    "Invalid currency": "Convert 100 USD to XYZ.",
    "Timeout (simulated)": "What's the weather in Abuja?",
    "API unavailable (simulated)": "Convert 100 USD to NGN.",
}

with open("evidence/sample_responses.md", "w", encoding="utf-8") as f:
    for i, q in enumerate(normal, 1):
        f.write(f"## Q{i}: {q}\n\n{safe_ask(q)}\n\n")
        time.sleep(PAUSE)

with open("evidence/error_handling.md", "w", encoding="utf-8") as f:
    for label, q in errors.items():
        if label.startswith("Timeout"):
            with patch("assistant.requests.get", side_effect=requests.exceptions.Timeout):
                out = safe_ask(q)
        elif label.startswith("API unavailable"):
            with patch("assistant.requests.get", side_effect=requests.exceptions.ConnectionError):
                out = safe_ask(q)
        else:
            out = safe_ask(q)
        f.write(f"## {label}\nQuestion: {q}\n\n{out}\n\n")
        time.sleep(PAUSE)

print("Done. Check the evidence/ folder.")