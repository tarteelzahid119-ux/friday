"""Configuration management for F.R.I.D.A.Y.

This module loads settings from .env and validates them.
Think of it as the "settings book" that tells the assistant how to connect to the LLM.
"""

import os
from pathlib import Path
from typing import Literal
from dotenv import load_dotenv

# Load .env file from the project root
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)


class Config:
    """Holds all configuration settings."""
    
    # LLM Provider settings
    LLM_PROVIDER: Literal["openrouter", "groq", "ollama_cloud", "gemini"] = os.getenv(
        "LLM_PROVIDER", "openrouter"
    )
    MODEL_NAME: str = os.getenv("MODEL_NAME", "openai/gpt-4-turbo")
    
    # API Keys
    OPENROUTER_API_KEY: str | None = os.getenv("OPENROUTER_API_KEY")
    GROQ_API_KEY: str | None = os.getenv("GROQ_API_KEY")
    OLLAMA_CLOUD_API_KEY: str | None = os.getenv("OLLAMA_CLOUD_API_KEY")
    GEMINI_API_KEY: str | None = os.getenv("GEMINI_API_KEY")
    
    # Database
    DB_PATH: str = os.getenv("DB_PATH", "friday.db")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    @classmethod
    def get_llm_base_url(cls) -> str:
        """Return the base URL for the chosen LLM provider."""
        urls = {
            "openrouter": "https://openrouter.ai/api/v1",
            "groq": "https://api.groq.com/openai/v1",
            "ollama_cloud": "https://api.ollama.cloud/v1",
            "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/",
        }
        return urls.get(cls.LLM_PROVIDER, urls["openrouter"])
    
    @classmethod
    def get_api_key(cls) -> str:
        """Return the API key for the chosen provider."""
        keys = {
            "openrouter": cls.OPENROUTER_API_KEY,
            "groq": cls.GROQ_API_KEY,
            "ollama_cloud": cls.OLLAMA_CLOUD_API_KEY,
            "gemini": cls.GEMINI_API_KEY,
        }
        api_key = keys.get(cls.LLM_PROVIDER)
        if not api_key:
            raise ValueError(
                f"API key not found for provider '{cls.LLM_PROVIDER}'. "
                f"Please set the appropriate key in .env"
            )
        return api_key
    
    @classmethod
    def validate(cls) -> None:
        """Validate that all required settings are present."""
        try:
            cls.get_api_key()
        except ValueError as e:
            raise ValueError(f"Configuration validation failed: {e}")
        
        if not cls.MODEL_NAME:
            raise ValueError("MODEL_NAME must be set in .env")


# Validate on import
Config.validate()
