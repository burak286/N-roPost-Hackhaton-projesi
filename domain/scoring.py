from __future__ import annotations

from domain.models import AnalysisMode, ScoreResult


def clamp01(value: float) -> float:
    return max(0.0, min(1.0, float(value)))


def score_level(score: int) -> str:
    if score >= 85:
        return "Çok yüksek"
    if score >= 70:
        return "Yüksek"
    if score >= 50:
        return "Orta"
    if score >= 30:
        return "Düşük"
    return "Çok düşük"


def final_decision(mode: AnalysisMode, score: int) -> str:
    if mode is AnalysisMode.OWN_POST:
        if score >= 85:
            return "Paylaşmaya değer"
        if score >= 70:
            return "Güçlü ama küçük iyileştirme önerilir"
        if score >= 50:
            return "Orta potansiyel, düzenlenmeli"
        return "Paylaşmadan önce ciddi revizyon önerilir"

    if score >= 85:
        return "Çok güçlü viral yapı"
    if score >= 70:
        return "Güçlü dikkat mekanizması"
    if score >= 50:
        return "Bazı etkili unsurlar var"
    return "Viral yapı zayıf"


def viral_power_score(brain_activation_score: float, visual_score: float) -> int:
    brain = clamp01(brain_activation_score)
    visual = clamp01(visual_score)
    return round((brain * 0.60 + visual * 0.40) * 100)


def attention_score(
    brain_activation_score: float,
    hook_strength: float,
    visual_score: float,
) -> int:
    brain = clamp01(brain_activation_score)
    hook = clamp01(hook_strength)
    visual = clamp01(visual_score)
    return round((brain * 0.50 + hook * 0.35 + visual * 0.15) * 100)


def calculate_scores(
    mode: AnalysisMode,
    brain_activation_score: float,
    visual_score: float,
    hook_strength: float,
) -> ScoreResult:
    viral = viral_power_score(brain_activation_score, visual_score)
    attention = attention_score(brain_activation_score, hook_strength, visual_score)
    decision_base = attention if mode is AnalysisMode.OWN_POST else viral

    return ScoreResult(
        viral_score=viral,
        attention_score=attention,
        viral_level=score_level(viral),
        attention_level=score_level(attention),
        final_decision=final_decision(mode, decision_base),
    )

