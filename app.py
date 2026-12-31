import os
import gradio as gr
import pandas as pd

from charts import (
    area_chart,
    bar_chart,
    box_plot,
    bubble_chart,
    count_plot,
    heatmap,
    histogram,
    line_chart,
    pie_chart,
    scatter_plot,
    violin_plot,
)
from filters import (
    DATA_FILE,
    AGE_COL,
    POV_COL,
    STATE_COL,
    RACE_COL,
    CAUSE_COL,
    ARMED_COL,
    GENDER_COL,
    apply_filters,
    get_summary,
    load_and_clean_data,
    save_filtered_csv,
)

# ── Load data ────────────────────────────────────────────────────────────────
raw_df, df, cleaning_report = load_and_clean_data(DATA_FILE)

ALL_STATES   = sorted(df[STATE_COL].unique().tolist())
ALL_RACES    = sorted(df[RACE_COL].unique().tolist())
ALL_CAUSES   = sorted(df[CAUSE_COL].unique().tolist())
ALL_ARMED    = sorted(df[ARMED_COL].unique().tolist())
ALL_GENDERS  = sorted(df[GENDER_COL].unique().tolist())
MIN_AGE      = float(df[AGE_COL].min())
MAX_AGE      = float(df[AGE_COL].max())
MIN_POV      = float(df[POV_COL].min())
MAX_POV      = float(df[POV_COL].max())

# ── CSS ──────────────────────────────────────────────────────────────────────
css = """
:root {
    --accent:       #1a2744;
    --accent-light: #2e4080;
    --highlight:    #378ADD;
    --danger:       #e24b4a;
    --success:      #1D9E75;
    --warn:         #EF9F27;
    --text:         #111827;
    --muted:        #6b7280;
    --border:       #e5e7eb;
    --panel:        #ffffff;
    --bg:           #f4f6fb;
}

.gradio-container {
    background: var(--bg) !important;
    font-family: 'Inter', ui-sans-serif, system-ui, sans-serif !important;
}
.main { max-width: 100% !important; padding: 0 !important; }
footer { display: none !important; }

/* ── Header ── */
.header-card {
    background: var(--accent);
    padding: 18px 28px 14px;
    border-radius: 0;
}
.header-card h1 {
    color: #ffffff !important;
    font-size: 22px !important;
    font-weight: 700 !important;
    margin: 0 0 4px 0 !important;
}
.header-card p {
    color: rgba(255,255,255,0.65) !important;
    font-size: 13px !important;
    margin: 0 !important;
}

/* ── App shell ── */
.app-shell  { width: 100%; }
.body-shell { gap: 0 !important; align-items: stretch !important; }

/* ── Sidebar ── */
.sidebar-col {
    width: 270px !important;
    min-width: 270px !important;
    max-width: 270px !important;
    background: var(--panel) !important;
    border-right: 1px solid var(--border) !important;
    padding: 16px 14px !important;
}
.sidebar-col label { font-size: 12px !important; color: var(--muted) !important; font-weight: 500 !important; }
.filter-section-title {
    font-size: 11px !important;
    font-weight: 700 !important;
    letter-spacing: .8px !important;
    color: var(--accent) !important;
    text-transform: uppercase !important;
    margin: 12px 0 6px !important;
    padding-bottom: 4px !important;
    border-bottom: 1px solid var(--border) !important;
}

/* ── Main content ── */
.main-col {
    flex: 1 !important;
    min-width: 0 !important;
    padding: 16px !important;
    background: var(--bg) !important;
}

/* ── KPI cards ── */
.kpi-row { gap: 10px !important; }
.kpi-card {
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 14px 16px !important;
    min-height: 80px !important;
}
.kpi-card .label {
    font-size: 11px !important;
    color: var(--muted) !important;
    text-transform: uppercase !important;
    letter-spacing: .5px !important;
}
.kpi-card .value {
    font-size: 26px !important;
    font-weight: 700 !important;
    color: var(--accent) !important;
    line-height: 1.1 !important;
}
.kpi-card .sub {
    font-size: 11px !important;
    color: var(--muted) !important;
}

/* ── Chart cards ── */
.chart-card {
    background: var(--panel) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    padding: 14px !important;
}
.chart-card .title {
    font-size: 13px !important;
    font-weight: 600 !important;
    color: var(--text) !important;
    margin-bottom: 8px !important;
}

/* ── Tabs ── */
.tab-nav button {
    font-size: 13px !important;
    font-weight: 500 !important;
    color: var(--muted) !important;
    border-radius: 6px 6px 0 0 !important;
}
.tab-nav button.selected {
    color: var(--accent) !important;
    border-bottom: 2px solid var(--accent) !important;
}

/* ── Buttons ── */
.reset-btn button {
    background: var(--danger) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 7px !important;
    font-weight: 600 !important;
    width: 100% !important;
}
.export-btn button {
    background: var(--success) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 7px !important;
    font-weight: 600 !important;
    width: 100% !important;
}

/* ── Data table ── */
.data-table { border-radius: 10px !important; overflow: hidden !important; }

/* ── Cleaning report ── */
.clean-report textarea {
    font-family: monospace !important;
    font-size: 12px !important;
    background: #f8f9fa !important;
}
"""

# ── KPI HTML helpers ─────────────────────────────────────────────────────────
def _kpi_html(label: str, value, sub: str = "", color: str = "#1a2744") -> str:
    return f"""
<div class='kpi-card' style='text-align:center'>
  <div class='label'>{label}</div>
  <div class='value' style='color:{color}'>{value}</div>
  <div class='sub'>{sub}</div>
</div>"""


def build_kpi_row(summary: dict) -> str:
    return (
        _kpi_html("Total Records",  summary["total_records"],  "after filters",         "#1a2744")
        + _kpi_html("States Covered", summary["states_count"],   "unique states",          "#378ADD")
        + _kpi_html("Avg Age",         f"{summary['avg_age']}",   "years",                  "#1D9E75")
        + _kpi_html("Gunshot %",       f"{summary['gunshot_pct']}%", "of all causes",       "#e24b4a")
        + _kpi_html("Unarmed %",       f"{summary['unarmed_pct']}%", "of incidents",        "#EF9F27")
        + _kpi_html("Avg Poverty",     f"{summary['avg_poverty']}%", "poverty rate",        "#534AB7")
    )


# ── Master update function ────────────────────────────────────────────────────
def update_dashboard(
    sel_states, sel_races, sel_causes, sel_armed, sel_gender,
    age_min, age_max, pov_min, pov_max, search_text,
):
    filtered = apply_filters(
        df,
        selected_states=sel_states,
        selected_races=sel_races,
        selected_causes=sel_causes,
        selected_armed=sel_armed,
        selected_gender=sel_gender,
        min_age=age_min,
        max_age=age_max,
        min_pov=pov_min,
        max_pov=pov_max,
        search_text=search_text,
    )

    summary = get_summary(filtered)
    kpi_html = build_kpi_row(summary)

    display_cols = [c for c in [
        "name", "age", "gender", "raceethnicity", "cause", "armed",
        "city", "state", "month", "year", "pov", "p_income", "urate",
    ] if c in filtered.columns]

    table_df = filtered[display_cols].head(200)

    return (
        kpi_html,
        pie_chart(filtered),
        histogram(filtered),
        line_chart(filtered),
        bar_chart(filtered),
        scatter_plot(filtered),
        box_plot(filtered),
        heatmap(filtered),
        area_chart(filtered),
        count_plot(filtered),
        violin_plot(filtered),
        bubble_chart(filtered),
        table_df,
    )


def reset_filters():
    return (
        [],                 # states
        [],                 # races
        [],                 # causes
        [],                 # armed
        [],                 # gender
        MIN_AGE, MAX_AGE,   # age range
        MIN_POV, MAX_POV,   # pov range
        "",                 # search
    )


def export_data(
    sel_states, sel_races, sel_causes, sel_armed, sel_gender,
    age_min, age_max, pov_min, pov_max, search_text,
):
    filtered = apply_filters(
        df,
        selected_states=sel_states,
        selected_races=sel_races,
        selected_causes=sel_causes,
        selected_armed=sel_armed,
        selected_gender=sel_gender,
        min_age=age_min,
        max_age=age_max,
        min_pov=pov_min,
        max_pov=pov_max,
        search_text=search_text,
    )
    path = save_filtered_csv(filtered)
    return path


# ── Build Gradio UI ───────────────────────────────────────────────────────────
with gr.Blocks(css=css, title="Police Killings Dashboard") as demo:

    # Header
    with gr.Row(elem_classes="header-card"):
        gr.HTML("""
        <h1>🚨 Police Killings in America — Data Dashboard</h1>
        <p>Exploratory Data Analysis · Dataset: police_killings.csv · Course: Exploratory Data Analysis</p>
        """)

    with gr.Row(elem_classes="body-shell"):

        # ── Sidebar ──────────────────────────────────────────────────────────
        with gr.Column(elem_classes="sidebar-col", scale=0):
            gr.HTML("<div class='filter-section-title'>🔍 Search</div>")
            search_input = gr.Textbox(
                placeholder="Name, city, agency, state…",
                label="Keyword Search",
                lines=1,
            )

            gr.HTML("<div class='filter-section-title'>📋 Category Filters</div>")
            state_filter = gr.Dropdown(
                choices=ALL_STATES, multiselect=True,
                label="State (multi-select)", value=[],
            )
            race_filter = gr.Dropdown(
                choices=ALL_RACES, multiselect=True,
                label="Race / Ethnicity (multi-select)", value=[],
            )
            cause_filter = gr.Dropdown(
                choices=ALL_CAUSES, multiselect=True,
                label="Cause of Death (multi-select)", value=[],
            )
            armed_filter = gr.Dropdown(
                choices=ALL_ARMED, multiselect=True,
                label="Armed Status (multi-select)", value=[],
            )
            gender_filter = gr.Dropdown(
                choices=ALL_GENDERS, multiselect=True,
                label="Gender (multi-select)", value=[],
            )

            gr.HTML("<div class='filter-section-title'>📊 Numerical Sliders</div>")
            age_min_slider = gr.Slider(
                minimum=MIN_AGE, maximum=MAX_AGE, value=MIN_AGE,
                step=1, label=f"Min Age ({int(MIN_AGE)}–{int(MAX_AGE)})",
            )
            age_max_slider = gr.Slider(
                minimum=MIN_AGE, maximum=MAX_AGE, value=MAX_AGE,
                step=1, label=f"Max Age ({int(MIN_AGE)}–{int(MAX_AGE)})",
            )
            pov_min_slider = gr.Slider(
                minimum=MIN_POV, maximum=MAX_POV, value=MIN_POV,
                step=0.1, label=f"Min Poverty Rate ({MIN_POV:.1f}–{MAX_POV:.1f}%)",
            )
            pov_max_slider = gr.Slider(
                minimum=MIN_POV, maximum=MAX_POV, value=MAX_POV,
                step=0.1, label=f"Max Poverty Rate ({MIN_POV:.1f}–{MAX_POV:.1f}%)",
            )

            gr.HTML("<div class='filter-section-title'>⚙️ Actions</div>")
            with gr.Row(elem_classes="reset-btn"):
                reset_btn = gr.Button("🔄 Reset All Filters", variant="stop")
            with gr.Row(elem_classes="export-btn"):
                export_btn = gr.Button("📥 Export Filtered CSV", variant="primary")
            export_file = gr.File(label="Download", visible=True)

        # ── Main Content ──────────────────────────────────────────────────────
        with gr.Column(elem_classes="main-col", scale=1):

            # KPI Row
            kpi_html = gr.HTML(build_kpi_row(get_summary(df)))

            with gr.Tabs(elem_classes="tab-nav"):

                # Tab 1 — Overview
                with gr.Tab("📊 Overview"):
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Bar Chart — Top 15 States</div>")
                            bar_out = gr.Plot()
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Pie Chart — Race / Ethnicity</div>")
                            pie_out = gr.Plot()
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Line Chart — Monthly Trend</div>")
                            line_out = gr.Plot()
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Count Plot — Cause of Death</div>")
                            count_out = gr.Plot()

                # Tab 2 — Demographics
                with gr.Tab("👥 Demographics"):
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Histogram — Age Distribution</div>")
                            hist_out = gr.Plot()
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Box Plot — Age by Race/Ethnicity</div>")
                            box_out = gr.Plot()
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Violin Plot — Age by Cause</div>")
                            violin_out = gr.Plot()

                # Tab 3 — Economic Analysis
                with gr.Tab("💰 Economic"):
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Scatter Plot — Income vs Poverty Rate</div>")
                            scatter_out = gr.Plot()
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Bubble Chart — Income vs Poverty (size=college)</div>")
                            bubble_out = gr.Plot()

                # Tab 4 — Trends
                with gr.Tab("📈 Trends"):
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Area Chart — Monthly Incidents by Race</div>")
                            area_out = gr.Plot()

                # Tab 5 — Correlations
                with gr.Tab("🔥 Heatmap"):
                    with gr.Row():
                        with gr.Column(elem_classes="chart-card"):
                            gr.HTML("<div class='title'>Heatmap — Feature Correlation Matrix</div>")
                            heat_out = gr.Plot()

                # Tab 6 — Data Table
                with gr.Tab("📋 Data Table"):
                    data_table = gr.DataFrame(
                        value=df[[c for c in [
                            "name", "age", "gender", "raceethnicity", "cause",
                            "armed", "city", "state", "month", "year", "pov", "p_income",
                        ] if c in df.columns]].head(200),
                        label="Filtered Records (max 200 shown)",
                        elem_classes="data-table",
                        wrap=True,
                    )

                # Tab 7 — Data Cleaning Report
                with gr.Tab("🧹 Cleaning Report"):
                    gr.Textbox(
                        value=cleaning_report,
                        label="Data Cleaning & Preprocessing Report",
                        lines=28,
                        interactive=False,
                        elem_classes="clean-report",
                    )

    # ── All filter inputs list ────────────────────────────────────────────────
    all_inputs = [
        state_filter, race_filter, cause_filter, armed_filter, gender_filter,
        age_min_slider, age_max_slider,
        pov_min_slider, pov_max_slider,
        search_input,
    ]

    all_outputs = [
        kpi_html,
        pie_out, hist_out, line_out, bar_out,
        scatter_out, box_out, heat_out, area_out, count_out,
        violin_out, bubble_out,
        data_table,
    ]

    # ── Wire up filters (any change triggers full refresh) ────────────────────
    for inp in all_inputs:
        inp.change(fn=update_dashboard, inputs=all_inputs, outputs=all_outputs)

    # ── Reset button ──────────────────────────────────────────────────────────
    reset_btn.click(
        fn=reset_filters,
        inputs=[],
        outputs=[
            state_filter, race_filter, cause_filter, armed_filter, gender_filter,
            age_min_slider, age_max_slider,
            pov_min_slider, pov_max_slider,
            search_input,
        ],
    )

    # ── Export button ─────────────────────────────────────────────────────────
    export_btn.click(
        fn=export_data,
        inputs=all_inputs,
        outputs=[export_file],
    )

    # ── Initial load ──────────────────────────────────────────────────────────
    demo.load(
        fn=update_dashboard,
        inputs=all_inputs,
        outputs=all_outputs,
    )

if __name__ == "__main__":
    demo.launch(server_name="0.0.0.0", server_port=7860, share=False)
