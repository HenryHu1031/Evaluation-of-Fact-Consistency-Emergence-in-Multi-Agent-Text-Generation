"""Environment configuration for Factool. """
try:
    # pydantic v2
    from pydantic_settings import BaseSettings
    from pydantic import Field
except ImportError:
    # pydantic v1 fallback
    from pydantic import BaseSettings, Field  # type: ignore


class FactoolEnvConfig(BaseSettings):
    """Environment configuration for Factool."""

    openai_api_key: str | None = Field(
        default=None,
        env="OPENAI_API_KEY",
        description="API key for OpenAI",
    )

    serper_api_key: str | None = Field(
        default=None,
        env="SERPER_API_KEY",
        description="Key for Serper",
    )

    scraper_api_key: str | None = Field(
        default=None,
        env="SCRAPER_API_KEY",
        description="Key for Scraper",
    )


factool_env_config = FactoolEnvConfig()
