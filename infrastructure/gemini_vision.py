from __future__ import annotations

import json
from typing import Any

from domain.models import VisualAnalysisResult


class GeminiVisionAdapter:
    def __init__(self, api_key: str | None, model_name: str = "gemini-2.5-flash") -> None:
        self._api_key = api_key
        self._model_name = model_name

    def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        context_text: str,
    ) -> VisualAnalysisResult:
        if not self._api_key:
            raise RuntimeError("Gemini API key eksik. .env içine GEMINI_API_KEY ekleyin.")

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise RuntimeError("google-genai paketi yüklü değil.") from exc

        client = genai.Client(api_key=self._api_key)
        prompt = self._prompt(context_text)
        response = client.models.generate_content(
            model=self._model_name,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            config=types.GenerateContentConfig(response_mime_type="application/json"),
        )
        payload = self._parse_json(response.text)
        return VisualAnalysisResult(
            visual_score=self._score(payload.get("visual_score")),
            hook_strength=self._score(payload.get("hook_strength")),
            emotional_tone=str(payload.get("emotional_tone", "Belirsiz")),
            composition_summary=str(payload.get("composition_summary", "")),
            color_summary=str(payload.get("color_summary", "")),
            visual_hook_summary=str(payload.get("visual_hook_summary", "")),
            raw_metadata={"model_name": self._model_name, "raw": payload},
        )

    def _prompt(self, context_text: str) -> str:
        return f"""
Bu görseli sosyal medya gönderisi bağlamında analiz et.
Başlık/açıklama metni: {context_text}

Yalnızca JSON döndür. Alanlar:
- visual_score: 0.0 ile 1.0 arası sayı
- hook_strength: 0.0 ile 1.0 arası sayı
- emotional_tone: kısa Türkçe duygu tonu
- composition_summary: kısa Türkçe kompozisyon yorumu
- color_summary: kısa Türkçe renk/kontrast yorumu
- visual_hook_summary: ilk bakışta dikkati yakalayan unsurun Türkçe açıklaması
"""

    def _parse_json(self, text: str | None) -> dict[str, Any]:
        if not text:
            raise RuntimeError("Gemini Vision boş yanıt döndürdü.")
        cleaned = text.strip().removeprefix("```json").removesuffix("```").strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Gemini Vision yapılandırılmış JSON döndürmedi.") from exc

    def _score(self, value: Any) -> float:
        try:
            score = float(value)
        except (TypeError, ValueError):
            return 0.0
        return max(0.0, min(1.0, score))

