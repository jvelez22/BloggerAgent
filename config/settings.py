from os import getenv
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Application configuration settings."""
    
    # API Settings
    APP_NAME: str = "Content Creator Agent API"
    APP_VERSION: str = "1.0.0"
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Model Settings - GPT-4o-mini via OpenRouter for all agents
    MODEL_NAME: str = "gpt-4o-mini"
    MODEL_PROVIDER: str = "openai"
    BASE_URL: str = "https://openrouter.ai/api/v1"
    API_KEY: str = getenv("OPENROUTER_API_KEY", "")
    
    # Tavily Search Tool
    TAVILY_API_KEY: str = getenv("TAVILY_API_KEY", "")
    
    # Workflow Settings
    WORKFLOW_ENTRY_NODE: str = "scavenger"


settings = Settings()
