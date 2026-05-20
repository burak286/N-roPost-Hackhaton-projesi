from __future__ import annotations

import json
from typing import Any

from domain.models import (
    AnalysisMode,
    BrainAnalysisResult,
    ReportResult,
    ScoreResult,
    VisualAnalysisResult,
)


class GeminiReportAdapter:
    def __init__(self, api_key: str | None, model_name: str = "gemini-2.5-flash") -> None:
        self._api_key = api_key
        self._model_name = model_name

    def generate_report(
        self,
        mode: AnalysisMode,
        text: str,
        brain: BrainAnalysisResult,
        visual: VisualAnalysisResult,
        scores: ScoreResult,
    ) -> ReportResult:
        if not self._api_key:
            raise RuntimeError("Gemini API key eksik. .env içine GEMINI_API_KEY ekleyin.")

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai paketi yüklü değil.") from exc

        client = genai.Client(api_key=self._api_key)
        response = client.models.generate_content(
            model=self._model_name,
            contents=self._prompt(mode, text, brain, visual, scores),
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        payload = self._parse_json(response.text)
        return ReportResult(
            title=str(payload.get("title", "NöroPost Analiz Raporu")),
            markdown=str(payload.get("markdown", "")),
            suggestions=[str(item) for item in payload.get("suggestions", [])],
            sections={str(k): str(v) for k, v in payload.get("sections", {}).items()},
        )

    def _prompt(
        self,
        mode: AnalysisMode,
        text: str,
        brain: BrainAnalysisResult,
        visual: VisualAnalysisResult,
        scores: ScoreResult,
    ) -> str:
        mode_instruction = (
            "Kullanıcının kendi içeriği için paylaşma kararı odaklı rapor üret."
            if mode is AnalysisMode.OWN_POST
            else "Rakip/ilham içeriği için tersine mühendislik ve strateji raporu üret."
        )
        return f"""
NöroPost için Türkçe, sade ve aksiyon alınabilir analiz raporu üret.
{mode_instruction}

Metin:
{text}

Skorlar:
- Viral güç: {scores.viral_score} ({scores.viral_level})
- Dikkat: {scores.attention_score} ({scores.attention_level})
- Final karar: {scores.final_decision}

Metin/beyin aktivasyonu analizi:
- Beyin aktivasyon skoru: {brain.brain_activation_score}
- Seviye: {brain.activation_level}
- Tahmini etki alanları: {", ".join(brain.active_regions)}
- Metin etkisi: {brain.text_effect_summary}

Gemini Vision analizi:
- Görsel skor: {visual.visual_score}
- Hook gücü: {visual.hook_strength}
- Duygu tonu: {visual.emotional_tone}
- Kompozisyon: {visual.composition_summary}
- Renk/kontrast: {visual.color_summary}
- Görsel hook: {visual.visual_hook_summary}

Yalnızca JSON döndür. Alanlar:
- title: kısa rapor başlığı
- markdown: kullanıcıya gösterilecek tam rapor
- suggestions: 3-5 maddelik öneri listesi
- sections: kısa bölüm başlıkları ve metinlerinden oluşan nesne
"""

    def _parse_json(self, text: str | None) -> dict[str, Any]:
        if not text:
            raise RuntimeError("Gemini LLM boş yanıt döndürdü.")
        cleaned = text.strip().removeprefix("```json").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini LLM yapılandırılmış JSON döndürmedi.") from exc
