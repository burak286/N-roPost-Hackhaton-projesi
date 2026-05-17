from __future__ import annotations

from typing import Protocol

from domain.models import (
    AnalysisMode,
    BrainAnalysisResult,
    PostAnalysisResult,
    ReportResult,
    ScoreResult,
    VisualAnalysisResult,
)


class BrainActivationPort(Protocol):
    def analyze_text(self, text: str) -> BrainAnalysisResult:
        """Return estimated brain activation for a post caption."""


class VisualAnalysisPort(Protocol):
    def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        context_text: str,
    ) -> VisualAnalysisResult:
        """Return social-media-oriented visual analysis."""


class ReportGeneratorPort(Protocol):
    def generate_report(
        self,
        mode: AnalysisMode,
        text: str,
        brain: BrainAnalysisResult,
        visual: VisualAnalysisResult,
        scores: ScoreResult,
    ) -> ReportResult:
        """Return a Turkish report for the selected analysis mode."""


class CachePort(Protocol):
    def get(self, key: str) -> PostAnalysisResult | None:
        """Return cached analysis, if present."""

    def set(self, key: str, value: PostAnalysisResult) -> None:
        """Persist analysis result."""

