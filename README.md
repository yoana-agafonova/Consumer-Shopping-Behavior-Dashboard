# Consumer Shopping Behavior Dashboard

An interactive data dashboard built with Python Dash and Plotly, analyzing consumer shopping behavior and digital purchasing trends. Created as part of the Data Visualization, Presentation and Real-Time Integration of Digital Products course at IMC Krems.



# Dataset

**Source:**  
https://www.kaggle.com/datasets/minahilfatima12328/consumer-shopping-trends-analysis



# Dashboard

The dashboard is designed for business analysts and marketing managers who want to better understand customer shopping patterns and digital consumer behavior.

The dashboard includes interactive filtering and multiple visualizations:

1. **Shopping Preference Distribution by Gender**  
   Shows how shopping preferences differ across genders.

2. **Digital Behaviour Heatmap**  
   Compares digital activity metrics across shopping preference groups.

3. **Shopping Preference Personality Radar**  
   Visualizes normalized behavioral characteristics of different shopping preference types.

4. **Monthly Income Distribution by Shopping Preference (Violin Plot)**  
   Compares income distributions between shopping preference groups.

5. **Normalized Consumer Scores by Gender**  
   Compares normalized consumer behavior metrics between genders.



# Project Structure

```text
├── app.py
├── README.md
└── data/
    └── shopping_trends.csv
```


# Setup

Install the required libraries:

```bash
pip install dash plotly pandas
```

Run the dashboard locally:

```bash
python app.py
```

Then open http://127.0.0.1:8050 in your browser.


# Tech Stack

- Python
- Dash
- Plotly
- Pandas
