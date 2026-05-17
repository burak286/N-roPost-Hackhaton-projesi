from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

from domain.models import (
    AnalysisMode,
    BrainAnalysisResult,
    PostAnalysisResult,
    ReportResult,
    ScoreResult,
    VisualAnalysisResult,
)


class JsonFileCache:
    def __init__(self, cache_path: str = ".cache/analysis_cache.json") -> None:
        self._cache_path = Path(cache_path)
        self._cache_path.parent.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> PostAnalysisResult | None:
        data = self._load()
        payload = data.get(key)
        if payload is None:
            return None
        return self._deserialize_result(payload)

    def set(self, key: str, value: PostAnalysisResult) -> None:
        data = self._load()
        data[key] = self._to_jsonable(value)
        self._cache_path.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _load(self) -> dict[str, Any]:
        if not self._cache_path.exists():
            return {}
        try:
            return json.loads(self._cache_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}

    def _to_jsonable(self, value: Any) -> Any:
        if isinstance(value, AnalysisMode):
            return value.value
        if is_dataclass(value):
            return {k: self._to_jsonable(v) for k, v in asdict(value).items()}
        if isinstance(value, list):
            return [self._to_jsonable(item) for item in value]
        if isinstance(value, dict):
            return {str(k): self._to_jsonable(v) for k, v in value.items()}
        return value

    def _deserialize_result(self, payload: dict[str, Any]) -> PostAnalysisResult:
        return PostAnalysisResult(
            mode=AnalysisMode(payload["mode"]),
            image_name=payload["image_name"],
            input_text=payload["input_text"],
            brain=BrainAnalysisResult(**payload["brain"]),
            visual=VisualAnalysisResult(**payload["visual"]),
            scores=ScoreResult(**payload["scores"]),
            report=ReportResult(**payload["report"]),
            cache_hit=bool(payload.get("cache_hit", False)),
        )

