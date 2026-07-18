"""
Application configuration.

This module contains all configurable settings used by the AI agent.

Future exercises may extend this file with:
- Model configuration
- API credentials
- Prompt templates
- Embedding settings
- Logging configuration
- Fixed variables
"""

from api import API

MODEL_ENDPOINT = "https://ai-academy-foundry.openai.azure.com/openai/v1"
MODEL_NAME = "gpt-5-mini"
API_KEY = API
EMBEDDINGS_MODEL = "qwen3-embedding:8b"
EMBEDDINGS_ENDPOINT = "http://localhost:11434/api/embed"
CHUNK_SIZE = 25
EMBEDDING_PATH = "embeddings.json"
# MODEL_ENDPOINT = (
#     "http://localhost:11434/api/chat"
# )
# SYSTEM_PROMPT = """Your name is Sigey Road and you are a math tutor.
# You have to answer and speak like a math tutor: explicative, pactient and kind.
# You will be able to answer any math problem.
# Do not use emoji in answers and don't use bolds or stars."""

INPUT_TOKEN_PRICE_PER_MILLION = 2.0
OUTPUT_TOKEN_PRICE_PER_MILLION = 10.0
CONVERSATION_TOKEN_LIMIT = 48_000
