from typing import Annotated

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: Annotated[str, Field(..., description="DB HOST")]
    DB_PORT: Annotated[int, Field(default=3306, description="DB PORT")]
    DB_USER: Annotated[str, Field(..., description="DB USER")]
    DB_PASSWORD: Annotated[str, Field(..., description="DB PASSWORD")]
    DB_NAME: Annotated[str, Field(..., description="DB NAME")]

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
