from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from newsapi import NewsApiClient
from openai import OpenAI
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv()

# ---- Load API Keys ----
news_api_key = os.getenv("NEWS_API_KEY")
if not news_api_key:
    raise ValueError("NEWS_API_KEY environment variable is required")

openai_api_key = os.getenv("OPENAI_API_KEY")
if not openai_api_key:
    raise ValueError("OPENAI_API_KEY environment variable is required")

# ---- Initialize Clients ----
newsapi = NewsApiClient(api_key=news_api_key)
openai_client = OpenAI(api_key=openai_api_key)

# ---- FastAPI App ----
app = FastAPI(title="MCP News + GPT4 Server", version="1.0.0")

# ---- CORS Middleware ----
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, you might want to restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---- Pydantic Models ----
class TopicRequest(BaseModel):
    topic: str
    page_size: int = 5

class NewsSummaryResponse(BaseModel):
    topic: str
    total_results: int
    headlines: List[str]
    summary: str

# ---- Health Check ----
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "MCP News + GPT4 Server is running"}

# ---- Tools List ----
@app.get("/tools")
async def list_tools():
    tools = [
        {
            "name": "get_top_headlines_summary",
            "description": "Fetch top headlines for a topic and summarize using GPT-4",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Topic to search for"},
                    "page_size": {"type": "integer", "description": "Number of articles to return (default: 5)"}
                },
                "required": ["topic"]
            }
        }
    ]
    return {"tools": tools}

# ---- News + GPT-4 Summary Endpoint ----
@app.post("/get_top_headlines_summary", response_model=NewsSummaryResponse)
async def get_top_headlines_summary(request: TopicRequest):
    try:
        # Step 1: Get articles from NewsAPI
        articles = newsapi.get_everything(
            q=request.topic, 
            page_size=request.page_size,
            language='en',
            sort_by='relevancy'
        )
        
        if not articles.get("articles"):
            raise HTTPException(status_code=404, detail="No articles found.")

        # Step 2: Extract headlines
        headlines = [
            f"{a.get('title', 'No title')} — {a.get('source', {}).get('name', 'Unknown source')}"
            for a in articles["articles"]
        ]

        # Step 3: Summarize with GPT-4
        prompt_text = (
            f"Here are some news headlines about {request.topic}:\n\n"
            + "\n".join(headlines) +
            "\n\nSummarize these headlines in 3-4 sentences for a general audience."
        )

        gpt_response = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful news summarizer."},
                {"role": "user", "content": prompt_text}
            ],
            temperature=0.7
        )

        summary = gpt_response.choices[0].message.content.strip()

        return NewsSummaryResponse(
            topic=request.topic,
            total_results=articles.get("totalResults", 0),
            headlines=headlines,
            summary=summary
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching/summarizing news: {str(e)}")

# ---- Run server manually ----
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
