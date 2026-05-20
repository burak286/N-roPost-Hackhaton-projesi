from __future__ import annotations

import html
import re
import textwrap
from datetime import datetime

import streamlit as st

from domain.models import AnalysisMode, PostAnalysisResult


def render_report(result: PostAnalysisResult) -> None:
    _inject_report_styles()

    st.markdown('<section class="np-report-shell">', unsafe_allow_html=True)
    _render_decision_hero(result)
    _render_score_grid(result)

    if result.mode is AnalysisMode.OWN_POST:
        _render_own_post(result)
    else:
        _render_competitor(result)

    _render_report_body(result)
    _render_suggestions(result)

    html_report = build_html_report(result)
    st.download_button(
        "Raporu HTML olarak indir",
        data=html_report,
        file_name="noropost_analiz_raporu.html",
        mime="text/html",
        use_container_width=False,
    )
    st.markdown("</section>", unsafe_allow_html=True)


def _inject_report_styles() -> None:
    _render_html(
        """
        <style>
        .np-report-shell {
            display: block;
            margin-top: 1.25rem;
        }
        .np-decision-hero {
            position: relative;
            overflow: hidden;
            border: 1px solid rgba(255,255,255,0.1);
            background: linear-gradient(135deg, #151a22 0%, #18221f 52%, #241b1d 100%);
            border-radius: 8px;
            padding: 1.1rem 1.2rem;
            margin: 1rem 0;
        }
        .np-kicker {
            color: #8fdcc5;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }
        .np-decision-title {
            font-size: clamp(1.55rem, 3vw, 2.35rem);
            font-weight: 850;
            line-height: 1.06;
            letter-spacing: 0;
            color: #f7fafc;
            margin: 0;
        }
        .np-decision-copy {
            color: #b7c1cf;
            margin: 0.7rem 0 0;
            max-width: 980px;
            font-size: 0.98rem;
        }
        .np-cache-note {
            display: inline-flex;
            align-items: center;
            margin-top: 0.85rem;
            padding: 0.35rem 0.6rem;
            border-radius: 999px;
            background: rgba(111, 211, 191, 0.11);
            color: #95ead2;
            border: 1px solid rgba(149,234,210,0.28);
            font-size: 0.82rem;
        }
        .np-score-grid {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.8rem;
            margin: 0.9rem 0 1rem;
        }
        .np-score-card,
        .np-insight-card,
        .np-report-card,
        .np-action-card {
            border: 1px solid rgba(255,255,255,0.1);
            background: #171b22;
            border-radius: 8px;
            box-shadow: 0 12px 28px rgba(0,0,0,0.18);
        }
        .np-score-card {
            padding: 0.9rem;
            min-height: 122px;
        }
        .np-score-label {
            color: #98a5b7;
            font-size: 0.82rem;
            margin-bottom: 0.3rem;
        }
        .np-score-value {
            display: flex;
            align-items: baseline;
            gap: 0.35rem;
            color: #f8fbff;
            font-size: 2rem;
            font-weight: 850;
            line-height: 1;
        }
        .np-score-level {
            color: #aeb9c8;
            font-size: 0.84rem;
            font-weight: 650;
        }
        .np-meter {
            height: 8px;
            border-radius: 999px;
            background: #252b34;
            overflow: hidden;
            margin-top: 0.9rem;
        }
        .np-meter-fill {
            height: 100%;
            border-radius: 999px;
        }
        .np-section-title {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 1.25rem 0 0.65rem;
        }
        .np-section-title h3 {
            margin: 0;
            font-size: 1.1rem;
            letter-spacing: 0;
            color: #f5f7fb;
        }
        .np-section-tag {
            color: #9fb0c3;
            font-size: 0.8rem;
        }
        .np-insight-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.8rem;
        }
        .np-insight-card {
            padding: 0.95rem;
            min-height: 136px;
        }
        .np-insight-card.wide {
            grid-column: 1 / -1;
        }
        .np-card-label {
            color: #8fdcc5;
            font-size: 0.78rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            margin-bottom: 0.45rem;
        }
        .np-card-text {
            color: #e8eef8;
            font-size: 0.96rem;
            line-height: 1.55;
            margin: 0;
        }
        .np-chip-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }
        .np-chip {
            display: inline-flex;
            align-items: center;
            min-height: 28px;
            padding: 0.25rem 0.55rem;
            border-radius: 999px;
            background: #222936;
            color: #dce7f7;
            border: 1px solid rgba(255,255,255,0.1);
            font-size: 0.84rem;
        }
        .np-report-card {
            padding: 1rem 1.05rem;
            margin-top: 0.85rem;
        }
        .np-prose {
            color: #dfe7f2;
            line-height: 1.62;
            font-size: 0.96rem;
        }
        .np-prose h2,
        .np-prose h3 {
            color: #f8fbff;
            letter-spacing: 0;
            margin: 1rem 0 0.45rem;
        }
        .np-prose h2 {
            font-size: 1.2rem;
        }
        .np-prose h3 {
            font-size: 1.02rem;
        }
        .np-prose p {
            margin: 0.48rem 0;
        }
        .np-prose ul,
        .np-prose ol {
            margin: 0.5rem 0 0.7rem 1.2rem;
            padding: 0;
        }
        .np-prose li {
            margin: 0.35rem 0;
        }
        .np-actions-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 0.75rem;
            margin: 0.75rem 0 1rem;
        }
        .np-action-card {
            padding: 0.85rem 0.9rem;
            display: grid;
            grid-template-columns: 34px 1fr;
            gap: 0.7rem;
            align-items: start;
        }
        .np-action-number {
            width: 34px;
            height: 34px;
            border-radius: 8px;
            display: grid;
            place-items: center;
            background: #283241;
            color: #98f0d7;
            font-weight: 850;
            border: 1px solid rgba(152,240,215,0.25);
        }
        .np-action-text {
            color: #e8eef8;
            line-height: 1.5;
            font-size: 0.94rem;
        }
        @media (max-width: 900px) {
            .np-score-grid,
            .np-insight-grid,
            .np-actions-grid {
                grid-template-columns: 1fr;
            }
            .np-insight-card.wide {
                grid-column: auto;
            }
        }
        </style>
        """,
    )


def _render_decision_hero(result: PostAnalysisResult) -> None:
    mode_copy = (
        "Paylaşım kararı, dikkat gücü ve iyileştirme fırsatları tek panelde toplandı."
        if result.mode is AnalysisMode.OWN_POST
        else "Rakip içeriğin dikkat mekanizması ve yeniden üretilebilir stratejisi çıkarıldı."
    )
    cache_note = (
        '<div class="np-cache-note">Bu sonuç cache üzerinden getirildi</div>'
        if result.cache_hit
        else ""
    )
    _render_html(
        f"""
        <div class="np-decision-hero">
            <div class="np-kicker">{html.escape(result.mode.label)}</div>
            <h2 class="np-decision-title">{html.escape(result.scores.final_decision)}</h2>
            <p class="np-decision-copy">{html.escape(mode_copy)}</p>
            {cache_note}
        </div>
        """,
    )


def _render_score_grid(result: PostAnalysisResult) -> None:
    cards = [
        _score_card(
            "Dikkat skoru",
            result.scores.attention_score,
            result.scores.attention_level,
            "İlk bakışta durdurma gücü",
        ),
        _score_card(
            "Viral güç",
            result.scores.viral_score,
            result.scores.viral_level,
            "Yayılma ve konuşulma potansiyeli",
        ),
        _score_card(
            "Beyin aktivasyonu",
            round(result.brain.brain_activation_score * 100),
            result.brain.activation_level,
            "Metinsel tetikleyici etkisi",
        ),
    ]
    _render_html(
        f'<div class="np-score-grid">{"".join(cards)}</div>',
    )


def _score_card(label: str, score: int, level: str, caption: str) -> str:
    bounded = max(0, min(100, int(score)))
    color = _score_color(bounded)
    return f"""
    <div class="np-score-card">
        <div class="np-score-label">{html.escape(label)}</div>
        <div class="np-score-value">{bounded}<span class="np-score-level">/100</span></div>
        <div class="np-meter"><div class="np-meter-fill" style="width:{bounded}%; background:{color};"></div></div>
        <div class="np-score-level" style="margin-top:0.55rem;">{html.escape(level)} - {html.escape(caption)}</div>
    </div>
    """


def _render_own_post(result: PostAnalysisResult) -> None:
    _render_html(
        """
        <div class="np-section-title">
            <h3>İçerik Etkisi</h3>
            <span class="np-section-tag">Karar odaklı analiz</span>
        </div>
        """,
    )
    _render_insight_grid(
        [
            ("Beyin aktivasyonu", result.brain.activation_level),
            ("Tahmini etki alanları", _chips(result.brain.active_regions), True),
            ("Görsel hook", result.visual.visual_hook_summary),
            ("Metin etkisi", result.brain.text_effect_summary),
        ]
    )


def _render_competitor(result: PostAnalysisResult) -> None:
    _render_html(
        """
        <div class="np-section-title">
            <h3>Tersine Mühendislik</h3>
            <span class="np-section-tag">Strateji odaklı analiz</span>
        </div>
        """,
    )
    _render_insight_grid(
        [
            ("Duygusal yoğunluk", result.visual.emotional_tone),
            ("Tahmini etki alanları", _chips(result.brain.active_regions), True),
            ("Görsel hook", result.visual.visual_hook_summary),
            ("Metin tetikleyicisi", result.brain.text_effect_summary),
        ]
    )


def _render_insight_grid(items: list[tuple]) -> None:
    cards = []
    for item in items:
        label = item[0]
        content = item[1]
        is_html = bool(item[2]) if len(item) > 2 else False
        text = content if is_html else html.escape(str(content))
        cards.append(
            f"""
            <div class="np-insight-card">
                <div class="np-card-label">{html.escape(label)}</div>
                <p class="np-card-text">{text}</p>
            </div>
            """
        )
    _render_html(
        f'<div class="np-insight-grid">{"".join(cards)}</div>',
    )


def _render_report_body(result: PostAnalysisResult) -> None:
    _render_html(
        """
        <div class="np-section-title">
            <h3>Stratejik Rapor</h3>
            <span class="np-section-tag">Gemini LLM sentezi</span>
        </div>
        """,
    )
    _render_html(
        f"""
        <div class="np-report-card">
            <div class="np-prose">{_markdown_to_html(result.report.markdown)}</div>
        </div>
        """,
    )


def _render_suggestions(result: PostAnalysisResult) -> None:
    if not result.report.suggestions:
        return
    cards = []
    for index, suggestion in enumerate(result.report.suggestions, start=1):
        clean_suggestion = _strip_html_tags(suggestion)
        cards.append(
            f"""
            <div class="np-action-card">
                <div class="np-action-number">{index}</div>
                <div class="np-action-text">{html.escape(clean_suggestion)}</div>
            </div>
            """
        )
    _render_html(
        """
        <div class="np-section-title">
            <h3>Aksiyon Planı</h3>
            <span class="np-section-tag">Uygulanabilir öneriler</span>
        </div>
        """,
    )
    _render_html(
        f'<div class="np-actions-grid">{"".join(cards)}</div>',
    )


def _render_html(markup: str) -> None:
    compact = "\n".join(
        line.strip() for line in textwrap.dedent(markup).strip().splitlines()
    )
    st.markdown(compact, unsafe_allow_html=True)


def _chips(values: list[str]) -> str:
    if not values:
        return '<span class="np-chip">Belirsiz</span>'
    return '<div class="np-chip-row">' + "".join(
        f'<span class="np-chip">{html.escape(value)}</span>' for value in values
    ) + "</div>"


def _score_color(score: int) -> str:
    if score >= 85:
        return "#6ee7c8"
    if score >= 70:
        return "#9dd66d"
    if score >= 50:
        return "#f0c15c"
    return "#f36f6f"


def _strip_html_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)


def _markdown_to_html(markdown: str) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    list_type: str | None = None

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    for raw_line in lines:
        line = raw_line.strip()
        if not line:
            close_list()
            continue

        if line.startswith("### "):
            close_list()
            output.append(f"<h3>{_inline_markdown(line[4:])}</h3>")
        elif line.startswith("## "):
            close_list()
            output.append(f"<h2>{_inline_markdown(line[3:])}</h2>")
        elif line.startswith("# "):
            close_list()
            output.append(f"<h2>{_inline_markdown(line[2:])}</h2>")
        elif re.match(r"^\d+\.\s+", line):
            if list_type != "ol":
                close_list()
                output.append("<ol>")
                list_type = "ol"
            output.append(f"<li>{_inline_markdown(re.sub(r'^\d+\.\s+', '', line))}</li>")
        elif line.startswith("- ") or line.startswith("* "):
            if list_type != "ul":
                close_list()
                output.append("<ul>")
                list_type = "ul"
            output.append(f"<li>{_inline_markdown(line[2:])}</li>")
        else:
            close_list()
            output.append(f"<p>{_inline_markdown(line)}</p>")

    close_list()
    return "\n".join(output)


def _inline_markdown(text: str) -> str:
    # Extract bold text and replace with proper HTML tags
    parts = []
    last_end = 0
    
    for match in re.finditer(r"\*\*(.+?)\*\*", text):
        # Add non-bold text before this match
        if match.start() > last_end:
            parts.append(('text', text[last_end:match.start()]))
        # Add bold text
        parts.append(('bold', match.group(1)))
        last_end = match.end()
    
    # Add remaining text
    if last_end < len(text):
        parts.append(('text', text[last_end:]))
    
    # Build result with proper escaping
    result = ""
    for part_type, content in parts:
        if part_type == 'text':
            result += html.escape(content)
        else:  # bold
            result += f"<strong>{html.escape(content)}</strong>"
    
    return result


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
