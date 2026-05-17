from __future__ import annotations

import streamlit as st

from application.dto import AnalysisServiceError, AnalyzePostRequest, ValidationError
from container import build_container
from domain.models import AnalysisMode
from presentation.ui.components import (
    apply_theme,
    mode_selector,
    render_header,
    render_progress_placeholder,
    update_progress,
)
from presentation.ui.report_renderer import render_report


def main() -> None:
    st.set_page_config(page_title="NöroPost", page_icon="NP", layout="wide")
    apply_theme()
    render_header()

    container = build_container()

    left, right = st.columns([0.45, 0.55], gap="large")
    with left:
        mode = mode_selector()
        uploaded_file = st.file_uploader(
            "Görsel yükle",
            type=["jpg", "jpeg", "png"],
            accept_multiple_files=False,
        )
        text = st.text_area(
            "Başlık / açıklama metni",
            height=180,
            max_chars=1000,
            placeholder="Gönderi açıklamanı buraya yaz...",
        )
        analyze = st.button("Analiz et", type="primary", use_container_width=True)

    with right:
        st.markdown("#### Analiz Akışı")
        st.write("Girdi doğrulama, Gemini Vision, TRIBE v2 ve Gemini raporlama adımları tek pipeline içinde çalışır.")
        status, progress = render_progress_placeholder()

    if analyze:
        if uploaded_file is None:
            st.error("Lütfen analiz için bir görsel yükleyin.")
            return

        image_bytes = uploaded_file.getvalue()
        request = AnalyzePostRequest(
            mode=mode,
            image_bytes=image_bytes,
            image_name=uploaded_file.name,
            mime_type=_mime_type(uploaded_file.type, uploaded_file.name),
            text=text,
        )

        try:
            update_progress(status, progress, "Girdi doğrulanıyor...", 15)
            update_progress(status, progress, "Görsel Gemini Vision'a ve metin TRIBE v2'ye gönderiliyor...", 35)
            use_case = (
                container.analyze_post_use_case
                if mode is AnalysisMode.OWN_POST
                else container.reverse_engineer_use_case
            )
            result = use_case.execute(request)
            update_progress(status, progress, "Skorlar birleştirildi ve rapor oluşturuldu.", 100)
            st.session_state["last_result"] = result
        except ValidationError as exc:
            update_progress(status, progress, "Girdi doğrulama hatası.", 0)
            st.error(str(exc))
        except AnalysisServiceError as exc:
            update_progress(status, progress, "Analiz tamamlanamadı.", 0)
            st.error(str(exc))

    result = st.session_state.get("last_result")
    if result is not None:
        render_report(result)


def _mime_type(uploaded_mime: str | None, filename: str) -> str:
    if uploaded_mime:
        return uploaded_mime
    lowered = filename.lower()
    if lowered.endswith(".png"):
        return "image/png"
    return "image/jpeg"


if __name__ == "__main__":
    main()

