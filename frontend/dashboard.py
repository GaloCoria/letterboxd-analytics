import hashlib
import html
import random
from urllib.parse import quote_plus
import numpy as np
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from api_client import upload_and_analyze_zip, get_oracle_recommendations

st.set_page_config(
    page_title="Letterboxd Analytics Pro",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ================= EDITORIAL CINE / LETTERBOXD PRO DESIGN SYSTEM =================
st.markdown("""
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,500&family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">

<style>
:root {
    --bg-canvas: #0f1318;
    --bg-surface: #161b22;
    --bg-surface-hover: #1b222c;
    --bg-elevated: #1d242e;
    --border-subtle: rgba(255, 255, 255, 0.075);
    --border-strong: rgba(255, 255, 255, 0.16);
    --text-primary: #f3f6f9;
    --text-secondary: #9aa7b8;
    --text-muted: #6b7788;
    --lb-orange: #ff8000;
    --lb-green: #00e054;
    --lb-blue: #40bcf4;
    --font-serif: 'Fraunces', Georgia, serif;
    --font-sans: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    --font-mono: 'JetBrains Mono', monospace;
}

/* --- Chrome & Canvas --- */
header[data-testid="stHeader"] { visibility: hidden; height: 0%; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

.stApp {
    background-color: var(--bg-canvas);
    background-image:
        radial-gradient(ellipse 80% 40% at 15% -10%, rgba(0, 224, 84, 0.05), transparent 60%),
        radial-gradient(ellipse 60% 35% at 85% -10%, rgba(64, 188, 244, 0.045), transparent 60%);
    color: var(--text-secondary);
    font-family: var(--font-sans);
}

.block-container {
    padding-top: 2rem !important;
    padding-bottom: 4rem !important;
    max-width: 1360px !important;
}

/* --- Typography --- */
h1, h2, h3, h4 {
    font-family: var(--font-serif) !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.02em;
}

/* --- Editorial Masthead --- */
.lb-masthead {
    display: flex;
    flex-direction: column;
    gap: 6px;
    padding-bottom: 6px;
}
.lb-brand-row {
    display: flex;
    align-items: center;
    gap: 10px;
}
.lb-dots {
    display: inline-flex;
    align-items: center;
    gap: 4px;
}
.lb-dot {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    display: inline-block;
}
.lb-dot.orange { background: var(--lb-orange); }
.lb-dot.green { background: var(--lb-green); }
.lb-dot.blue { background: var(--lb-blue); }

.lb-kicker {
    font-family: var(--font-mono);
    font-size: 0.7rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--text-muted);
    font-weight: 600;
}
.lb-title {
    font-family: var(--font-serif);
    font-size: 2.35rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.08;
    letter-spacing: -0.025em;
    margin: 2px 0 4px 0;
}
.lb-title em {
    font-style: italic;
    color: var(--lb-green);
    font-weight: 500;
}
.lb-subtitle {
    font-size: 0.92rem;
    color: var(--text-secondary);
    line-height: 1.5;
    max-width: 560px;
}

.lb-rule {
    height: 1px;
    background: linear-gradient(90deg, rgba(255,255,255,0.14) 0%, rgba(255,255,255,0.05) 70%, transparent 100%);
    margin: 14px 0 22px 0;
    border: none;
}

/* --- Section Headers --- */
.lb-section-header {
    margin: 6px 0 16px 0;
}
.lb-section-kicker {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--lb-green);
    margin-bottom: 4px;
    font-weight: 600;
}
.lb-section-title {
    font-family: var(--font-serif);
    font-size: 1.55rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.18;
    margin: 0;
}
.lb-section-sub {
    font-size: 0.86rem;
    color: var(--text-secondary);
    margin-top: 5px;
}

/* --- KPI Cards --- */
.lb-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-top: 2px solid var(--accent, var(--lb-green));
    border-radius: 10px;
    padding: 16px 18px 15px 18px;
    text-align: left;
    transition: border-color 0.2s ease, transform 0.2s ease, background-color 0.2s ease;
    margin-bottom: 12px;
    min-height: 112px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
}
.lb-card:hover {
    background: var(--bg-surface-hover);
    border-color: var(--border-strong);
    border-top-color: var(--accent, var(--lb-green));
    transform: translateY(-2px);
}
.lb-card-title {
    font-family: var(--font-mono);
    color: var(--text-muted);
    font-size: 0.68rem;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-weight: 600;
    margin-bottom: 8px;
}
.lb-card-value {
    font-family: var(--font-mono);
    color: var(--text-primary);
    font-size: 1.65rem;
    font-weight: 700;
    line-height: 1.15;
    letter-spacing: -0.02em;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.lb-card-sub {
    font-size: 0.76rem;
    margin-top: 8px;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* --- Tabs Styling --- */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px;
    background: transparent;
    border-bottom: 1px solid var(--border-subtle);
    padding-bottom: 0;
    margin-top: 8px;
    margin-bottom: 22px;
    overflow-x: auto;
}
.stTabs [data-baseweb="tab"] {
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    color: var(--text-muted) !important;
    font-family: var(--font-sans) !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
    padding: 10px 14px !important;
    transition: color 0.18s ease, border-color 0.18s ease;
    white-space: nowrap;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--text-primary) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--text-primary) !important;
    border-bottom: 2px solid var(--lb-green) !important;
}
.stTabs [data-baseweb="tab-highlight"] {
    background-color: var(--lb-green) !important;
}

/* --- Mesa Chica Portrait Cards --- */
.mesa-seat {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 20px 14px 16px 14px;
    text-align: center;
    position: relative;
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
    margin-bottom: 8px;
}
.mesa-seat:hover {
    border-color: var(--border-strong);
    transform: translateY(-3px);
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.35);
}
.mesa-rank {
    position: absolute;
    top: 10px;
    left: 10px;
    font-family: var(--font-mono);
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid var(--border-subtle);
    color: var(--text-primary);
    font-weight: 700;
    font-size: 0.72rem;
    padding: 2px 8px;
    border-radius: 6px;
}
.mesa-avatar {
    width: 104px;
    height: 104px;
    border-radius: 50%;
    object-fit: cover;
    border: 2px solid var(--lb-green);
    padding: 3px;
    background: var(--bg-canvas);
    margin: 8px auto 12px auto;
    display: block;
}
.mesa-name {
    font-family: var(--font-serif);
    color: var(--text-primary);
    font-size: 1.08rem;
    font-weight: 600;
    margin-bottom: 8px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.mesa-score {
    display: inline-block;
    font-family: var(--font-mono);
    background: rgba(64, 188, 244, 0.08);
    border: 1px solid rgba(64, 188, 244, 0.25);
    color: var(--lb-blue);
    font-weight: 600;
    font-size: 0.78rem;
    padding: 3px 10px;
    border-radius: 999px;
    margin-bottom: 8px;
}
.mesa-meta {
    color: var(--text-secondary);
    font-size: 0.78rem;
    margin-bottom: 8px;
}
.mesa-fav {
    color: var(--lb-green);
    font-size: 0.75rem;
    font-style: italic;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    border-top: 1px solid var(--border-subtle);
    padding-top: 8px;
    margin-top: 6px;
}

/* --- Editorial Poster Cards (Hitos & Oráculo) --- */
.hito-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 12px;
    text-align: left;
    height: 100%;
    transition: border-color 0.2s ease, transform 0.2s ease, box-shadow 0.2s ease;
}
.hito-card:hover {
    border-color: var(--border-strong);
    transform: translateY(-3px);
    box-shadow: 0 12px 26px rgba(0, 0, 0, 0.38);
}
.hito-poster {
    width: 100%;
    aspect-ratio: 2 / 3;
    object-fit: cover;
    border-radius: 7px;
    border: 1px solid rgba(255, 255, 255, 0.08);
    margin-bottom: 10px;
    display: block;
    background: var(--bg-elevated);
}
.hito-kicker {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 8px;
}
.hito-title {
    font-family: var(--font-serif);
    color: var(--text-primary);
    font-weight: 600;
    font-size: 1rem;
    line-height: 1.22;
}
.hito-meta {
    font-family: var(--font-mono);
    font-size: 0.75rem;
    margin-top: 6px;
}
.hito-note {
    color: var(--text-muted);
    font-size: 0.74rem;
    margin-top: 6px;
}

/* --- Badges / Trophies --- */
.badge-unlocked, .badge-locked {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 16px 18px;
    margin-bottom: 12px;
    transition: border-color 0.2s ease;
}
.badge-unlocked {
    border-left: 3px solid var(--lb-green);
    background: linear-gradient(90deg, rgba(0, 224, 84, 0.05) 0%, var(--bg-surface) 38%);
}
.badge-locked {
    border-left: 3px solid rgba(255, 255, 255, 0.12);
    opacity: 0.72;
}
.badge-pill {
    font-family: var(--font-mono);
    font-size: 0.68rem;
    font-weight: 700;
    padding: 3px 9px;
    border-radius: 999px;
    letter-spacing: 0.06em;
}
.badge-pill.on {
    color: var(--lb-green);
    background: rgba(0, 224, 84, 0.1);
    border: 1px solid rgba(0, 224, 84, 0.28);
}
.badge-pill.off {
    color: var(--text-muted);
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-subtle);
}

/* --- Editorial Tables --- */
.lb-table-wrap {
    border: 1px solid var(--border-subtle);
    border-radius: 10px;
    overflow-y: auto;
    background: var(--bg-surface);
}
.lb-table-wrap::-webkit-scrollbar { width: 6px; height: 6px; }
.lb-table-wrap::-webkit-scrollbar-track { background: transparent; }
.lb-table-wrap::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.14); border-radius: 999px; }

.lb-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.86rem;
}
.lb-table thead th {
    position: sticky;
    top: 0;
    z-index: 2;
    background: #1a212b;
    color: var(--text-muted);
    font-family: var(--font-mono);
    text-transform: uppercase;
    font-size: 0.68rem;
    letter-spacing: 0.1em;
    padding: 11px 14px;
    text-align: left;
    border-bottom: 1px solid var(--border-subtle);
}
.lb-table tbody td {
    padding: 10px 14px;
    color: #d6dee7;
    border-bottom: 1px solid rgba(255, 255, 255, 0.04);
}
.lb-table tbody tr:hover td {
    background: rgba(255, 255, 255, 0.025);
    color: var(--text-primary);
}
.lb-table tbody tr:last-child td {
    border-bottom: none;
}

/* --- Empty State Hero --- */
.lb-empty-hero {
    background: linear-gradient(160deg, #161c24 0%, #11161d 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 16px;
    padding: 44px 40px 38px 40px;
    margin-top: 12px;
    position: relative;
    overflow: hidden;
}
.lb-empty-hero::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--lb-orange) 0%, var(--lb-green) 50%, var(--lb-blue) 100%);
}
.lb-empty-headline {
    font-family: var(--font-serif);
    font-size: 2.1rem;
    font-weight: 600;
    color: var(--text-primary);
    line-height: 1.15;
    margin: 10px 0 12px 0;
    max-width: 680px;
}
.lb-empty-headline em {
    font-style: italic;
    color: var(--lb-green);
}
.lb-empty-copy {
    color: var(--text-secondary);
    font-size: 0.96rem;
    line-height: 1.6;
    max-width: 640px;
    margin-bottom: 28px;
}
.lb-pillar {
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 18px 20px;
    height: 100%;
}
.lb-pillar-num {
    font-family: var(--font-mono);
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.14em;
    margin-bottom: 8px;
}
.lb-pillar-title {
    font-family: var(--font-serif);
    font-size: 1.15rem;
    color: var(--text-primary);
    margin-bottom: 6px;
    font-weight: 600;
}
.lb-pillar-desc {
    font-size: 0.84rem;
    color: var(--text-secondary);
    line-height: 1.5;
}

/* --- Streamlit Native Widget Polish --- */
div[data-testid="stFileUploader"] section {
    background-color: var(--bg-surface) !important;
    border: 1px dashed rgba(255, 255, 255, 0.18) !important;
    border-radius: 10px !important;
    padding: 10px 14px !important;
}
div[data-testid="stFileUploader"] section:hover {
    border-color: var(--lb-green) !important;
}
div[data-testid="stExpander"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
}
.stButton > button[kind="primary"] {
    background: var(--lb-green) !important;
    color: #0b120e !important;
    font-weight: 700 !important;
    border: none !important;
    border-radius: 8px !important;
}
.stButton > button[kind="primary"]:hover {
    background: #18f068 !important;
}
.stLinkButton > a {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-strong) !important;
    color: var(--text-primary) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
}
.stLinkButton > a:hover {
    border-color: var(--lb-green) !important;
    color: var(--lb-green) !important;
}
hr {
    border-color: var(--border-subtle) !important;
}
</style>
""", unsafe_allow_html=True)


def _esc(val) -> str:
    return html.escape("" if val is None else str(val), quote=True)


def section_header(kicker: str, title: str, subtitle: str = ""):
    sub_html = f'<div class="lb-section-sub">{_esc(subtitle)}</div>' if subtitle else ""
    st.markdown(f"""
    <div class="lb-section-header">
        <div class="lb-section-kicker">{_esc(kicker)}</div>
        <div class="lb-section-title">{_esc(title)}</div>
        {sub_html}
    </div>
    """, unsafe_allow_html=True)


def metric_card(title: str, value: str, subtitle: str = "", accent_color: str = "#00e054"):
    st.markdown(f"""
    <div class="lb-card" style="--accent: {_esc(accent_color)};">
        <div class="lb-card-title">{_esc(title)}</div>
        <div class="lb-card-value" title="{_esc(value)}">{_esc(value)}</div>
        <div class="lb-card-sub" style="color: {_esc(accent_color)};" title="{_esc(subtitle)}">{_esc(subtitle)}</div>
    </div>
    """, unsafe_allow_html=True)


def render_mesa_row(personas: list, border_color: str = "#00e054"):
    if not personas:
        st.info("No hay suficientes datos procesados todavía.")
        return
    cols = st.columns(5)
    for idx, p in enumerate(personas[:5]):
        avatar_url = p.get("foto_url") or f"https://ui-avatars.com/api/?name={quote_plus(str(p['nombre']))}&background=161b22&color=f3f6f9&size=185"
        nombre_esc = _esc(p["nombre"])
        mejor_esc = _esc(p["mejor_pelicula"])
        with cols[idx]:
            st.markdown(f"""
            <div class="mesa-seat">
                <span class="mesa-rank">#{idx + 1}</span>
                <img src="{_esc(avatar_url)}" class="mesa-avatar" style="border-color: {_esc(border_color)};" />
                <div class="mesa-name" title="{nombre_esc}">{nombre_esc}</div>
                <div class="mesa-score">★ {_esc(p['promedio_simple'])} <span style="font-size:0.7rem; color:#8b99ab;">· WR {_esc(p['score_ponderado'])}</span></div>
                <div class="mesa-meta"><b>{_esc(p['vistas'])}</b> vistas · {_esc(p['calificadas'])} calif.</div>
                <div class="mesa-fav" title="{mejor_esc}">★ {mejor_esc}</div>
            </div>
            """, unsafe_allow_html=True)
            with st.expander("Ver películas vistas"):
                for peli in p.get("lista_peliculas", []):
                    st.caption(f"• {peli}")


def render_html_table(df: pd.DataFrame, height_px: int = 310):
    html_code = df.to_html(index=False, classes="lb-table", escape=True)
    st.markdown(f'<div class="lb-table-wrap" style="max-height: {height_px}px;">{html_code}</div>', unsafe_allow_html=True)


def apply_lb_layout(fig, height=340):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(22,27,34,0.45)",
        font=dict(color="#9aa7b8", family="Plus Jakarta Sans, sans-serif", size=12),
        title_font=dict(color="#f3f6f9", family="Fraunces, Georgia, serif", size=16),
        height=height,
        margin=dict(l=16, r=16, t=34, b=20),
        xaxis=dict(showgrid=False, type="category", linecolor="rgba(255,255,255,0.08)", tickfont=dict(color="#9aa7b8")),
        yaxis=dict(gridcolor="rgba(255,255,255,0.06)", zerolinecolor="rgba(255,255,255,0.08)", tickfont=dict(color="#9aa7b8")),
        hoverlabel=dict(bgcolor="#161b22", bordercolor="rgba(255,255,255,0.16)", font=dict(color="#f3f6f9", family="Plus Jakarta Sans, sans-serif")),
        bargap=0.26,
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#9aa7b8")),
    )
    return fig


# ================= MASTHEAD / HEADER =================
col_h1, col_h2 = st.columns([3.2, 2.2], vertical_alignment="center")

with col_h1:
    st.markdown("""
    <div class="lb-masthead">
        <div class="lb-brand-row">
            <span class="lb-dots">
                <span class="lb-dot orange"></span>
                <span class="lb-dot green"></span>
                <span class="lb-dot blue"></span>
            </span>
            <span class="lb-kicker">Edición Analítica · TMDB + SQL Cache</span>
        </div>
        <div class="lb-title">Letterboxd <em>Analytics Pro</em></div>
        <div class="lb-subtitle">Radiografía editorial de tu historial cinematográfico: directores fetiche, mapa mundial, sesgos de crítica y recomendaciones inéditas.</div>
    </div>
    """, unsafe_allow_html=True)

with col_h2:
    btn_col, up_col = st.columns([1.05, 1.95], vertical_alignment="center")
    with btn_col:
        st.link_button(
            "📥 Exportar .ZIP",
            "https://letterboxd.com/data/export/",
            help="Te lleva directo a la descarga oficial de tus datos en Letterboxd",
            use_container_width=True,
        )
    with up_col:
        uploaded_file = st.file_uploader(
            "Subí tu export .zip",
            type=["zip"],
            label_visibility="collapsed",
        )

st.markdown('<hr class="lb-rule">', unsafe_allow_html=True)

# ================= EMPTY STATE (ANTES DE SUBIR ZIP) =================
if uploaded_file is None:
    st.markdown("""
    <div class="lb-empty-hero">
        <div class="lb-kicker" style="color: #00e054;">Tu archivo personal de cine</div>
        <div class="lb-empty-headline">Convertí tu export de Letterboxd en una <em>edición especial</em> de tus estadísticas.</div>
        <div class="lb-empty-copy">
            Subí el archivo <code>.zip</code> oficial de tu cuenta arriba a la derecha. Cruzamos tu catálogo con TMDB,
            cacheamos metadatos en base de datos y generamos 10 secciones interactivas sobre tu forma de ver cine.
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("""
        <div class="lb-pillar">
            <div class="lb-pillar-num" style="color:#ff8000;">01 · EXPORTAR</div>
            <div class="lb-pillar-title">Descargá tu .ZIP oficial</div>
            <div class="lb-pillar-desc">Tocá <b>Exportar .ZIP</b> arriba. Si ya iniciaste sesión en Letterboxd, el archivo se descarga en un clic.</div>
        </div>
        """, unsafe_allow_html=True)
    with p2:
        st.markdown("""
        <div class="lb-pillar">
            <div class="lb-pillar-num" style="color:#00e054;">02 · ENRIQUECER</div>
            <div class="lb-pillar-title">Cruce automático con TMDB</div>
            <div class="lb-pillar-desc">Obtenemos directores, elenco, países, duraciones, pósters y ratings globales con caché persistente.</div>
        </div>
        """, unsafe_allow_html=True)
    with p3:
        st.markdown("""
        <div class="lb-pillar">
            <div class="lb-pillar-num" style="color:#40bcf4;">03 · EXPLORAR</div>
            <div class="lb-pillar-title">10 secciones editoriales</div>
            <div class="lb-pillar-desc">Mesa Chica, Hitos, Duelos Head-to-Head, Mapa Mundial, ADN de Géneros, Gabinete de Sesgos y Oráculo.</div>
        </div>
        """, unsafe_allow_html=True)

# ================= DASHBOARD PRINCIPAL =================
else:
    zip_bytes = uploaded_file.getvalue()
    zip_hash = hashlib.sha256(zip_bytes).hexdigest()
    if "analysis_data" not in st.session_state or st.session_state.get("last_uploaded_hash") != zip_hash:
        with st.spinner("Sincronizando tu catálogo completo con TMDB (vía Letterboxd URI)..."):
            try:
                st.session_state["analysis_data"] = upload_and_analyze_zip(zip_bytes, uploaded_file.name)
                st.session_state["last_uploaded_hash"] = zip_hash
                st.session_state.pop("oracle_results", None)
            except Exception as e:
                st.error(str(e))
                st.stop()

    data = st.session_state["analysis_data"]
    res = data["resumen"]
    st_time = data["screen_time"]

    # --- FILA DE TARJETAS KPI ---
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    with k1:
        metric_card("Películas Vistas", f"{res['peliculas_vistas']}", f"Rango {res['anio_mas_antiguo']}–{res['anio_mas_reciente']}", "#40bcf4")
    with k2:
        metric_card("Horas de Cine", f"{st_time['horas_totales']} h", f"{st_time['dias_equivalentes']} días completos", "#00e054")
    with k3:
        metric_card("Promedio / Mediana", f"★ {res['promedio_general']}", f"Med {res['mediana_rating']}★ · Moda {res['moda_rating']}★", "#ff8000")
    with k4:
        metric_card("Tasa de Aprobación", f"{res['pct_aprobadas']}%", f"≥ 3.0★ · Desv ±{res['desviacion_rating']}", "#00e054")
    with k5:
        metric_card("Países Explorados", f"{data['pasaporte']['total_paises']}", f"Fetiche: {data['pasaporte']['pais_fetiche_no_anglo']}", "#40bcf4")
    with k6:
        metric_card("Índice Rareza", f"{data['obscurity_stats']['snob_index']}/100", data["obscurity_stats"]["nivel_rareza_titulo"][:26], "#ff8000")

    # --- PESTAÑAS PRINCIPALES ---
    tabs = st.tabs([
        "La Mesa Chica",
        "Hitos & Trofeos",
        "Head-to-Head & Rareza",
        "Pasaporte Mundial",
        "ADN de Géneros",
        "Tiempo & Maratones",
        "Placeres Culpables",
        "Watchlist & Ruleta",
        "Décadas & Sesgos",
        "Oráculo TMDB",
    ])

    # ================= 0. MESA CHICA + DUPLAS + BUSCADOR =================
    with tabs[0]:
        mesa = data["mesa_chica"]
        c_title, c_mode = st.columns([3, 2], vertical_alignment="bottom")
        with c_title:
            section_header(
                "SELECCIÓN PRINCIPAL",
                "La Mesa Chica de tu Cine",
                f"Películas enriquecidas en base de datos: {mesa['peliculas_analizadas']}. Desplegá 'Ver películas vistas' debajo de cada retrato para auditar el listado.",
            )
        with c_mode:
            criterio = st.radio(
                "Criterio de ranking:",
                ["🏆 Los Consagrados (Mejor Puntuados con Mínimo)", "🎞️ Los Habituales (Más Películas Vistas)"],
            )

        es_calidad = "Consagrados" in criterio
        st.markdown("#### Directores · Top 5")
        render_mesa_row(mesa["directores_calidad"] if es_calidad else mesa["directores_volumen"], "#00e054")
        st.divider()
        st.markdown("#### Actores · Top 5")
        render_mesa_row(mesa["actores_calidad"] if es_calidad else mesa["actores_volumen"], "#ff8000")

        duplas = mesa.get("duplas_fetiche", [])
        if duplas:
            st.divider()
            section_header(
                "COLABORACIONES RECURRENTES",
                "Duplas Fetiche (Director + Actor)",
                "Los dúos que más veces viste colaborar juntos en tu historial y tu nota promedio cuando trabajan en equipo.",
            )
            top_duplas = duplas[:4]
            d_cols = st.columns(len(top_duplas))
            for idx, duo in enumerate(top_duplas):
                dir_av = duo.get("director_foto") or f"https://ui-avatars.com/api/?name={quote_plus(str(duo['director']))}&background=161b22&color=f3f6f9&size=128"
                act_av = duo.get("actor_foto") or f"https://ui-avatars.com/api/?name={quote_plus(str(duo['actor']))}&background=161b22&color=f3f6f9&size=128"
                prom_txt = f"★ {duo['promedio_rating']}" if duo["calificadas"] > 0 else "Sin calificar"
                with d_cols[idx]:
                    st.markdown(f"""
                    <div class="mesa-seat" style="border-top: 2px solid #40bcf4;">
                        <span class="mesa-rank">#{idx + 1}</span>
                        <div style="display:flex; justify-content:center; gap:10px; margin: 10px 0 12px 0;">
                            <img src="{_esc(dir_av)}" style="width:66px; height:66px; border-radius:50%; object-fit:cover; border:2px solid #00e054; padding:2px; background:#0f1318;" />
                            <img src="{_esc(act_av)}" style="width:66px; height:66px; border-radius:50%; object-fit:cover; border:2px solid #ff8000; padding:2px; background:#0f1318;" />
                        </div>
                        <div class="mesa-name" title="{_esc(duo['director'])} + {_esc(duo['actor'])}">{_esc(duo['director'])}</div>
                        <div style="color:#ff8000; font-size:0.84rem; font-weight:600; margin-bottom:8px;">+ {_esc(duo['actor'])}</div>
                        <div class="mesa-score">{_esc(prom_txt)}</div>
                        <div class="mesa-meta"><b>{_esc(duo['peliculas_juntos'])}</b> colaboraciones · {_esc(duo['calificadas'])} calif.</div>
                    </div>
                    """, unsafe_allow_html=True)
                    with st.expander("Ver colaboraciones"):
                        for peli in duo.get("peliculas", []):
                            st.caption(f"• {peli}")
            if len(duplas) > 4:
                df_duos = pd.DataFrame([
                    {
                        "Director": d["director"],
                        "Actor": d["actor"],
                        "Juntos": d["peliculas_juntos"],
                        "Promedio ★": d["promedio_rating"] if d["calificadas"] > 0 else "-",
                        "Películas": ", ".join(d["peliculas"][:3]) + ("..." if len(d["peliculas"]) > 3 else ""),
                    }
                    for d in duplas
                ])
                render_html_table(df_duos, 240)

        st.divider()
        section_header("EXPLORADOR DE CATÁLOGO", "Buscador Libre de Directores y Actores")
        b_col1, b_col2 = st.columns([1, 2])
        with b_col1:
            tipo_busq = st.radio("Buscar en:", ["Directores", "Actores"], horizontal=True)
        catalogo_busq = mesa.get("todos_directores", []) if tipo_busq == "Directores" else mesa.get("todos_actores", [])
        if catalogo_busq:
            with b_col2:
                nombres_disp = [f"{p['nombre']} ({p['vistas']} vistas · ★ {p['promedio_simple']})" for p in catalogo_busq]
                seleccion_idx = st.selectbox("Seleccioná o escribí un nombre:", range(len(nombres_disp)), format_func=lambda i: nombres_disp[i])
            elegido = catalogo_busq[seleccion_idx]
            st.markdown(f"**{elegido['nombre']}** — **{elegido['vistas']}** películas vistas ({elegido['calificadas']} calificadas) · Promedio **{elegido['promedio_simple']}★** (WR {elegido['score_ponderado']}★) · Cumbre: *{elegido['mejor_pelicula']}*")
            st.caption(" • ".join(elegido.get("lista_peliculas", [])))

    # ================= 1. HITOS, TROFEOS Y RITMO =================
    with tabs[1]:
        section_header("ARCHIVO CRONOLÓGICO", "Línea de Tiempo: Películas Bisagra", "Los hitos clave que marcaron tu recorrido en Letterboxd.")
        hitos = data.get("hitos_historial", [])
        if hitos:
            h_cols = st.columns(min(len(hitos), 5))
            for idx, h in enumerate(hitos[:5]):
                poster = h.get("poster_url") or "https://placehold.co/300x450/161b22/6b7788?text=Sin+Poster"
                rat_txt = f"★ {h['rating']}" if h.get("rating") else "Sin calificar"
                dias_txt = f"+{h['dias_desde_anterior']} días desde el hito anterior" if h.get("dias_desde_anterior") is not None else "Punto de partida"
                with h_cols[idx % 5]:
                    st.markdown(f"""
                    <div class="hito-card">
                        <div class="hito-kicker" style="color:#ff8000;">{_esc(h['hito'])}</div>
                        <img src="{_esc(poster)}" class="hito-poster" />
                        <div class="hito-title">{_esc(h['nombre'])} <span style="color:#6b7788; font-weight:400;">({_esc(h['anio'])})</span></div>
                        <div class="hito-meta" style="color:#00e054;">{_esc(rat_txt)} <span style="color:#6b7788;">· {_esc(h['fecha_registro'])}</span></div>
                        <div class="hito-note">{_esc(dias_txt)}</div>
                    </div>
                    """, unsafe_allow_html=True)

            if len(hitos) > 5:
                st.write("")
                h_cols2 = st.columns(min(len(hitos) - 5, 5))
                for idx, h in enumerate(hitos[5:10]):
                    poster = h.get("poster_url") or "https://placehold.co/300x450/161b22/6b7788?text=Sin+Poster"
                    rat_txt = f"★ {h['rating']}" if h.get("rating") else "Sin calificar"
                    dias_txt = f"+{h['dias_desde_anterior']} días" if h.get("dias_desde_anterior") is not None else "Hito especial"
                    with h_cols2[idx]:
                        st.markdown(f"""
                        <div class="hito-card">
                            <div class="hito-kicker" style="color:#40bcf4;">{_esc(h['hito'])}</div>
                            <img src="{_esc(poster)}" class="hito-poster" />
                            <div class="hito-title">{_esc(h['nombre'])} <span style="color:#6b7788; font-weight:400;">({_esc(h['anio'])})</span></div>
                            <div class="hito-meta" style="color:#00e054;">{_esc(rat_txt)} <span style="color:#6b7788;">· {_esc(h['fecha_registro'])}</span></div>
                            <div class="hito-note">{_esc(dias_txt)}</div>
                        </div>
                        """, unsafe_allow_html=True)

        st.divider()
        badges = data.get("trofeos_badges", [])
        desbloqueados_count = sum(1 for b in badges if b["desbloqueado"])
        section_header(
            "VITRINA CINÉFILA",
            "Sala de Trofeos y Medallas",
            f"Desbloqueaste {desbloqueados_count} de {len(badges)} medallas disponibles.",
        )

        b_cols = st.columns(2)
        for idx, b in enumerate(badges):
            css_class = "badge-unlocked" if b["desbloqueado"] else "badge-locked"
            pill_cls = "on" if b["desbloqueado"] else "off"
            status_txt = "DESBLOQUEADO" if b["desbloqueado"] else "PENDIENTE"
            bar_color = "#00e054" if b["desbloqueado"] else "#40bcf4"
            with b_cols[idx % 2]:
                st.markdown(f"""
                <div class="{css_class}">
                    <div style="display:flex; justify-content:space-between; align-items:center; gap:8px;">
                        <span style="font-family:var(--font-serif); font-size:1.15rem; font-weight:600; color:#f3f6f9;">
                            {_esc(b['icono'])} {_esc(b['titulo'])}
                            <span style="font-family:var(--font-mono); font-size:0.68rem; color:#6b7788; text-transform:uppercase; margin-left:6px;">{_esc(b['categoria'])}</span>
                        </span>
                        <span class="badge-pill {pill_cls}">{status_txt}</span>
                    </div>
                    <div style="color:#9aa7b8; font-size:0.85rem; margin: 8px 0 10px 0;">{_esc(b['descripcion'])}</div>
                    <div style="background:rgba(255,255,255,0.06); border-radius:999px; height:6px; width:100%; overflow:hidden;">
                        <div style="background:{bar_color}; width:{_esc(b['porcentaje'])}%; height:100%; border-radius:999px;"></div>
                    </div>
                    <div style="font-family:var(--font-mono); color:#6b7788; font-size:0.72rem; margin-top:7px;">
                        {_esc(b['detalle_logro'])} · <b style="color:#d6dee7;">{_esc(b['porcentaje'])}%</b>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        st.divider()
        section_header("CADENCIA & REWATCHES", "Pace & Velocity + Rewatch Tracker")
        pv = data.get("pace_velocity", {})
        rw = data.get("rewatch_stats", {})
        p_c1, p_c2, p_c3, p_c4 = st.columns(4)
        with p_c1:
            metric_card("Ritmo Reciente (90d)", f"{pv.get('ritmo_ultimos_90_dias_semanal', 0)} / sem", "Películas por semana", "#00e054")
        with p_c2:
            metric_card("Rumbo a la #1.000", f"{pv.get('fecha_estimada_1000', '-')}", f"Faltan {pv.get('peliculas_restantes_1000', 0)} (~{pv.get('dias_estimados_1000', 0)} días)", "#ff8000")
        with p_c3:
            metric_card("Película de Confort", rw.get("pelicula_confort", "-"), f"Vista {rw.get('veces_vista_confort', 0)} veces en Diary", "#40bcf4")
        with p_c4:
            metric_card("Director de Confort", rw.get("director_confort", "-"), f"{rw.get('total_rewatches', 0)} rewatches totales", "#00e054")

        if pv.get("historico_anual"):
            df_pv = pd.DataFrame(pv["historico_anual"])
            fig_pv = go.Figure()
            fig_pv.add_trace(go.Bar(x=df_pv["anio"], y=df_pv["total_peliculas"], name="Total Anual", text=df_pv["total_peliculas"], textposition="auto", marker_color="#40bcf4"))
            fig_pv.add_trace(go.Scatter(x=df_pv["anio"], y=df_pv["promedio_semanal"], name="Pelis / Semana", yaxis="y2", mode="lines+markers", line=dict(color="#00e054", width=2.5), marker=dict(color="#00e054", size=8)))
            fig_pv = apply_lb_layout(fig_pv, 310)
            fig_pv.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, title="Por Semana", tickfont=dict(color="#9aa7b8")))
            st.plotly_chart(fig_pv, use_container_width=True)

    # ================= 2. HEAD-TO-HEAD & RAREZA =================
    with tabs[2]:
        section_header("COMPARATIVA DIRECTA", "Modo Head-to-Head", "Enfrentá a dos directores o actores de tu historial para comparar distribución de notas.")
        mesa = data["mesa_chica"]
        h2h_tipo = st.radio("Categoría de duelo:", ["🎬 Duelo de Directores", "🎭 Duelo de Actores"], horizontal=True)
        pool = mesa.get("todos_directores", []) if "Directores" in h2h_tipo else mesa.get("todos_actores", [])

        if len(pool) >= 2:
            col_sel1, col_sel2 = st.columns(2)
            nombres_pool = [p["nombre"] for p in pool]
            with col_sel1:
                idx_a = st.selectbox("Esquina Izquierda:", range(len(nombres_pool)), index=0, format_func=lambda i: f"{nombres_pool[i]} ({pool[i]['vistas']} vistas)")
            with col_sel2:
                idx_b = st.selectbox("Esquina Derecha:", range(len(nombres_pool)), index=min(1, len(nombres_pool) - 1), format_func=lambda i: f"{nombres_pool[i]} ({pool[i]['vistas']} vistas)")

            pa, pb = pool[idx_a], pool[idx_b]
            duel_c1, duel_c2 = st.columns(2)
            for col_duel, p, color_b in [(duel_c1, pa, "#00e054"), (duel_c2, pb, "#ff8000")]:
                av = p.get("foto_url") or f"https://ui-avatars.com/api/?name={quote_plus(str(p['nombre']))}&background=161b22&color=f3f6f9&size=185"
                with col_duel:
                    st.markdown(f"""
                    <div class="mesa-seat" style="border-top: 2px solid {color_b};">
                        <img src="{_esc(av)}" class="mesa-avatar" style="border-color:{color_b};" />
                        <div class="mesa-name">{_esc(p['nombre'])}</div>
                        <div class="mesa-score">★ {_esc(p['promedio_simple'])} · WR {_esc(p['score_ponderado'])}</div>
                        <div class="mesa-meta"><b>{_esc(p['vistas'])}</b> películas vistas · {_esc(p['calificadas'])} calificadas</div>
                        <div class="mesa-fav">Cumbre: {_esc(p['mejor_pelicula'])}</div>
                    </div>
                    """, unsafe_allow_html=True)

            escalas = [f"{x/2:.1f}" for x in range(1, 11)]
            fig_h2h = go.Figure()
            fig_h2h.add_trace(go.Bar(x=escalas, y=[pa["distribucion_ratings"].get(k, 0) for k in escalas], name=pa["nombre"], marker_color="#00e054"))
            fig_h2h.add_trace(go.Bar(x=escalas, y=[pb["distribucion_ratings"].get(k, 0) for k in escalas], name=pb["nombre"], marker_color="#ff8000"))
            fig_h2h.update_layout(barmode="group", title="Distribución de Calificaciones (0.5★ a 5.0★)")
            st.plotly_chart(apply_lb_layout(fig_h2h, 315), use_container_width=True)

        st.divider()
        obs = data.get("obscurity_stats", {})
        section_header(
            "THE OBSCURITY INDEX",
            f"Índice de Rareza: {obs.get('snob_index', 50)}/100 — {obs.get('nivel_rareza_titulo', '')}",
            f"Promedio de votos en TMDB de las películas que mirás: {obs.get('votos_promedio_catalogo', 0):,} votos.",
        )
        o_c1, o_c2 = st.columns(2)
        with o_c1:
            st.markdown("#### Joyas Ocultas / Underground")
            if obs.get("mas_underground"):
                df_u = pd.DataFrame(obs["mas_underground"])
                render_html_table(pd.DataFrame({"Película": df_u["nombre"], "Año": df_u["anio"], "Votos TMDB": df_u["vote_count"], "Tu Nota": df_u["tu_rating"]}), 310)
        with o_c2:
            st.markdown("#### Películas más Mainstream")
            if obs.get("mas_mainstream"):
                df_m = pd.DataFrame(obs["mas_mainstream"])
                render_html_table(pd.DataFrame({"Película": df_m["nombre"], "Año": df_m["anio"], "Votos TMDB": df_m["vote_count"], "Tu Nota": df_m["tu_rating"]}), 310)

    # ================= 3. PASAPORTE Y MAPA MUNDIAL =================
    with tabs[3]:
        pas = data["pasaporte"]
        section_header("CARTOGRAFÍA CINEMATOGRÁFICA", "Pasaporte y Mapa Mundial")
        p1, p2, p3 = st.columns(3)
        with p1:
            metric_card("Total Países Vistos", f"{pas['total_paises']}", "En tu pasaporte cinematográfico", "#00e054")
        with p2:
            metric_card("País Fetiche (No Anglo)", pas["pais_fetiche_no_anglo"], "Tu rincón favorito fuera de Hollywood", "#ff8000")
        with p3:
            fronteras_txt = ", ".join(pas["fronteras_inexploradas"]) if pas["fronteras_inexploradas"] else "¡Todo el mundo explorado!"
            metric_card("Fronteras Inexploradas (<2%)", fronteras_txt, "Regiones pendientes", "#40bcf4")

        if pas["paises"]:
            df_map = pd.DataFrame(pas["paises"])
            df_map["color_log"] = np.log10(df_map["cantidad"] + 1)

            fig_map = px.choropleth(
                df_map,
                locations="iso_3",
                color="color_log",
                hover_name="nombre",
                hover_data={"iso_3": False, "color_log": False, "cantidad": True, "promedio_rating": True, "region": True},
                color_continuous_scale=["#232c38", "#40bcf4", "#00e054", "#ff8000"],
                labels={"cantidad": "Películas Vistas", "promedio_rating": "Promedio ★", "region": "Región"},
            )
            fig_map.update_geos(
                bgcolor="rgba(0,0,0,0)",
                showocean=True,
                oceancolor="#0f1318",
                showland=True,
                landcolor="#181f28",
                showcountries=True,
                countrycolor="rgba(255,255,255,0.08)",
            )
            fig_map.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#9aa7b8", family="Plus Jakarta Sans, sans-serif"),
                hoverlabel=dict(bgcolor="#161b22", bordercolor="rgba(255,255,255,0.16)", font=dict(color="#f3f6f9")),
                height=460,
                margin=dict(l=0, r=0, t=10, b=0),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig_map, use_container_width=True)

            m_c1, m_c2 = st.columns(2)
            with m_c1:
                st.markdown("#### Distribución por Continente / Región (%)")
                reg_d = pas["distribucion_regional_pct"]
                fig_reg = go.Figure(go.Bar(x=list(reg_d.keys()), y=list(reg_d.values()), text=[f"{v}%" for v in reg_d.values()], textposition="outside", marker_color="#40bcf4"))
                st.plotly_chart(apply_lb_layout(fig_reg, 290), use_container_width=True)
            with m_c2:
                st.markdown("#### Top Países en tu Historial")
                df_p_clean = pd.DataFrame({"País": df_map["nombre"], "Región": df_map["region"], "Vistas": df_map["cantidad"], "Promedio ★": df_map["promedio_rating"]})
                render_html_table(df_p_clean, 290)

    # ================= 4. ADN DE GÉNEROS =================
    with tabs[4]:
        gen = data["generos"]
        section_header("PERFIL TEMÁTICO", "ADN de Géneros", "Equilibrio entre lo que más mirás y lo que mejor calificás.")
        g_col1, g_col2 = st.columns([2, 3])
        with g_col1:
            st.markdown("#### Radar Cinéfilo")
            if gen["radar_top"]:
                df_rad = pd.DataFrame(gen["radar_top"])
                fig_rad = go.Figure(go.Scatterpolar(
                    r=df_rad["vistas"],
                    theta=df_rad["genero"],
                    fill="toself",
                    fillcolor="rgba(0, 224, 84, 0.18)",
                    line=dict(color="#00e054", width=2.2),
                ))
                fig_rad.update_layout(
                    polar=dict(
                        bgcolor="#161b22",
                        radialaxis=dict(visible=True, gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color="#6b7788")),
                        angularaxis=dict(gridcolor="rgba(255,255,255,0.08)", tickfont=dict(color="#d6dee7")),
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#f3f6f9", family="Plus Jakarta Sans, sans-serif"),
                    height=380,
                )
                st.plotly_chart(fig_rad, use_container_width=True)

        with g_col2:
            st.markdown("#### Matriz Volumen vs. Nota Promedio")
            if gen["matriz_completa"]:
                df_mat = pd.DataFrame(gen["matriz_completa"])
                fig_scat = px.scatter(
                    df_mat,
                    x="vistas",
                    y="promedio_rating",
                    text="genero",
                    size="vistas",
                    color="promedio_rating",
                    color_continuous_scale=["#40bcf4", "#00e054", "#ff8000"],
                )
                fig_scat.update_traces(textposition="top center", textfont=dict(color="#d6dee7", size=11))
                fig_scat.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(22,27,34,0.45)",
                    font=dict(color="#9aa7b8", family="Plus Jakarta Sans, sans-serif"),
                    hoverlabel=dict(bgcolor="#161b22", bordercolor="rgba(255,255,255,0.16)", font=dict(color="#f3f6f9")),
                    height=380,
                    xaxis=dict(title="Cantidad de Películas Vistas", gridcolor="rgba(255,255,255,0.05)"),
                    yaxis=dict(title="Nota Promedio ★", gridcolor="rgba(255,255,255,0.05)"),
                )
                st.plotly_chart(fig_scat, use_container_width=True)

    # ================= 5. SCREEN TIME Y MARATONES =================
    with tabs[5]:
        section_header("TIEMPO FRENTE A PANTALLA", "Screen Time y Maratones")
        st.info(f"💡 **Dato de Vida:** Llevás **{st_time['minutos_totales']:,} minutos** ({st_time['horas_totales']} horas / {st_time['dias_equivalentes']} días) frente a la pantalla. {st_time['equivalencia_curiosa']}")
        s1, s2, s3 = st.columns(3)
        with s1:
            metric_card("Duración Promedio", f"{st_time['duracion_promedio_min']} min", "Por película vista", "#40bcf4")
        with s2:
            metric_card("Formato Favorito", st_time["preferencia_formato"], "Rango de duración más frecuente", "#00e054")
        with s3:
            metric_card("Récord de Maratón", f"{st_time['dia_maraton_peliculas']} películas", f"{st_time['dia_maraton_fecha']} · ~{st_time['dia_maraton_minutos']} min", "#ff8000")

        dist_dur = st_time["distribucion_duracion"]
        fig_dur = go.Figure(go.Bar(x=list(dist_dur.keys()), y=list(dist_dur.values()), text=list(dist_dur.values()), textposition="outside", marker_color="#00e054"))
        st.plotly_chart(apply_lb_layout(fig_dur, 320), use_container_width=True)

    # ================= 6. PLACERES CULPABLES VS TMDB =================
    with tabs[6]:
        disc = data["discrepancia"]
        section_header(
            "VOS VS. EL CONSENSO GLOBAL",
            disc["tendencia_vs_mundo"],
            f"Diferencia media frente a TMDB: {disc['indice_discrepancia_promedio']} pts en escala 1–10.",
        )
        d1, d2 = st.columns(2)
        with d1:
            st.markdown("#### Placeres Culpables (Vos las amás, el mundo no tanto)")
            if disc["placeres_culpables"]:
                df_pc = pd.DataFrame(disc["placeres_culpables"])
                df_pc_clean = pd.DataFrame({
                    "Película": df_pc["nombre"],
                    "Año": df_pc["anio"],
                    "Tu Nota (s/10)": df_pc["tu_rating_10"],
                    "TMDB Global": df_pc["tmdb_rating_10"],
                    "Dif.": df_pc["diferencia"].apply(lambda x: f"+{x}"),
                })
                render_html_table(df_pc_clean, 350)
        with d2:
            st.markdown("#### Costado Implacable (Clásicos que vos castigaste)")
            if disc["costado_implacable"]:
                df_ci = pd.DataFrame(disc["costado_implacable"])
                df_ci_clean = pd.DataFrame({
                    "Película": df_ci["nombre"],
                    "Año": df_ci["anio"],
                    "Tu Nota (s/10)": df_ci["tu_rating_10"],
                    "TMDB Global": df_ci["tmdb_rating_10"],
                    "Dif.": df_ci["diferencia"],
                })
                render_html_table(df_ci_clean, 350)

    # ================= 7. WATCHLIST RECOMENDADOR Y RULETA =================
    with tabs[7]:
        wl = data["watchlist_analisis"]
        section_header("CURADURÍA DE PENDIENTES", "Watchlist Prioritaria y Ruleta")
        w_left, w_right = st.columns([3, 2])
        with w_left:
            st.markdown("#### Orden de Prioridad Algorítmico")
            if wl["recomendaciones_prioritarias"]:
                df_rec = pd.DataFrame(wl["recomendaciones_prioritarias"])
                df_rec_clean = pd.DataFrame({
                    "Película": df_rec["nombre"],
                    "Año": df_rec["anio"],
                    "Director": df_rec["director"],
                    "Por qué verla hoy": df_rec["motivo"],
                })
                render_html_table(df_rec_clean, 370)
        with w_right:
            st.markdown("#### Ruleta Inteligente de Watchlist")
            catalogo = wl.get("catalogo_ruleta", [])
            if catalogo:
                decadas_disp = ["Todas"] + sorted(list({c["decada"] for c in catalogo}))
                generos_disp = ["Todos"] + sorted(list({g for c in catalogo for g in c["generos"]}))
                f_dec = st.selectbox("Filtrar por Década:", decadas_disp)
                f_gen = st.selectbox("Filtrar por Género:", generos_disp)

                candidatas = [
                    c for c in catalogo
                    if (f_dec == "Todas" or c["decada"] == f_dec) and (f_gen == "Todos" or f_gen in c["generos"])
                ]
                if st.button("🎲 Girar la Ruleta para Hoy", type="primary", use_container_width=True):
                    if candidatas:
                        elegida = random.choice(candidatas)
                        st.success(f"🎬 **Hoy te toca ver:** {elegida['nombre']} ({elegida['anio']}) — Dir: {elegida['director']}\n\n*{elegida['motivo']}*")
                    else:
                        st.warning("No hay películas en tu Watchlist con esa combinación de filtros.")

    # ================= 8. DÉCADAS Y CRÍTICA =================
    with tabs[8]:
        section_header("ANATOMÍA DE TU CRÍTICA", "Calificaciones, Décadas y Sesgos")
        c_rat1, c_rat2 = st.columns([3, 2])
        with c_rat1:
            st.markdown("#### Curva de Calificaciones (0.5★ a 5.0★)")
            dist = data["distribucion_ratings"]
            fig_rat = go.Figure(go.Bar(
                x=list(dist.keys()),
                y=list(dist.values()),
                text=list(dist.values()),
                textposition="outside",
                marker_color="#00e054",
            ))
            st.plotly_chart(apply_lb_layout(fig_rat, 320), use_container_width=True)
        with c_rat2:
            st.markdown("#### Últimas 5 Estrellas")
            if data["obras_maestras"]:
                df_5 = pd.DataFrame(data["obras_maestras"])
                df_5_clean = pd.DataFrame({"Película": df_5["nombre"], "Año": df_5["anio"], "Fecha": df_5["fecha"]})
                render_html_table(df_5_clean, 300)

        st.markdown("#### Volumen vs. Nota Promedio por Década")
        decadas = data["analisis_decadas"]
        if decadas:
            df_dec = pd.DataFrame(decadas)
            fig_dec = go.Figure()
            fig_dec.add_trace(go.Bar(x=df_dec["decada"], y=df_dec["cantidad"], name="Vistas", text=df_dec["cantidad"], textposition="auto", marker_color="#40bcf4"))
            if df_dec["promedio_rating"].notna().any():
                fig_dec.add_trace(go.Scatter(x=df_dec["decada"], y=df_dec["promedio_rating"], name="Promedio ★", yaxis="y2", mode="lines+markers", line=dict(color="#ff8000", width=2.5), marker=dict(color="#ff8000", size=8)))
            fig_dec = apply_lb_layout(fig_dec, 340)
            fig_dec.update_layout(yaxis2=dict(overlaying="y", side="right", range=[2.0, 5.0], showgrid=False, tickfont=dict(color="#9aa7b8")))
            st.plotly_chart(fig_dec, use_container_width=True)

        # --- GABINETE DE SESGOS ---
        sesgos = data.get("gabinete_sesgos", {})
        if sesgos:
            st.divider()
            section_header("PSICOLOGÍA DE PUNTUACIÓN", "Gabinete de Sesgos")
            sf = sesgos.get("sesgo_fin_de_semana", {})
            st.markdown("#### Fin de Semana (Vie–Dom) vs. Semana (Lun–Jue)")
            if sf.get("disponible"):
                st.info(f"⚖️ **{sf['veredicto']}** _(Fuente: {sf.get('fuente_datos', '-')})_")
                s_c1, s_c2, s_c3 = st.columns(3)
                with s_c1:
                    metric_card("Lunes a Jueves", f"★ {sf['promedio_semana']}", f"{sf['cantidad_semana']} calificadas", "#40bcf4")
                with s_c2:
                    metric_card("Viernes a Domingo", f"★ {sf['promedio_finde']}", f"{sf['cantidad_finde']} calificadas", "#00e054")
                with s_c3:
                    diff_val = sf["diferencia_finde_vs_semana"]
                    signo = "+" if diff_val > 0 else ""
                    color_d = "#00e054" if diff_val > 0 else ("#ff8000" if diff_val < 0 else "#40bcf4")
                    metric_card("Diferencia Finde vs. Semana", f"{signo}{diff_val:.2f}★", "Positivo = más generoso en finde", color_d)
            else:
                st.caption(sf.get("veredicto", "Sin suficientes calificaciones con fecha para comparar."))

            sesgo_dur = sesgos.get("sesgo_duracion", [])
            if any(x["cantidad"] > 0 for x in sesgo_dur):
                st.markdown("#### Nota Promedio según Duración")
                st.caption(sesgos.get("veredicto_duracion", ""))
                df_sd = pd.DataFrame(sesgo_dur)
                fig_sd = go.Figure(go.Bar(
                    x=df_sd["tramo"],
                    y=df_sd["promedio_rating"],
                    text=[f"{r}★ ({n})" for r, n in zip(df_sd["promedio_rating"], df_sd["cantidad"])],
                    textposition="outside",
                    marker_color="#ff8000",
                ))
                fig_sd = apply_lb_layout(fig_sd, 300)
                fig_sd.update_layout(yaxis=dict(range=[0, 5.4], gridcolor="rgba(255,255,255,0.06)"))
                st.plotly_chart(fig_sd, use_container_width=True)

    # ================= 9. ORÁCULO & CUESTIONARIO =================
    with tabs[9]:
        hist = data.get("historial_visto", {})
        n_excluidas = max(len(hist.get("tmdb_ids", [])), len(hist.get("titulos_anio", [])))
        section_header(
            "RECOMENDADOR EN VIVO",
            "Oráculo & Cuestionario TMDB",
            f"Consultamos TMDB según tu clima de hoy y descartamos automáticamente las {n_excluidas} películas que ya viste.",
        )

        q1, q2 = st.columns(2)
        with q1:
            mood = st.selectbox(
                "1. ¿Qué clima o mood buscás hoy?",
                [
                    "Tensión y Misterio",
                    "Viaje Surrealista / Autor",
                    "Épica e Historia",
                    "Adrenalina y Acción",
                    "Drama Humano",
                    "Risas y Desconexión",
                ],
            )
            epoca = st.selectbox(
                "3. ¿De qué época tenés ganas?",
                [
                    "Sorprendeme",
                    "Clásico (Pre-1970)",
                    "Videoclub (70s-90s)",
                    "Siglo XXI (2000-Hoy)",
                ],
            )
        with q2:
            duracion = st.selectbox(
                "2. ¿Cuánto tiempo tenés disponible?",
                [
                    "Cualquiera",
                    "Corta (< 100 min)",
                    "Estándar (100-130 min)",
                    "Épica Sin Apuro (+130 min)",
                ],
            )
            rareza = st.selectbox(
                "4. ¿Qué nivel de rareza preferís?",
                [
                    "Consagrada / Aclamada",
                    "Joya de Culto / Menos conocida",
                    "Alineada con tus directores favoritos",
                ],
            )

        if st.button("🔮 Recomendar Películas", type="primary", use_container_width=True):
            payload = {
                "mood": mood,
                "duracion": duracion,
                "epoca": epoca,
                "rareza": rareza,
                "vistos_tmdb_ids": hist.get("tmdb_ids", []),
                "vistos_titulos_anio": hist.get("titulos_anio", []),
                "directores_favoritos_ids": hist.get("directores_favoritos_ids", []),
                "limite": 8,
            }
            with st.spinner("Consultando el Oráculo de TMDB y filtrando tu historial..."):
                try:
                    st.session_state["oracle_results"] = get_oracle_recommendations(payload)
                except Exception as e:
                    st.error(str(e))

        oracle = st.session_state.get("oracle_results")
        if oracle:
            if oracle.get("mensaje"):
                st.info(oracle["mensaje"])
            descartadas = oracle.get("total_descartadas_vistas", 0)
            recs = oracle.get("recomendaciones", [])
            st.caption(f"Mostrando **{len(recs)}** recomendaciones inéditas para vos (se descartaron automáticamente **{descartadas}** que ya viste).")

            if not recs:
                st.warning("No encontramos películas inéditas con esa combinación exacta. Probá relajar alguno de los filtros.")
            else:
                for row_start in range(0, len(recs), 4):
                    fila = recs[row_start:row_start + 4]
                    r_cols = st.columns(4)
                    for idx, m in enumerate(fila):
                        poster = m.get("poster_url") or "https://placehold.co/300x450/161b22/6b7788?text=Sin+Poster"
                        dur_txt = f"{m['duracion_min']} min" if m.get("duracion_min") else "Duración N/D"
                        with r_cols[idx]:
                            st.markdown(f"""
                            <div class="hito-card" style="margin-bottom:14px;">
                                <img src="{_esc(poster)}" class="hito-poster" />
                                <div class="hito-title">{_esc(m['titulo'])} <span style="color:#6b7788; font-weight:400;">({_esc(m['anio'])})</span></div>
                                <div class="hito-meta" style="color:#ff8000;">★ {_esc(m['tmdb_rating'])}/10 <span style="color:#6b7788;">· {_esc(dur_txt)}</span></div>
                                <div style="color:#40bcf4; font-size:0.78rem; margin-top:4px;">Dir: {_esc(m['director'])}</div>
                                <div style="color:#9aa7b8; font-size:0.8rem; margin-top:8px; line-height:1.4;">{_esc(m['sinopsis'])}</div>
                                <div style="color:#00e054; font-size:0.74rem; margin-top:10px; border-top:1px solid rgba(255,255,255,0.075); padding-top:7px;">✦ {_esc(m['motivo'])}</div>
                            </div>
                            """, unsafe_allow_html=True)
