import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Whisper configuration
    WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "base")
    
    # LLM configuration
    USE_CLOUD_QA = os.getenv("USE_CLOUD_QA", "false").lower() == "true"
    CLOUD_LLM_PROVIDER = os.getenv("CLOUD_LLM_PROVIDER", "none")
    CLOUD_LLM_MODEL = os.getenv("CLOUD_LLM_MODEL", "")
    CLOUD_LLM_API_KEY = os.getenv("CLOUD_LLM_API_KEY", "")
    
    # Question generation
    MAX_QUESTION_INTERVAL_SEC = int(os.getenv("MAX_QUESTION_INTERVAL_SEC", "30"))
    SAFETY_KEYWORDS = os.getenv("SAFETY_KEYWORDS", "diagnosis, medication, bank, password, SSN, abuse").split(", ")
    
    # Data management
    DATA_DIR = os.getenv("DATA_DIR", "../data")
    RETENTION_DAYS = int(os.getenv("RETENTION_DAYS", "90"))
    
    # Server configuration
    HOST = os.getenv("HOST", "0.0.0.0")
    PORT = int(os.getenv("PORT", "8000"))
    
    # Ensure data directory exists
    os.makedirs(DATA_DIR, exist_ok=True)

config = Config()
