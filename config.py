from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    gemini_api_key: str | None
    gemini_model: str
    tribe_model_name: str
    tribe_cache_folder: str
    max_image_size_bytes: int
    app_env: str


def load_settings() -> Settings:
    load_dotenv()
    max_mb = int(os.getenv("MAX_IMAGE_SIZE_MB", "5"))
    tribe_model_name = os.getenv("TRIBE_MODEL_NAME", "facebook/tribev2").replace("\\", "/")
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        tribe_model_name=tribe_model_name,
        tribe_cache_folder=os.getenv("TRIBE_CACHE_FOLDER", ".cache/tribev2"),
        max_image_size_bytes=max_mb * 1024 * 1024,
        app_env=os.getenv("APP_ENV", "development"),
    )
