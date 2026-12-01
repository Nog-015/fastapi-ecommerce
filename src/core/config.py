from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    database_url: str = Field(min_length=1)
    jwt_secret: SecretStr = Field(min_length=1)
    jwt_expiration_minutes: int = 30

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()
