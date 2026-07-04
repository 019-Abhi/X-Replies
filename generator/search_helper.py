import requests
import yaml

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

TAVILY_API_KEY = config["tavily"]["api_key"]

def fetch_tweet_context(query):
    """
    Queries Tavily search for recent football facts/statistics 
    to enrich the prompt context for Ollama.
    """
    if not TAVILY_API_KEY or "YOUR_TAVILY" in TAVILY_API_KEY:
        return "No search key configured. Rely on internal historical knowledge."

    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": f"{query} recent football statistics facts",
        "search_depth": "basic",
        "include_answer": True,
        "max_results": 2
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            # If Tavily generated a clean direct answer string, use that
            if data.get("answer"):
                return data["answer"]
            
            # Fallback: combine the snippet results
            snippets = [results.get("content", "") for results in data.get("results", [])]
            return " ".join(snippets)
    except Exception as e:
        print(f"⚠️ Search optimization failed: {e}")
    
    return "Could not retrieve real-time data."