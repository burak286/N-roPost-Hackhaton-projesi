from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AnalysisMode(str, Enum):
    OWN_POST = "own_post"
    COMPETITOR = "competitor"

    @property
    def label(self) -> str:
        if self is AnalysisMode.OWN_POST:
            return "Kendi İçeriğini Test Et"
        return "Rakip / İlham İçeriği Analiz Et"


@dataclass(frozen=True)
class BrainAnalysisResult:
    brain_activation_score: float
    activation_level: str
    active_regions: list[str]
    text_effect_summary: str
    raw_metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VisualAnalysisResult:
    visual_score: float
    hook_strength: float
    emotional_tone: str
    composition_summary: str
    color_summary: str
    visual_hook_summary: str
    raw_metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ScoreResult:
    viral_score: int
    attention_score: int
    viral_level: str
    attention_level: str
    final_decision: str


@dataclass(frozen=True)
class ReportResult:
    title: str
    markdown: str
    suggestions: list[str]
    sections: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class PostAnalysisResult:
    mode: AnalysisMode
    image_name: str
    input_text: str
    brain: BrainAnalysisResult
    visual: VisualAnalysisResult
    scores: ScoreResult
    report: ReportResult
    cache_hit: bool = False

