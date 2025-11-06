import os
from typing import Optional
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseModel):
	openai_api_key: Optional[str] = os.getenv("OPENAI_API_KEY")
	anthropic_api_key: Optional[str] = os.getenv("ANTHROPIC_API_KEY")
	llm_timeout_seconds: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "60"))

settings = Settings()

