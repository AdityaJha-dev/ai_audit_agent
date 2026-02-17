import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    MODEL_NAME = "gpt-4-turbo"  # Using gpt-4-turbo for better context handling
    TEMPERATURE = 0
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    DATA_DIR = "data"
    
    if not OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY not found in .env file")

# Ensure data directory exists
os.makedirs(Config.DATA_DIR, exist_ok=True)