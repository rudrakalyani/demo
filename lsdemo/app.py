import os
import time
from langchain_google_genai import ChatGoogleGenerativeAI
from langsmith import traceable
 
# ------------------------
# 1. Setup API keys
# ------------------------
os.environ["GOOGLE_API_KEY"] = "AIzaSyAFMSG9Z8rEXe-b9TC51PPWpeE9lyjSdno"
os.environ["LANGSMITH_API_KEY"] = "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"
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "gemini-observability-demo"
 
# ------------------------
# 2. Initialize Gemini model
# ------------------------
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash")
 
# ------------------------
# 3. Traceable function with extra observability
# ------------------------
@traceable
def analyze_text(prompt: str, user_id: str = "guest"):
    """Send a prompt to Gemini and log usage + metadata."""
 
    start = time.time()
    response = llm.invoke(prompt)
    latency = round(time.time() - start, 2)
 
    # Extract token usage (dict instead of object)
    usage = getattr(response, "usage_metadata", None)
    if usage:
        prompt_tokens = usage.get("prompt_token_count")
        completion_tokens = usage.get("candidates_token_count")
        total_tokens = usage.get("total_token_count")
    else:
        prompt_tokens = completion_tokens = total_tokens = None
 
    metadata = {
        "user_id": user_id,
        "latency_seconds": latency,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": total_tokens,
    }
 
    return {
        "content": response.content,
        "observability": metadata,
    }
 
# ------------------------
# 4. Run example
# ------------------------
if __name__ == "__main__":
    result = analyze_text(
        "Summarize the benefits of observability in AI systems in 3 bullet points.",
        user_id="user-1234",
    )
    print("Response:", result["content"])
    print("Metadata:", result["observability"])