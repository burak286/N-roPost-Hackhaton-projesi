from __future__ import annotations

from domain.models import BrainAnalysisResult
from domain.ports import BrainActivationPort


class ResilientBrainActivationAdapter:
    def __init__(
        self,
        primary: BrainActivationPort,
        fallback: BrainActivationPort,
    ) -> None:
        self._primary = primary
        self._fallback = fallback

    def analyze_text(self, text: str) -> BrainAnalysisResult:
        try:
            return self._primary.analyze_text(text)
        except Exception as exc:
            fallback_result = self._fallback.analyze_text(text)
            metadata = dict(fallback_result.raw_metadata)
            metadata["fallback_reason"] = str(exc)
            return BrainAnalysisResult(
                brain_activation_score=fallback_result.brain_activation_score,
                activation_level=fallback_result.activation_level,
                active_regions=fallback_result.active_regions,
                text_effect_summary=(
                    f"{fallback_result.text_effect_summary} "
                    "(Geçici Gemini fallback: TRIBE v2 Llama erişimi onaylanınca otomatik gerçek model kullanılacak.)"
                ),
                raw_metadata=metadata,
            )

