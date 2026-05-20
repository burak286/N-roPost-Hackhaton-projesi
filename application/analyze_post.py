from __future__ import annotations

import hashlib
from concurrent.futures import ThreadPoolExecutor

from application.dto import AnalysisServiceError, AnalyzePostRequest, ValidationError
from domain.models import AnalysisMode, PostAnalysisResult
from domain.ports import (
    BrainActivationPort,
    CachePort,
    ReportGeneratorPort,
    VisualAnalysisPort,
)
from domain.scoring import calculate_scores


SUPPORTED_MIME_TYPES = {"image/jpeg", "image/png"}
MAX_TEXT_LENGTH = 1000
MIN_TEXT_LENGTH = 5
ANALYSIS_PIPELINE_VERSION = "v4-gemini-quota-fallback"


class AnalyzePostUseCase:
    def __init__(
        self,
        visual_analyzer: VisualAnalysisPort,
        brain_analyzer: BrainActivationPort,
        report_generator: ReportGeneratorPort,
        cache: CachePort,
        max_image_size_bytes: int,
    ) -> None:
        self._visual_analyzer = visual_analyzer
        self._brain_analyzer = brain_analyzer
        self._report_generator = report_generator
        self._cache = cache
        self._max_image_size_bytes = max_image_size_bytes

    def execute(self, request: AnalyzePostRequest) -> PostAnalysisResult:
        self._validate_request(request)
        cache_key = self._cache_key(request)
        cached = self._cache.get(cache_key)
        if cached is not None:
            return PostAnalysisResult(
                mode=cached.mode,
                image_name=cached.image_name,
                input_text=cached.input_text,
                brain=cached.brain,
                visual=cached.visual,
                scores=cached.scores,
                report=cached.report,
                cache_hit=True,
            )

        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                visual_future = executor.submit(
                    self._visual_analyzer.analyze_image,
                    request.image_bytes,
                    request.mime_type,
                    request.text,
                )
                brain_future = executor.submit(
                    self._brain_analyzer.analyze_text,
                    request.text,
                )
                visual = visual_future.result()
                brain = brain_future.result()

            scores = calculate_scores(
                mode=request.mode,
                brain_activation_score=brain.brain_activation_score,
                visual_score=visual.visual_score,
                hook_strength=visual.hook_strength,
            )
            report = self._report_generator.generate_report(
                mode=request.mode,
                text=request.text,
                brain=brain,
                visual=visual,
                scores=scores,
            )
        except Exception as exc:
            raise AnalysisServiceError(str(exc)) from exc

        result = PostAnalysisResult(
            mode=request.mode,
            image_name=request.image_name,
            input_text=request.text,
            brain=brain,
            visual=visual,
            scores=scores,
            report=report,
        )
        self._cache.set(cache_key, result)
        return result

    def _validate_request(self, request: AnalyzePostRequest) -> None:
        if request.mode not in {AnalysisMode.OWN_POST, AnalysisMode.COMPETITOR}:
            raise ValidationError("Geçersiz analiz modu.")
        if not request.image_bytes:
            raise ValidationError("Lütfen bir görsel yükleyin.")
        if request.mime_type not in SUPPORTED_MIME_TYPES:
            raise ValidationError("Desteklenen görsel formatları JPG, JPEG ve PNG'dir.")
        if len(request.image_bytes) > self._max_image_size_bytes:
            raise ValidationError("Görsel boyutu 5 MB sınırını aşmamalıdır.")

        text = request.text.strip()
        if not text:
            raise ValidationError("Başlık/açıklama metni boş olamaz.")
        if len(text) < MIN_TEXT_LENGTH:
            raise ValidationError("Metin en az 5 karakter olmalıdır.")
        if len(text) > MAX_TEXT_LENGTH:
            raise ValidationError("Metin 1000 karakterden uzun olamaz.")

    def _cache_key(self, request: AnalyzePostRequest) -> str:
        image_hash = hashlib.sha256(request.image_bytes).hexdigest()
        text_hash = hashlib.sha256(request.text.strip().encode("utf-8")).hexdigest()
        return f"{ANALYSIS_PIPELINE_VERSION}:{request.mode.value}:{image_hash}:{text_hash}"
