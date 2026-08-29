# Project agent memory

This file is the project's committed home for project-intrinsic agent knowledge: build, test, release, architecture, and sharp-edge notes that should travel with the code.

- Add durable project-specific notes here as they are discovered through real work.

## Frontend

- Entrypoint: `main.py` -> `src.frontend.app.main`. Page UI lives in `src/frontend/app.py`; theming and the toggle live in `src/frontend/theme.py`.
- Run: `uv sync`, then `uv run streamlit run main.py`. Tests `uv run pytest`, lint `uv run ruff check`.
- Theming: dark/light is driven entirely from `src/frontend/theme.py`. Every colour is a
  `--ru-*` CSS custom property defined once per mode in `THEME_TOKENS`; app code (including
  inline `st.markdown` HTML) must reference `var(--ru-...)`, never a raw hex. `theme.apply_theming()`
  is called once right after `st.set_page_config` and also draws the fixed top-right toggle.
- `.streamlit/config.toml` `[theme]` is the pre-CSS paint and is kept in lock-step with the
  LIGHT palette only; the dark palette is applied at runtime via the CSS variables.
- Streamlit 1.59 renders `st.selectbox`/`st.multiselect` via react-aria
  (`div[role="group"]` around `input[role="combobox"]`), not BaseWeb; theme CSS targets both.
- `st.dataframe` paints on a canvas that cannot follow the runtime theme, so static tables use
  `theme.render_dataframe()` (a token-styled HTML table) instead.

## Maintaining this file

Keep this file for knowledge useful to almost every future agent session in this project.
Do not repeat what the codebase already shows; point to the authoritative file or command instead.
Prefer rewriting or pruning existing entries over appending new ones.
When updating this file, preserve this bar for all agents and keep entries concise.
