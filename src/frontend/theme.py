"""Dark / light theming for the RISE UP Streamlit UI.

Streamlit 1.59 has no first-class runtime theme switcher, so the whole look is
driven from a single set of design tokens (:data:`THEME_TOKENS`) emitted as CSS
custom properties (``--ru-*``). The rules in :data:`_STYLESHEET` reference only
those tokens, so the two modes never duplicate a stylesheet.

Mode resolution, in priority order:

1. an explicit user choice (the fixed top-right toggle), persisted in
   ``st.session_state`` and the URL query string so it survives navigation and a
   full page reload;
2. the viewer's operating-system / browser preference. The first paint gets this
   right with no server round-trip via an ``@media (prefers-color-scheme: dark)``
   fallback block; a tiny ``components.html`` shim then mirrors the preference
   into a cookie so the server also knows it on later loads (needed so the toggle
   knows which way to flip and which label to show);
3. light mode, when nothing else is known.

``st.context.theme.type`` is intentionally not used for step 2: it is inferred
from the configured background colour (which ``.streamlit/config.toml`` pins to
the light palette), so it cannot see the OS preference.
"""

from __future__ import annotations

from html import escape

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

_EXPLICIT_PARAM = "theme"
_EXPLICIT_STATE = "theme_choice"
_SYSTEM_COOKIE = "ru_sys"
_TOGGLE_KEY = "ru_theme_toggle"

_VALID_MODES = ("light", "dark")

# The NVIDIA-green accent is shared by both palettes.
_ACCENT = "#76B900"

# --- Design tokens -----------------------------------------------------------
# One entry per CSS custom property; every colour used anywhere in the app
# resolves to one of these.
THEME_TOKENS: dict[str, dict[str, str]] = {
    "light": {
        "accent": _ACCENT,
        "accent-hover": "#5A8F00",
        "accent-soft-bg": "#F1F8E8",
        "accent-soft-border": _ACCENT,
        "app-bg": "#F7F8FA",
        "surface": "#FFFFFF",
        "surface-muted": "#F7F8FA",
        "sidebar-bg": "#FFFFFF",
        "border": "#E4E7EC",
        "border-strong": "#98A2B3",
        "text": "#171A1F",
        "text-muted": "#667085",
        "text-faint": "#98A2B3",
        "input-bg": "#FFFFFF",
        "code-bg": "#F7F8FA",
        "danger": "#DC2626",
        "timeline-track": "#E4E7EC",
        "shadow": "rgba(16, 24, 40, 0.06)",
        "status-verified-bg": "#F1F8E8",
        "status-verified-fg": "#16A34A",
        "status-review-bg": "#FFFBEB",
        "status-review-fg": "#D97706",
        "status-unreviewed-bg": "#F3F4F6",
        "status-unreviewed-fg": "#667085",
        "sev-5-bg": "#FEE2E2",
        "sev-5-fg": "#DC2626",
        "sev-4-bg": "#FFEDD5",
        "sev-4-fg": "#EA580C",
        "sev-3-bg": "#FEF3C7",
        "sev-3-fg": "#D97706",
        "sev-2-bg": "#ECFDF5",
        "sev-2-fg": "#16A34A",
        "sev-1-bg": "#F3F4F6",
        "sev-1-fg": "#667085",
    },
    "dark": {
        "accent": _ACCENT,
        "accent-hover": "#8FD421",
        "accent-soft-bg": "rgba(118, 185, 0, 0.14)",
        "accent-soft-border": _ACCENT,
        "app-bg": "#0E1117",
        "surface": "#171B23",
        "surface-muted": "#1C212B",
        "sidebar-bg": "#12161E",
        "border": "#2A2F3A",
        "border-strong": "#3D4452",
        "text": "#E6E8EB",
        "text-muted": "#9AA4B2",
        "text-faint": "#6B7280",
        "input-bg": "#1C212B",
        "code-bg": "#12161E",
        "danger": "#F87171",
        "timeline-track": "#2A2F3A",
        "shadow": "rgba(0, 0, 0, 0.45)",
        "status-verified-bg": "rgba(22, 163, 74, 0.18)",
        "status-verified-fg": "#4ADE80",
        "status-review-bg": "rgba(217, 119, 6, 0.18)",
        "status-review-fg": "#FBBF24",
        "status-unreviewed-bg": "rgba(148, 163, 184, 0.16)",
        "status-unreviewed-fg": "#CBD5E1",
        "sev-5-bg": "rgba(220, 38, 38, 0.22)",
        "sev-5-fg": "#F87171",
        "sev-4-bg": "rgba(234, 88, 12, 0.22)",
        "sev-4-fg": "#FB923C",
        "sev-3-bg": "rgba(217, 119, 6, 0.22)",
        "sev-3-fg": "#FBBF24",
        "sev-2-bg": "rgba(22, 163, 74, 0.20)",
        "sev-2-fg": "#4ADE80",
        "sev-1-bg": "rgba(148, 163, 184, 0.16)",
        "sev-1-fg": "#CBD5E1",
    },
}


def resolve_theme(
    system_preference: str | None,
    explicit_choice: str | None,
) -> str:
    """Return the palette name (``"light"`` / ``"dark"``) to render.

    An explicit user choice always wins. Otherwise the OS/browser preference is
    used when known, and anything unrecognised or missing falls back to light.
    """
    if explicit_choice in _VALID_MODES:
        return explicit_choice  # type: ignore[return-value]
    if system_preference in _VALID_MODES:
        return system_preference  # type: ignore[return-value]
    return "light"


def _normalise(value: str | None) -> str | None:
    if value is None:
        return None
    value = str(value).strip().lower()
    return value if value in _VALID_MODES else None


def _explicit_choice() -> str | None:
    """Explicit choice from the URL (survives reload), falling back to session."""
    from_param = _normalise(st.query_params.get(_EXPLICIT_PARAM))
    if from_param is not None:
        st.session_state[_EXPLICIT_STATE] = from_param
        return from_param
    return _normalise(st.session_state.get(_EXPLICIT_STATE))


def _system_preference() -> str | None:
    try:
        return _normalise(st.context.cookies.get(_SYSTEM_COOKIE))
    except Exception:
        return None


def _tokens_block(selector: str, mode: str) -> str:
    body = "\n".join(
        f"    --ru-{name}: {value};" for name, value in THEME_TOKENS[mode].items()
    )
    return f"{selector} {{\n{body}\n}}"


# Loaded first so the @import stays at the top of the generated stylesheet.
_FONT_IMPORT = (
    "@import url('https://fonts.googleapis.com/css2?"
    "family=Inter:wght@300;400;500;600;700&display=swap');"
)

# Single stylesheet body. Every colour references a --ru-* token.
_STYLESHEET = """
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"],
[data-testid="stApp"] {
    font-family: 'Inter', sans-serif !important;
    background-color: var(--ru-app-bg) !important;
    color: var(--ru-text) !important;
}
[data-testid="stHeader"] { background: transparent !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: var(--ru-sidebar-bg) !important;
    border-right: 1px solid var(--ru-border) !important;
}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--ru-text-muted) !important;
    font-size: 14px;
}

/* Headings + body text */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif !important;
    color: var(--ru-text) !important;
    font-weight: 600 !important;
}
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li, [data-testid="stText"],
label, [data-testid="stWidgetLabel"] p {
    color: var(--ru-text) !important;
}
[data-testid="stMarkdownContainer"] a { color: var(--ru-accent) !important; }

/* Sidebar nav buttons */
section[data-testid="stSidebar"] div.stButton > button {
    text-align: left !important;
    padding: 10px 16px !important;
    font-weight: 500 !important;
    font-size: 14px !important;
    border-radius: 8px !important;
    width: 100% !important;
    transition: all 0.2s ease !important;
}
section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background-color: var(--ru-accent-soft-bg) !important;
    color: var(--ru-text) !important;
    border: 1px solid var(--ru-accent-soft-border) !important;
    box-shadow: none !important;
    font-weight: 600 !important;
}
section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {
    background-color: var(--ru-surface) !important;
    color: var(--ru-text-muted) !important;
    border: 1px solid var(--ru-border) !important;
}
section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
    background-color: var(--ru-surface-muted) !important;
    color: var(--ru-text) !important;
    border-color: var(--ru-border-strong) !important;
}

/* Main-view buttons */
div[data-testid="stMainBlockContainer"] div.stButton > button[kind="primary"] {
    background-color: var(--ru-accent) !important;
    border: 1px solid var(--ru-accent) !important;
    color: #FFFFFF !important;
    border-radius: 6px !important;
    font-weight: 600 !important;
    padding: 8px 16px !important;
    box-shadow: none !important;
}
div[data-testid="stMainBlockContainer"] div.stButton > button[kind="primary"]:hover {
    background-color: var(--ru-accent-hover) !important;
    border-color: var(--ru-accent-hover) !important;
}
div[data-testid="stMainBlockContainer"] div.stButton > button[kind="secondary"] {
    background-color: var(--ru-surface) !important;
    border: 1px solid var(--ru-border) !important;
    color: var(--ru-text) !important;
    border-radius: 6px !important;
}
div[data-testid="stMainBlockContainer"] div.stButton > button[kind="secondary"]:hover {
    background-color: var(--ru-surface-muted) !important;
    border-color: var(--ru-border-strong) !important;
}

/* Inputs, selects, textareas. Streamlit 1.59 renders selectbox/multiselect via
   react-aria (div[role="group"] wrapping an input[role="combobox"]); older
   BaseWeb hooks are kept for widgets that still use them. */
input, textarea, [role="combobox"],
[data-testid="stSelectbox"] div[role="group"],
[data-testid="stMultiSelect"] div[role="group"],
[data-baseweb="select"] > div, [data-baseweb="input"] > div,
[data-baseweb="textarea"] > div, [data-baseweb="base-input"] {
    background-color: var(--ru-input-bg) !important;
    border-color: var(--ru-border) !important;
    color: var(--ru-text) !important;
}
[data-testid="stSelectbox"] svg, [data-testid="stMultiSelect"] svg,
[data-baseweb="select"] svg { fill: var(--ru-text-muted) !important; }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"],
[role="listbox"], .react-aria-Popover, .react-aria-ListBox {
    background-color: var(--ru-surface) !important;
    color: var(--ru-text) !important;
    border-color: var(--ru-border) !important;
}
[role="option"] { background-color: transparent !important; color: var(--ru-text) !important; }
[role="option"]:hover, [role="option"][data-focused], [role="option"][aria-selected="true"] {
    background-color: var(--ru-surface-muted) !important;
}
[data-testid="stFileUploaderDropzone"] {
    background-color: var(--ru-surface-muted) !important;
    border-color: var(--ru-border) !important;
    color: var(--ru-text-muted) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] div[role="slider"] {
    background-color: var(--ru-accent) !important;
}

/* Bordered containers / cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--ru-surface) !important;
    border-color: var(--ru-border) !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] details {
    background-color: var(--ru-surface) !important;
    border-color: var(--ru-border) !important;
}
[data-testid="stExpander"] summary { color: var(--ru-text) !important; }

/* Metric cards */
div[data-testid="stMainBlockContainer"] div[data-testid="stMetric"] {
    background-color: var(--ru-surface);
    border: 1px solid var(--ru-border);
    border-radius: 10px;
    padding: 16px 20px;
}
[data-testid="stMetricValue"], [data-testid="stMetricLabel"] p {
    color: var(--ru-text) !important;
}

[data-testid="stAlertContainer"] { color: var(--ru-text) !important; }

/* Tables -- native st.table and the themed HTML table used for the records log */
[data-testid="stTable"] table { color: var(--ru-text) !important; }
[data-testid="stTable"] th {
    background-color: var(--ru-surface-muted) !important;
    color: var(--ru-text-muted) !important;
    border-color: var(--ru-border) !important;
}
[data-testid="stTable"] td { border-color: var(--ru-border) !important; }
.ru-table-wrap {
    border: 1px solid var(--ru-border);
    border-radius: 10px;
    overflow-x: auto;
}
.ru-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.ru-table th, .ru-table td {
    border-bottom: 1px solid var(--ru-border);
    padding: 8px 12px;
    text-align: left;
    color: var(--ru-text);
    white-space: nowrap;
}
.ru-table th {
    color: var(--ru-text-muted);
    font-weight: 600;
    text-transform: uppercase;
    font-size: 11px;
    letter-spacing: 0.4px;
    background-color: var(--ru-surface-muted);
}
.ru-table tbody tr:last-child td { border-bottom: 0; }
.ru-table tbody tr:hover td { background-color: var(--ru-surface-muted); }

/* Code / terminal output */
pre, pre code, [data-testid="stCode"], code {
    color: var(--ru-text) !important;
    background-color: var(--ru-code-bg) !important;
    border-color: var(--ru-border) !important;
}

/* Vega bar charts: keep the plotting surface and labels on-theme.
   Streamlit paints the <svg class="marks"> background from config.toml (the
   light palette), so it has to be forced transparent for dark mode. */
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] {
    background-color: var(--ru-surface) !important;
    border: 1px solid var(--ru-border) !important;
    border-radius: 10px;
    padding: 8px;
}
[data-testid="stVegaLiteChart"] svg.marks,
[data-testid="stArrowVegaLiteChart"] svg.marks,
[data-testid="stVegaLiteChart"] .chart-wrapper,
[data-testid="stArrowVegaLiteChart"] .chart-wrapper {
    background: transparent !important;
}
[data-testid="stVegaLiteChart"] svg text,
[data-testid="stArrowVegaLiteChart"] svg text { fill: var(--ru-text-muted) !important; }
[data-testid="stVegaLiteChart"] svg .background > rect,
[data-testid="stArrowVegaLiteChart"] svg .background > rect { fill: transparent !important; }
[data-testid="stVegaLiteChart"] svg .mark-rule line,
[data-testid="stArrowVegaLiteChart"] svg .mark-rule line { stroke: var(--ru-border) !important; }

[data-testid="stMarkdownContainer"] hr { border-top-color: var(--ru-border) !important; }

/* Status + severity badges (used inside custom HTML blocks) */
.status-badge {
    display: inline-block; padding: 4px 10px; font-size: 11px; font-weight: 600;
    border-radius: 20px; text-transform: uppercase; letter-spacing: 0.5px;
}
.status-verified { background-color: var(--ru-status-verified-bg); color: var(--ru-status-verified-fg); }
.status-review { background-color: var(--ru-status-review-bg); color: var(--ru-status-review-fg); }
.status-unreviewed { background-color: var(--ru-status-unreviewed-bg); color: var(--ru-status-unreviewed-fg); }
.sev-badge {
    display: inline-block; padding: 2px 8px; font-size: 11px; font-weight: 600; border-radius: 4px;
}
.sev-5 { background-color: var(--ru-sev-5-bg); color: var(--ru-sev-5-fg); }
.sev-4 { background-color: var(--ru-sev-4-bg); color: var(--ru-sev-4-fg); }
.sev-3 { background-color: var(--ru-sev-3-bg); color: var(--ru-sev-3-fg); }
.sev-2 { background-color: var(--ru-sev-2-bg); color: var(--ru-sev-2-fg); }
.sev-1 { background-color: var(--ru-sev-1-bg); color: var(--ru-sev-1-fg); }

/* Fixed top-right theme toggle -- rides above every view. */
.st-key-ru_theme_toggle {
    position: fixed !important;
    top: 0.55rem;
    right: 3.25rem;
    width: auto !important;
    z-index: 1000000 !important;
}
.st-key-ru_theme_toggle div.stButton button {
    background-color: var(--ru-surface) !important;
    color: var(--ru-text) !important;
    border: 1px solid var(--ru-border) !important;
    border-radius: 999px !important;
    padding: 5px 15px !important;
    min-height: 0 !important;
    font-size: 13px !important;
    font-weight: 600 !important;
    box-shadow: 0 1px 3px var(--ru-shadow) !important;
}
.st-key-ru_theme_toggle div.stButton button:hover {
    border-color: var(--ru-accent) !important;
    color: var(--ru-accent) !important;
}
@media (max-width: 640px) {
    .st-key-ru_theme_toggle { right: 0.75rem; }
}
"""


def _stylesheet(mode: str, system_driven: bool) -> str:
    """Build the full <style> text for ``mode``.

    When ``system_driven`` (no explicit choice yet), the base palette is light
    with an ``@media (prefers-color-scheme: dark)`` override, so the first paint
    matches the OS with no server round-trip. When the choice is explicit, a
    single deterministic ``:root`` block is emitted instead.
    """
    parts = [_FONT_IMPORT, _tokens_block(":root", "light")]
    if system_driven:
        parts.append(
            "@media (prefers-color-scheme: dark) {\n"
            + _tokens_block(":root", "dark")
            + "\n}"
        )
    elif mode == "dark":
        parts.append(_tokens_block(":root", "dark"))
    parts.append(_STYLESHEET)
    return "<style>\n" + "\n\n".join(parts) + "\n</style>"


def _system_cookie_shim() -> None:
    """Mirror ``prefers-color-scheme`` into a cookie the server can read.

    Runs in the component iframe. On the very first visit (cookie absent) it
    writes the cookie and reloads once so the server picks it up; after that it
    only reloads if the viewer flips their OS theme. The media-query block in the
    stylesheet means even that first pre-reload paint is already correct.
    """
    components.html(
        """
        <script>
        (function () {
            try {
                var mq = window.matchMedia('(prefers-color-scheme: dark)');
                function current() {
                    var m = document.cookie.match(/(?:^|;)\\s*ru_sys=(dark|light)/);
                    return m ? m[1] : null;
                }
                function alreadyReloaded(sys) {
                    try { return window.sessionStorage.getItem('ru_sys_synced') === sys; }
                    catch (e) { return false; }
                }
                function markReloaded(sys) {
                    try { window.sessionStorage.setItem('ru_sys_synced', sys); }
                    catch (e) { /* storage blocked: cookie re-read guard still applies */ }
                }
                function sync() {
                    var sys = mq.matches ? 'dark' : 'light';
                    if (current() === sys) return;
                    document.cookie = 'ru_sys=' + sys +
                        ';path=/;max-age=31536000;SameSite=Lax';
                    if (current() !== sys) return;
                    if (alreadyReloaded(sys)) return;
                    markReloaded(sys);
                    window.parent.location.reload();
                }
                sync();
                if (mq.addEventListener) mq.addEventListener('change', sync);
                else if (mq.addListener) mq.addListener(sync);
            } catch (e) { /* unsupported / cross-origin: light fallback stands */ }
        })();
        </script>
        """,
        height=0,
    )


def render_dataframe(df: pd.DataFrame) -> None:
    """Render a read-only dataframe as a fully theme-aware HTML table.

    Streamlit's native ``st.dataframe`` paints onto a canvas whose colours come
    from ``config.toml`` (pinned to light), so it cannot follow the runtime
    theme. For a static records log an HTML table driven by the ``--ru-*`` tokens
    stays consistent in both modes.
    """
    head = "".join(f"<th>{escape(str(c))}</th>" for c in df.columns)
    rows = "".join(
        "<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in row) + "</tr>"
        for row in df.itertuples(index=False, name=None)
    )
    st.markdown(
        f'<div class="ru-table-wrap"><table class="ru-table">'
        f"<thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>",
        unsafe_allow_html=True,
    )


def apply_theming() -> str:
    """Resolve the mode, inject the stylesheet and draw the top-right toggle.

    Returns the resolved mode name. Must be called once, right after
    ``st.set_page_config``.
    """
    explicit = _explicit_choice()
    system = _system_preference()
    mode = resolve_theme(system, explicit)

    st.markdown(
        _stylesheet(mode, system_driven=explicit is None), unsafe_allow_html=True
    )
    _system_cookie_shim()

    # The toggle always writes an explicit choice, flipping the current mode.
    label = "\U0001f319 Dark" if mode == "dark" else "☀️ Light"
    if st.button(label, key=_TOGGLE_KEY, help="Switch between light and dark mode"):
        new_mode = "light" if mode == "dark" else "dark"
        st.session_state[_EXPLICIT_STATE] = new_mode
        st.query_params[_EXPLICIT_PARAM] = new_mode
        st.rerun()

    return mode
