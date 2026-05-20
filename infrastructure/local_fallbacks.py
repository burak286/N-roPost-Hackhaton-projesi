from __future__ import annotations

import hashlib
from io import BytesIO

from PIL import Image, ImageStat

from domain.models import (
    AnalysisMode,
    BrainAnalysisResult,
    ReportResult,
    ScoreResult,
    VisualAnalysisResult,
)


def is_quota_error(error: Exception) -> bool:
    text = str(error).lower()
    return "429" in text or "resource_exhausted" in text or "quota" in text


class LocalBrainFallbackAdapter:
    def analyze_text(self, text: str) -> BrainAnalysisResult:
        lowered = text.lower()
        triggers = [
            "şok",
            "iddia",
            "neden",
            "nasıl",
            "yalancı",
            "sır",
            "büyük",
            "son dakika",
            "?",
        ]
        emotion_words = ["korku", "heyecan", "şaşırtıcı", "skandal", "tartışma"]
        score = 0.38 + min(0.34, len(text) / 1000) + sum(t in lowered for t in triggers) * 0.045
        score += sum(word in lowered for word in emotion_words) * 0.035
        score = max(0.0, min(0.96, score))

        regions = ["Dikkat ağı"]
        if any(word in lowered for word in ["neden", "nasıl", "?", "sır"]):
            regions.append("Merak / tamamlama güdüsü")
        if any(word in lowered for word in ["şok", "skandal", "iddia", "yalancı"]):
            regions.append("Duygusal işlemleme")
        if any(word in lowered for word in ["indirim", "fırsat", "kazan", "ödül"]):
            regions.append("Ödül merkezi")

        return BrainAnalysisResult(
            brain_activation_score=round(score, 3),
            activation_level=_level_from_float(score),
            active_regions=regions,
            text_effect_summary=(
                "Gemini kotası dolduğu için geçici yerel demo analizi kullanıldı. "
                "Metin; merak, duygu ve tartışma tetikleyicilerine göre yaklaşık olarak skorlandı."
            ),
            raw_metadata={"source": "local_demo_fallback", "reason": "gemini_quota"},
        )


class LocalVisualFallbackAdapter:
    def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        context_text: str,
    ) -> VisualAnalysisResult:
        try:
            image = Image.open(BytesIO(image_bytes)).convert("RGB")
            stat = ImageStat.Stat(image.resize((96, 96)))
            means = stat.mean
            variance = sum(stat.var) / 3
            brightness = sum(means) / (3 * 255)
            contrast = max(0.0, min(1.0, (variance ** 0.5) / 90))
            color_spread = (max(means) - min(means)) / 255
            visual_score = max(0.25, min(0.9, 0.35 + contrast * 0.35 + color_spread * 0.2))
            hook_strength = max(0.25, min(0.92, visual_score * 0.72 + (1 - abs(brightness - 0.5)) * 0.2))
        except Exception:
            visual_score = _stable_score(image_bytes, 0.48, 0.78)
            hook_strength = _stable_score(image_bytes + b"hook", 0.46, 0.82)

        return VisualAnalysisResult(
            visual_score=round(visual_score, 3),
            hook_strength=round(hook_strength, 3),
            emotional_tone="Dikkat odaklı, merak uyandırıcı",
            composition_summary="Gemini kotası dolduğu için görsel yerel demo ölçümleriyle değerlendirildi.",
            color_summary="Kontrast, parlaklık ve renk dağılımı yaklaşık olarak ölçüldü.",
            visual_hook_summary=(
                "Görselin ilk bakış etkisi; kontrast, parlak alanlar ve kompozisyon yoğunluğu üzerinden "
                "yaklaşık olarak yorumlandı."
            ),
            raw_metadata={"source": "local_demo_fallback", "reason": "gemini_quota"},
        )


class LocalReportFallbackAdapter:
    def generate_report(
        self,
        mode: AnalysisMode,
        text: str,
        brain: BrainAnalysisResult,
        visual: VisualAnalysisResult,
        scores: ScoreResult,
    ) -> ReportResult:
        title = (
            "NöroPost Demo Analiz Raporu"
            if mode is AnalysisMode.OWN_POST
            else "NöroPost Rakip İçerik Demo Raporu"
        )
        markdown = f"""
## Genel Karar
**{scores.final_decision}**

Gemini API kotası dolduğu için bu rapor geçici yerel demo fallback ile üretildi. Skorlar, metindeki dikkat tetikleyicileri ve görselin temel kontrast/parlaklık ölçümleri üzerinden yaklaşık hesaplandı.

## Skor Özeti
- Dikkat skoru: **{scores.attention_score}/100** ({scores.attention_level})
- Viral güç: **{scores.viral_score}/100** ({scores.viral_level})
- Beyin aktivasyonu: **{brain.activation_level}**

## İçgörü
Metin tarafında öne çıkan etki: {brain.text_effect_summary}

Görsel tarafta öne çıkan hook: {visual.visual_hook_summary}
"""
        suggestions = [
            "Gemini kotası yenilendiğinde aynı içeriği tekrar analiz edip gerçek multimodal raporu üret.",
            "Başlıktaki merak unsurunu koru, ama yanıltıcı veya kesin iddia gibi algılanabilecek ifadeleri dikkatli kullan.",
            "Görselde ilk bakışta okunabilen güçlü bir odak noktası bırak.",
            "Paylaşım metnini yorum almaya açık tek bir net soruyla bitir.",
        ]
        return ReportResult(
            title=title,
            markdown=markdown.strip(),
            suggestions=suggestions,
            sections={
                "Demo modu": "Gemini quota dolduğu için geçici yerel fallback aktif.",
                "Metin": brain.text_effect_summary,
                "Görsel": visual.visual_hook_summary,
            },
        )


class QuotaFallbackAdapter:
    def __init__(self, primary: object, fallback: object) -> None:
        self._primary = primary
        self._fallback = fallback

    def analyze_text(self, text: str) -> BrainAnalysisResult:
        try:
            return self._primary.analyze_text(text)
        except Exception as exc:
            if not is_quota_error(exc):
                raise
            return self._fallback.analyze_text(text)

    def analyze_image(
        self,
        image_bytes: bytes,
        mime_type: str,
        context_text: str,
    ) -> VisualAnalysisResult:
        try:
            return self._primary.analyze_image(image_bytes, mime_type, context_text)
        except Exception as exc:
            if not is_quota_error(exc):
                raise
            return self._fallback.analyze_image(image_bytes, mime_type, context_text)

    def generate_report(
        self,
        mode: AnalysisMode,
        text: str,
        brain: BrainAnalysisResult,
        visual: VisualAnalysisResult,
        scores: ScoreResult,
    ) -> ReportResult:
        try:
            return self._primary.generate_report(mode, text, brain, visual, scores)
        except Exception as exc:
            if not is_quota_error(exc):
                raise
            return self._fallback.generate_report(mode, text, brain, visual, scores)


def _level_from_float(score: float) -> str:
    if score >= 0.85:
        return "Çok yüksek"
    if score >= 0.70:
        return "Yüksek"
    if score >= 0.50:
        return "Orta"
    if score >= 0.30:
        return "Düşük"
    return "Çok düşük"


def _stable_score(seed: bytes, low: float, high: float) -> float:
    digest = hashlib.sha256(seed).digest()
    ratio = int.from_bytes(digest[:4], "big") / 0xFFFFFFFF
    return low + (high - low) * ratio

