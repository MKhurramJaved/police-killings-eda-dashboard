# Police Killings Dashboard

A fully functional, professional-grade **Gradio** data visualization dashboard
built on the *police_killings.csv* dataset for the Exploratory Data Analysis course.

---

## Project Structure

```
dashboard_project/
├── data/
│   └── police_killings.csv          ← exact file name as required
├── notebooks/
│   └── analysis.ipynb               ← Exploratory Data Analysis
├── app.py                           ← Main Gradio dashboard
├── charts.py                        ← All chart / visualization functions
├── filters.py                       ← Data loading, cleaning & filter logic
├── requirements.txt                 ← Python dependencies
└── README.md                        ← This file
```

---

## Setup & Installation

### 1. Clone / unzip the project

```bash
unzip dashboard_project.zip
cd dashboard_project
```

### 2. (Optional) Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the dashboard

```bash
python app.py
```

Then open your browser at **http://localhost:7860**

---

## Features

### Charts Implemented (all 10 required + 1 bonus)

| # | Chart Type   | Description |
|---|--------------|-------------|
| 1 | Pie Chart    | Race / Ethnicity proportional distribution |
| 2 | Histogram    | Age distribution with KDE curve |
| 3 | Line Chart   | Monthly incident trend |
| 4 | Bar Chart    | Top 15 states by incident count |
| 5 | Scatter Plot | Personal income vs poverty rate by race |
| 6 | Box Plot     | Age spread by race/ethnicity |
| 7 | Heatmap      | Feature correlation matrix |
| 8 | Area Chart   | Monthly stacked incidents by race |
| 9 | Count Plot   | Cause of death frequency |
| 10| Violin Plot  | Age distribution by cause of death |
| ★ | Bubble Chart | Income vs poverty (size = college rate) — Bonus |

### Dashboard Filters (all required)

- **Search / Text Filter** — keyword search across all columns
- **Category Filters** — State, Race/Ethnicity, Cause of Death, Armed Status, Gender (all multi-select dropdowns)
- **Numerical Range Sliders** — Age range and Poverty rate range
- **Reset Filters** — one-click reset to defaults
- **Export** — download filtered data as CSV

All filters are **dynamically linked** — every chart updates simultaneously when any filter changes.

### KPI Summary Cards

- Total Records · States Covered · Average Age · Gunshot % · Unarmed % · Avg Poverty Rate

---

## Dataset Insights

- **466 records** across **47 states** (Jan–Jun 2015)
- **Gunshot** is the cause of death in ~88% of incidents
- **~22%** of victims were unarmed at the time of the incident
- **California (74)**, **Texas (46)**, and **Florida (29)** have the highest incident counts
- Strong negative correlation between college education rate and poverty rate in affected areas
- Age distribution is right-skewed; most victims are between 20–45 years old

---

## Instructor

**Ali Hassan Sherazi** — Exploratory Data Analysis  
Submission Date: 05-June-2026
