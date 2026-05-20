from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import dotenv_values, load_dotenv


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
    env_values = _dotenv_values_without_bom()
    max_mb = int(os.getenv("MAX_IMAGE_SIZE_MB", "5"))
    gemini_api_key = _get_env("GEMINI_API_KEY", env_values)
    gemini_model = _get_env("GEMINI_MODEL", env_values, "gemini-2.5-flash")
    tribe_model_name = _get_env(
        "TRIBE_MODEL_NAME", env_values, "facebook/tribev2"
    ).replace("\\", "/")
    tribe_cache_folder = _get_env("TRIBE_CACHE_FOLDER", env_values, ".cache/tribev2")
    app_env = _get_env("APP_ENV", env_values, "development")
    return Settings(
        gemini_api_key=gemini_api_key,
        gemini_model=gemini_model,
        tribe_model_name=tribe_model_name,
        tribe_cache_folder=tribe_cache_folder,
        max_image_size_bytes=max_mb * 1024 * 1024,
        app_env=app_env,
    )


def _dotenv_values_without_bom() -> dict[str, str]:
    values = dotenv_values(".env")
    cleaned: dict[str, str] = {}
    for key, value in values.items():
        if key is None or value is None:
            continue
        cleaned[key.lstrip("\ufeff")] = value
    return cleaned


def _get_env(
    key: str,
    dotenv_values_: dict[str, str],
    default: str | None = None,
) -> str | None:
    return os.getenv(key) or dotenv_values_.get(key) or default
