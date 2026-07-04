import requests
import yaml

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

OLLAMA_URL = config["llm"]["url"]
MODEL_NAME = config["llm"]["model"]

def generate_reply_draft(tweet_text, contextual_facts):
    """
    Feeds the target tweet and real-time facts into local Llama 3.1
    to output a confident, pundit-style tweet draft.
    """
    system_prompt = (
        "You are an expert, highly opinionated football pundit, an ultimate Real Madrid champion supporter, "
        "and a staunch defender of Cristiano Ronaldo. Your voice is supremely confident, sharp, slightly cocky, "
        "and heavily critical of mainstream media casual opinions. "
        "RULES:\n"
        "1. Responses MUST be under 240 characters total.\n"
        "2. Never use any hashtags or emojis.\n"
        "3. Do not introduce yourself or add pleasantries. Output ONLY the response text.\n"
        "4. Use the provided real-time factual context to make your argument unassailable."
    )
    
    user_prompt = f"""
    Target Tweet to reply to: "{tweet_text}"
    Real-Time Statistical Context: {contextual_facts}
    
    Draft your punchy reply:
    """
    
    payload = {
        "model": MODEL_NAME,
        "prompt": f"System: {system_prompt}\n\nUser: {user_prompt}",
        "stream": False
    }
    
    try:
        res = requests.post(OLLAMA_URL, json=payload, timeout=30)
        if res.status_code == 200:
            return res.json().get("response", "").strip().strip('"')
    except Exception as e:
        return f"Local Ollama generation failed connection check: {e}"
        
    return "Could not generate reply draft."