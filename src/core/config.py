from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    # string de conexion con la base de datos
    database_url: str = 'postgresql+psycopg://postgres:1234@localhost:5432/ecommerce_db'
    jwt_secret: SecretStr
    jwt_expiration_minutes: int = 30

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
