# Employee Engagement, Satisfaction & Burnout Diagnostic - Palo Alto Networks

| File | Purpose |
|---|---|
| `analytics.py` | Validation, KPI definitions (Engagement Index, Burnout Risk, WLB Index, Satisfaction Stability, Workload Stress), segment logic |
| `app.py` | Streamlit dashboard (4 modules, department/role/overtime/threshold/tenure filters) |
| `make_charts.py` | Regenerates the figures used in the paper |
| `build_docs.js` | Builds `Research_Paper.docx` and `Executive_Summary.docx` |
| `Palo_Alto_Networks.csv` | Dataset |

Run the dashboard:

    pip install -r requirements.txt
    streamlit run app.py
