import os
from google import genai

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
EMBEDDING_MODEL = "text-embedding-004"

async def generate_embedding(text: str) -> list[float]:
    result = await client.aio.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
    )
    return result.embeddings[0].values
