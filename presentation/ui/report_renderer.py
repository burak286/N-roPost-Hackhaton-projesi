from __future__ import annotations

import html
from datetime import datetime

import streamlit as st

from domain.models import AnalysisMode, PostAnalysisResult


def render_report(result: PostAnalysisResult) -> None:
    st.divider()
    st.subheader(result.report.title)
    if result.cache_hit:
        st.success("Bu sonuç cache'den getirildi.")

    col1, col2, col3 = st.columns(3)
    col1.metric("Dikkat skoru", result.scores.attention_score, result.scores.attention_level)
    col2.metric("Viral güç", result.scores.viral_score, result.scores.viral_level)
    col3.metric("Final karar", result.scores.final_decision)

    if result.mode is AnalysisMode.OWN_POST:
        _render_own_post(result)
    else:
        _render_competitor(result)

    st.markdown(result.report.markdown)
    if result.report.suggestions:
        st.markdown("#### Öneriler")
        for suggestion in result.report.suggestions:
            st.write(f"- {suggestion}")

    html_report = build_html_report(result)
    st.download_button(
        "Raporu HTML olarak indir",
        data=html_report,
        file_name="noropost_analiz_raporu.html",
        mime="text/html",
    )


def _render_own_post(result: PostAnalysisResult) -> None:
    st.markdown("#### İçerik Etkisi")
    st.write(f"**Beyin aktivasyonu:** {result.brain.activation_level}")
    st.write(f"**Tahmini etki alanları:** {', '.join(result.brain.active_regions)}")
    st.write(f"**Görsel hook:** {result.visual.visual_hook_summary}")
    st.write(f"**Metin etkisi:** {result.brain.text_effect_summary}")


def _render_competitor(result: PostAnalysisResult) -> None:
    st.markdown("#### Tersine Mühendislik")
    st.write(f"**Duygusal yoğunluk:** {result.visual.emotional_tone}")
    st.write(f"**Görsel hook:** {result.visual.visual_hook_summary}")
    st.write(f"**Metin tetikleyicisi:** {result.brain.text_effect_summary}")
    st.write(f"**Tahmini etki alanları:** {', '.join(result.brain.active_regions)}")


def build_html_report(result: PostAnalysisResult) -> str:
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
    suggestions = "".join(f"<li>{html.escape(item)}</li>" for item in result.report.suggestions)
    sections = "".join(
        f"<h3>{html.escape(key)}</h3><p>{html.escape(value)}</p>"
        for key, value in result.report.sections.items()
    )
    return f"""<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <title>{html.escape(result.report.title)}</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 40px; color: #17202a; line-height: 1.55; }}
    h1, h2, h3 {{ color: #101216; }}
    .metric {{ display: inline-block; min-width: 170px; padding: 12px; margin: 8px 8px 8px 0; border: 1px solid #d8dee9; border-radius: 8px; }}
    .label {{ color: #5b6472; font-size: 13px; }}
    .value {{ font-size: 22px; font-weight: 700; }}
    pre {{ white-space: pre-wrap; font-family: Arial, sans-serif; background: #f6f8fb; padding: 16px; border-radius: 8px; }}
  </style>
</head>
<body>
  <h1>NöroPost Analiz Raporu</h1>
  <p><strong>Mod:</strong> {html.escape(result.mode.label)}<br>
  <strong>Görsel:</strong> {html.escape(result.image_name)}<br>
  <strong>Oluşturma:</strong> {html.escape(generated_at)}</p>

  <div class="metric"><div class="label">Dikkat skoru</div><div class="value">{result.scores.attention_score}</div></div>
  <div class="metric"><div class="label">Viral güç</div><div class="value">{result.scores.viral_score}</div></div>
  <div class="metric"><div class="label">Final karar</div><div class="value">{html.escape(result.scores.final_decision)}</div></div>

  <h2>Analiz Özeti</h2>
  <p><strong>Beyin aktivasyonu:</strong> {html.escape(result.brain.activation_level)}</p>
  <p><strong>Tahmini etki alanları:</strong> {html.escape(", ".join(result.brain.active_regions))}</p>
  <p><strong>Görsel hook:</strong> {html.escape(result.visual.visual_hook_summary)}</p>
  <p><strong>Metin tetikleyicisi:</strong> {html.escape(result.brain.text_effect_summary)}</p>
  <p><strong>Duygusal yoğunluk:</strong> {html.escape(result.visual.emotional_tone)}</p>

  {sections}

  <h2>Öneriler</h2>
  <ul>{suggestions}</ul>

  <h2>Rapor Metni</h2>
  <pre>{html.escape(result.report.markdown)}</pre>
</body>
</html>"""

