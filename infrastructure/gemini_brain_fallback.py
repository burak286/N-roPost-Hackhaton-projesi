from __future__ import annotations

import json
from typing import Any

from domain.models import BrainAnalysisResult


class GeminiBrainFallbackAdapter:
    """Temporary brain-score estimator used while TRIBE's gated text encoder is pending."""

    def __init__(self, api_key: str | None, model_name: str = "gemini-2.5-flash") -> None:
        self._api_key = api_key
        self._model_name = model_name

    def analyze_text(self, text: str) -> BrainAnalysisResult:
        if not self._api_key:
            raise RuntimeError("Gemini API key eksik; TRIBE fallback metin analizi çalışamaz.")

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai paketi yüklü değil.") from exc

        client = genai.Client(api_key=self._api_key)
        response = client.models.generate_content(
            model=self._model_name,
            contents=self._prompt(text),
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        payload = self._parse_json(response.text)
        score = self._score(payload.get("brain_activation_score"))
        regions = payload.get("active_regions") or ["Dikkat ağı"]
        if not isinstance(regions, list):
            regions = ["Dikkat ağı"]

        return BrainAnalysisResult(
            brain_activation_score=score,
            activation_level=str(payload.get("activation_level") or self._activation_level(score)),
            active_regions=[str(item) for item in regions[:5]],
            text_effect_summary=str(payload.get("text_effect_summary") or self._summary_from_score(score)),
            raw_metadata={
                "source": "gemini_fallback",
                "model_name": self._model_name,
                "note": "TRIBE v2 gerçek entegrasyonu korunuyor; gated Llama erişimi onaylanana kadar Gemini fallback kullanıldı.",
            },
        )

    def _prompt(self, text: str) -> str:
        return f"""
NöroPost için sosyal medya açıklama metnini analiz et.
Bu çıktı tıbbi iddia değildir; yalnızca içerik stratejisi için tahmini dikkat,
merak ve duygusal etki temalarını üret.

Metin:
{text}

Yalnızca JSON döndür. Alanlar:
- brain_activation_score: 0.0 ile 1.0 arası sayı
- activation_level: Çok düşük, Düşük, Orta, Yüksek veya Çok yüksek
- active_regions: 3-5 kısa Türkçe tahmini etki alanı etiketi
- text_effect_summary: kısa Türkçe açıklama
"""

    def _parse_json(self, text: str | None) -> dict[str, Any]:
        if not text:
            raise RuntimeError("Gemini fallback boş yanıt döndürdü.")
        cleaned = text.strip().removeprefix("```json").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini fallback yapılandırılmış JSON döndürmedi.") from exc

    def _score(self, value: Any) -> float:
        try:
            score = float(value)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(1.0, score))

    def _activation_level(self, score: float) -> str:
        if score >= 0.85:
            return "Çok yüksek"
        if score >= 0.70:
            return "Yüksek"
        if score >= 0.50:
            return "Orta"
        if score >= 0.30:
            return "Düşük"
        return "Çok düşük"

    def _summary_from_score(self, score: float) -> str:
        if score >= 0.70:
            return "Metin güçlü bir dikkat, merak veya duygu tetikleyicisi taşıyor."
        if score >= 0.50:
            return "Metin orta düzeyde dikkat etkisi taşıyor; daha net bir vaatle güçlenebilir."
        return "Metnin dikkat etkisi zayıf; merak, duygu veya somut fayda daha görünür olmalı."

