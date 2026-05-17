from __future__ import annotations

from dataclasses import dataclass

from domain.models import AnalysisMode


@dataclass(frozen=True)
class AnalyzePostRequest:
    mode: AnalysisMode
    image_bytes: bytes
    image_name: str
    mime_type: str
    text: str


class ValidationError(ValueError):
    pass


class AnalysisServiceError(RuntimeError):
    pass

