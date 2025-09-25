from typing import Iterable
import os
from loguru import logger
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

CHAT_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
EMB_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

def embed_texts(texts: Iterable[str]) -> list[list[float]]:
    texts = [t if t else "" for t in texts]
    resp = client.embeddings.create(model=EMB_MODEL, input=list(texts))
    return [d.embedding for d in resp.data]

def chat_structured(system: str, user: str) -> str:
    logger.debug("LLM prompt user len={}", len(user))
    resp = client.chat.completions.create(
        model=CHAT_MODEL,
        messages=[{"role": "system", "content": system},
                  {"role": "user", "content": user}],
        temperature=0.1
    )
    return resp.choices[0].message.content
