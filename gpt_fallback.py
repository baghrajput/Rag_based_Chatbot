# gpt_fallback.py
import os
import requests


OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
HF_TOKEN = os.environ.get("HF_API_TOKEN")

# Model settings
OPENAI_MODEL = "gpt-4o-mini"
HF_GEN_MODEL = "gpt2"  # ✅ Open access model — no license acceptance needed

def call_openai_fallback(question: str, max_tokens: int = 200) -> str:
    import openai
    openai.api_key = OPENAI_KEY
    resp = openai.ChatCompletion.create(
        model=OPENAI_MODEL,
        messages=[
            {"role": "system", "content": "You are a helpful assistant. Keep answers concise."},
            {"role": "user", "content": question}
        ],
        max_tokens=max_tokens,
        temperature=0.3,
    )
    return resp.choices[0].message.content.strip()

def call_hf_inference(question: str, max_tokens: int = 200) -> str:
    url = f"https://api-inference.huggingface.co/models/{HF_GEN_MODEL}"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    payload = {
        "inputs": question,
        "parameters": {
            "max_new_tokens": max_tokens,
            "temperature": 0.3
        }
    }
    r = requests.post(url, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    out = r.json()
    
    if isinstance(out, dict) and out.get("error"):
        raise RuntimeError(out["error"])
    if isinstance(out, list) and len(out) and "generated_text" in out[0]:
        return out[0]["generated_text"].strip()
    return str(out)

def call_gpt_fallback(question: str, summary_max_tokens: int = 80) -> str:
    """Call a GPT provider and return a short summary of the answer."""
    if OPENAI_KEY:
        full_answer = call_openai_fallback(question, max_tokens=400)
    elif HF_TOKEN:
        full_answer = call_hf_inference(question, max_tokens=400)
    else:
        raise RuntimeError("No GPT API key found. Set OPENAI_API_KEY or HF_API_TOKEN in environment.")
    
    # Simple summary
    if OPENAI_KEY:
        prompt = f"Summarize the following answer in <= {summary_max_tokens} tokens, keep it concise:\n\n{full_answer}"
        summary = call_openai_fallback(prompt, max_tokens=summary_max_tokens)
        return summary
    
    return (full_answer[:500] + "...") if len(full_answer) > 500 else full_answer
