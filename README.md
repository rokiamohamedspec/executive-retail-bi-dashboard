# Executive Retail BI Dashboard

An interactive Business Intelligence dashboard built with Python, Streamlit, Pandas and Plotly.

## Features
- Sidebar filters for date, country, product and minimum revenue
- Five KPI cards
- Interactive monthly trend, country comparison, product relationship and order distribution charts
- Automated insight callout
- Filtered CSV download and empty-state handling

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Push this repository to GitHub.
2. Open https://share.streamlit.io/
3. Sign in with GitHub and choose this repository.
4. Set the main file path to `app.py` and deploy.

## Data note
The app attempts to load the UCI Online Retail workbook when internet access is available. If that fails, it uses `data/retail_sample.csv`, a small synthetic demonstration dataset included with this project. The dashboard caption identifies which source is active. Replace the demo file with a cleaned real dataset before presenting final analytical findings.
