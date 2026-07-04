import time
from generator.search_helper import fetch_tweet_context
from generator.ollama import generate_reply_draft
from bot.discord_bot import dispatch_notification

def execute_mock_pipeline():
    # Simulated incoming tweet pulled from your target keywords list
    mock_tweet = {
        "url": "https://x.com/classic_pundit/status/123456789",
        "text": "Ronaldo only scored goals because of his service, he never could turn big games around alone."
    }
    
    print("🎯 Step 1: Processing simulated timeline item...")
    print(f"Found Tweet: '{mock_tweet['text']}'")
    
    print("\n🔍 Step 2: Triggering Tavily RAG context search...")
    search_context = fetch_tweet_context("Cristiano Ronaldo Champions League knockout goals records")
    print(f"Retrieved Facts: {search_context[:120]}...")
    
    print("\n🧠 Step 3: Prompting local Llama 3.1 via Ollama (Tone verification)...")
    start_time = time.time()
    reply_draft = generate_reply_draft(mock_tweet["text"], search_context)
    print(f"Generated Draft ({round(time.time() - start_time, 2)}s):\n-> {reply_draft}")
    
    print("\n📡 Step 4: Pushing layout to private Discord server...")
    dispatch_notification(mock_tweet["url"], mock_tweet["text"], reply_draft)
    print("\n✅ End-to-end processing test completed.")

if __name__ == "__main__":
    execute_mock_pipeline()