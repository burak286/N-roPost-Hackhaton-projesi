from __future__ import annotations

from application.analyze_post import AnalyzePostUseCase


class ReverseEngineerUseCase(AnalyzePostUseCase):
    """Separate use case name for competitor analysis while sharing the same pipeline."""

