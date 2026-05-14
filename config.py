"""
config.py
Centralized configuration management.
Reads from environment variables to ensure the application remains environment-agnostic.
"""
import os
from dotenv import load_dotenv

# Load environment variables from a .env file if it exists (for local development)
load_dotenv()

class Config:
    # Identity Provider (IdP) Settings
    TOKENINFO_URL = os.environ.get(
        "TOKENINFO_URL", 
        "https://www.googleapis.com/oauth2/v3/tokeninfo"
    )
    
    # The exact Client ID registered with your IdP
    CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "your-client-id-here")
    
    # Security: CORS Allowed Origins
    ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "*").split(",")
    
    # Server Settings
    PORT = int(os.environ.get("PORT", 8080))

# Instantiate for easy import
config = Config()