from __future__ import annotations

from dataclasses import dataclass

from application.analyze_post import AnalyzePostUseCase
from application.reverse_engineer import ReverseEngineerUseCase
from config import Settings, load_settings
from infrastructure.cache import JsonFileCache
from infrastructure.gemini_brain_fallback import GeminiBrainFallbackAdapter
from infrastructure.gemini_llm import GeminiReportAdapter
from infrastructure.gemini_vision import GeminiVisionAdapter
from infrastructure.local_fallbacks import (
    LocalBrainFallbackAdapter,
    LocalReportFallbackAdapter,
    LocalVisualFallbackAdapter,
    QuotaFallbackAdapter,
)


@dataclass(frozen=True)
class Container:
    settings: Settings
    analyze_post_use_case: AnalyzePostUseCase
    reverse_engineer_use_case: ReverseEngineerUseCase


def build_container() -> Container:
    settings = load_settings()
    cache = JsonFileCache()
    visual_analyzer = QuotaFallbackAdapter(
        primary=GeminiVisionAdapter(
            api_key=settings.gemini_api_key,
            model_name=settings.gemini_model,
        ),
        fallback=LocalVisualFallbackAdapter(),
    )
    brain_analyzer = QuotaFallbackAdapter(
        primary=GeminiBrainFallbackAdapter(
            api_key=settings.gemini_api_key,
            model_name=settings.gemini_model,
        ),
        fallback=LocalBrainFallbackAdapter(),
    )
    report_generator = QuotaFallbackAdapter(
        primary=GeminiReportAdapter(
            api_key=settings.gemini_api_key,
            model_name=settings.gemini_model,
        ),
        fallback=LocalReportFallbackAdapter(),
    )

    analyze_post = AnalyzePostUseCase(
        visual_analyzer=visual_analyzer,
        brain_analyzer=brain_analyzer,
        report_generator=report_generator,
        cache=cache,
        max_image_size_bytes=settings.max_image_size_bytes,
    )
    reverse_engineer = ReverseEngineerUseCase(
        visual_analyzer=visual_analyzer,
        brain_analyzer=brain_analyzer,
        report_generator=report_generator,
        cache=cache,
        max_image_size_bytes=settings.max_image_size_bytes,
    )
    return Container(
        settings=settings,
        analyze_post_use_case=analyze_post,
        reverse_engineer_use_case=reverse_engineer,
    )
