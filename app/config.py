from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URL: str = "mongodb://localhost:27017"
    DB_NAME: str = "product_verification_db"
    
    class Config:
        env_file = ".env"

settings = Settings()
