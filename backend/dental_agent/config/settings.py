import os
from dotenv import load_dotenv

load_dotenv()

# xAI Configuration
XAI_API_KEY = os.getenv("XAI_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "grok-4")
TEMPERATURE = float(os.getenv("TEMPERATURE", "0"))
