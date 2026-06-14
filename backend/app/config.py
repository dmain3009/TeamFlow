from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TeamFlow"
    database_url: str = "sqlite:///./teamflow.db"
    secret_key: str = "teamflow-dev-secret-change-in-production"
    access_token_expire_hours: int = 24
    cors_origins: str = "http://localhost:5173"
    debug: bool = True
    algorithm: str = "HS256"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
