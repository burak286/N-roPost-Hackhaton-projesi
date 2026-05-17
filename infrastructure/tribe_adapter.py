from __future__ import annotations

import math
import os
import pathlib
import re
from pathlib import Path
from typing import Any

from domain.models import BrainAnalysisResult


class TribeV2Adapter:
    """Adapter around the official facebookresearch/tribev2 Python package."""

    def __init__(
        self,
        model_name: str = "facebook/tribev2",
        cache_folder: str = ".cache/tribev2",
    ) -> None:
        self._model_name = model_name
        self._cache_folder = cache_folder
        self._model: Any | None = None

    def analyze_text(self, text: str) -> BrainAnalysisResult:
        model = self._load_model()
        try:
            events = self._build_word_events(text)
            preds, segments = model.predict(events=events)
        except Exception as exc:
            message = str(exc)
            if "meta-llama/Llama-3.2-3B" in message or "gated repo" in message.lower():
                raise RuntimeError(
                    "TRIBE v2 metin encoder'ı meta-llama/Llama-3.2-3B modeline erişim istiyor. "
                    "Hugging Face hesabında bu model için erişim isteğini kabul edip HF_TOKEN değerini güncelleyin."
                ) from exc
            raise

        score = self._normalize_predictions(preds)
        return BrainAnalysisResult(
            brain_activation_score=score,
            activation_level=self._activation_level(score),
            active_regions=self._active_regions_from_text(text),
            text_effect_summary=self._summary_from_score(score),
            raw_metadata={
                "model_name": self._model_name,
                "segments_preview": self._preview(segments),
                "prediction_shape": self._shape(preds),
            },
        )

    def _load_model(self) -> Any:
        if self._model is not None:
            return self._model
        self._prepare_runtime_cache()
        self._patch_pathlib_for_windows_checkpoints()
        try:
            from tribev2 import TribeModel
        except ImportError as exc:
            raise RuntimeError(
                "TRIBE v2 paketi yüklü değil. README'deki kurulum adımlarını uygulayın."
            ) from exc

        try:
            checkpoint_dir = self._resolve_checkpoint_dir()
            self._model = TribeModel.from_pretrained(
                checkpoint_dir,
                cache_folder=self._cache_folder,
                config_update={
                    "data.text_feature.device": "cpu",
                    "data.audio_feature.device": "cpu",
                    "data.video_feature.device": "cpu",
                    "data.image_feature.device": "cpu",
                },
            )
        except Exception as exc:
            raise RuntimeError(
                "TRIBE v2 modeli yüklenemedi. Hugging Face erişimi, internet bağlantısı "
                "ve gerekirse HF_TOKEN ayarını kontrol edin."
            ) from exc
        return self._model

    def _patch_pathlib_for_windows_checkpoints(self) -> None:
        if os.name == "nt":
            # Some model checkpoints/config objects are serialized on POSIX
            # systems with pathlib.PosixPath. Windows cannot instantiate that
            # class during unpickling unless it is mapped to WindowsPath.
            pathlib.PosixPath = pathlib.WindowsPath  # type: ignore[misc, assignment]

    def _resolve_checkpoint_dir(self) -> str:
        model_path = Path(self._model_name)
        if model_path.exists():
            return str(model_path)
        if "/" not in self._model_name:
            return self._model_name

        # TRIBE v2 currently converts checkpoint_dir through pathlib.Path.
        # On Windows that turns "facebook/tribev2" into "facebook\\tribev2",
        # which Hugging Face rejects as a repo id. Download the required files
        # ourselves and pass TRIBE a local directory instead.
        try:
            from huggingface_hub import hf_hub_download
        except ImportError as exc:
            raise RuntimeError("huggingface-hub paketi yüklü değil.") from exc

        checkpoint_dir = Path(self._cache_folder) / "model_files"
        checkpoint_dir.mkdir(parents=True, exist_ok=True)
        for filename in ("config.yaml", "best.ckpt"):
            downloaded = hf_hub_download(
                repo_id=self._model_name,
                filename=filename,
                local_dir=checkpoint_dir,
            )
            if not Path(downloaded).exists():
                raise RuntimeError(f"TRIBE v2 model dosyası indirilemedi: {filename}")
        return str(checkpoint_dir)

    def _prepare_runtime_cache(self) -> None:
        runtime_home = Path(".cache/runtime_home").resolve()
        huggingface_home = Path(".cache/huggingface").resolve()
        runtime_home.mkdir(parents=True, exist_ok=True)
        huggingface_home.mkdir(parents=True, exist_ok=True)

        # neuralset, a TRIBE v2 dependency, builds a cache path from Path.home()
        # at import time. Keep that cache inside the project so restricted
        # Windows folders do not break the app.
        os.environ["HOME"] = str(runtime_home)
        os.environ["USERPROFILE"] = str(runtime_home)
        os.environ.setdefault("HF_HOME", str(huggingface_home))
        os.environ.setdefault("HUGGINGFACE_HUB_CACHE", str(huggingface_home / "hub"))

    def _build_word_events(self, text: str) -> Any:
        import pandas as pd
        from neuralset.events.utils import standardize_events

        cleaned = " ".join(text.strip().split())
        tokens = re.findall(r"\w+|[^\w\s]", cleaned, flags=re.UNICODE)
        if not tokens:
            raise RuntimeError("TRIBE v2 için metinden kelime event'i üretilemedi.")

        rows = []
        cursor = 0
        start = 0.0
        for token in tokens:
            char_index = cleaned.find(token, cursor)
            if char_index < 0:
                char_index = cursor
            cursor = char_index + len(token)
            rows.append(
                {
                    "type": "Word",
                    "text": token,
                    "start": start,
                    "duration": 0.25,
                    "timeline": "default",
                    "subject": "default",
                    "language": "tr",
                    "sentence": cleaned,
                    "sentence_char": char_index,
                    "context": cleaned,
                    "modality": "caption",
                }
            )
            start += 0.28
        return standardize_events(pd.DataFrame(rows))

    def _normalize_predictions(self, preds: Any) -> float:
        values = self._flatten_numeric(preds)
        if not values:
            raise RuntimeError("TRIBE v2 boş tahmin çıktısı döndürdü.")

        mean_abs = sum(abs(value) for value in values) / len(values)
        if 0.0 <= mean_abs <= 1.0:
            return round(mean_abs, 3)

        # TRIBE predictions can be unconstrained brain-response values. This maps
        # large magnitudes smoothly into a 0..1 confidence-like activation score.
        normalized = 1.0 - math.exp(-mean_abs)
        return round(max(0.0, min(1.0, normalized)), 3)

    def _flatten_numeric(self, value: Any) -> list[float]:
        try:
            import numpy as np
            import pandas as pd
        except ImportError:
            np = None
            pd = None

        if pd is not None and isinstance(value, (pd.DataFrame, pd.Series)):
            return [float(item) for item in value.to_numpy().ravel() if self._is_number(item)]
        if np is not None and isinstance(value, np.ndarray):
            return [float(item) for item in value.ravel() if self._is_number(item)]
        if isinstance(value, dict):
            items: list[float] = []
            for child in value.values():
                items.extend(self._flatten_numeric(child))
            return items
        if isinstance(value, (list, tuple)):
            items = []
            for child in value:
                items.extend(self._flatten_numeric(child))
            return items
        if self._is_number(value):
            return [float(value)]
        return []

    def _is_number(self, value: Any) -> bool:
        try:
            number = float(value)
        except (TypeError, ValueError):
            return False
        return math.isfinite(number)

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

    def _active_regions_from_text(self, text: str) -> list[str]:
        lowered = text.lower()
        regions = ["Dikkat ağı"]
        if any(word in lowered for word in ["neden", "nasıl", "sır", "bilinmeyen"]):
            regions.append("Merak / tamamlama güdüsü")
        if any(word in lowered for word in ["kazan", "fırsat", "indirim", "ödül"]):
            regions.append("Ödül merkezi")
        if any(word in lowered for word in ["mutlu", "korku", "şaşırtıcı", "heyecan"]):
            regions.append("Duygusal işlemleme")
        if any(word in lowered for word in ["gör", "bak", "renk", "tasarım"]):
            regions.append("Görsel korteks")
        return list(dict.fromkeys(regions))[:5]

    def _summary_from_score(self, score: float) -> str:
        if score >= 0.70:
            return "Metin güçlü bir dikkat ve merak etkisi üretiyor."
        if score >= 0.50:
            return "Metin orta düzeyde aktivasyon sinyali taşıyor; daha net bir tetikleyiciyle güçlenebilir."
        return "Metin düşük aktivasyon sinyali veriyor; vaat, duygu veya merak unsurunun keskinleşmesi gerekir."

    def _preview(self, value: Any) -> str:
        text = str(value)
        return text[:500]

    def _shape(self, value: Any) -> str:
        return str(getattr(value, "shape", "unknown"))
