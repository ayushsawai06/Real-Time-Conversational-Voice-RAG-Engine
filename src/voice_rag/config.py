from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Conversational Voice RAG"
    app_env: str = "development"
    mistral_api_key: str = ""
    mistral_model: str = "mistral-small-latest"
    elevenlabs_api_key: str = ""
    elevenlabs_voice_id: str = ""
    whisper_model: str = "base"
    chunk_size: int = 800
    chunk_overlap: int = 100
    top_k: int = 4


settings = Settings()
