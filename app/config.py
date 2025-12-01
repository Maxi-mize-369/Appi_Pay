import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # App
    APP_NAME: str = "Aptos Pay"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/aptos_pay")
    
    # JWT
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Photon
    PHOTON_API_KEY: str = os.getenv("PHOTON_API_KEY", "")
    PHOTON_BASE_URL: str = os.getenv("PHOTON_BASE_URL", "https://api.photon.com")
    
    # Aptos
    APTOS_NODE_URL: str = os.getenv("APTOS_NODE_URL", "https://fullnode.devnet.aptoslabs.com/v1")
    APTOS_FAUCET_URL: str = os.getenv("APTOS_FAUCET_URL", "https://faucet.devnet.aptoslabs.com")

    # Groq / AI
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    
    # CORS
    ALLOWED_ORIGINS: list = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000").split(",")

settings = Settings()