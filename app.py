import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------
# LOAD + CLEAN DATA
# ---------------------------------------------------

df = pd.read_csv("data/Consumer_Shopping_Trends_2026.csv")

df.columns = df.columns.str.strip()
df = df.dropna()
df = df.drop_duplicates()

# ---------------------------------------------------
# APP SETUP
# ---------------------------------------------------

app = Dash(__name__)
server = app.server

# ---------------------------------------------------
# MAIN FILTER CHART: SHOPPING PREFERENCE BY GENDER
# ---------------------------------------------------

shopping_pref_gender = (
    df.groupby(["shopping_preference", "gender"])
    .size()
    .reset_index(name="count")
)

main_fig = px.bar(
    shopping_pref_gender,
    x="shopping_preference",
    y="count",
    color="gender",
    barmode="group",
    title="Shopping Preference Distribution by Gender",
    text_auto=True
)

main_fig.update_layout(
    clickmode="event+select",
    template="plotly_white",
    xaxis_title="Shopping Preference",
    yaxis_title="Number of Consumers"
)

# ---------------------------------------------------
# LAYOUT
# ---------------------------------------------------

app.layout = html.Div(
    style={
        "fontFamily": "Arial",
        "padding": "20px",
        "backgroundColor": "#f5f7fa"
    },
    children=[

        html.H1(
            "Consumer Shopping Behavior Dashboard",
            style={"textAlign": "center", "color": "#1f3c56"}
        ),

        html.P(
            "Click a shopping preference in the first chart to update all linked visualizations.",
            style={"textAlign": "center", "fontSize": "17px"}
        ),

        html.Div(
            id="selected-filter",
            style={
                "textAlign": "center",
                "fontWeight": "bold",
                "marginBottom": "20px",
                "fontSize": "18px",
                "color": "#0b7285"
            }
        ),

        html.Div(
            style={
                "backgroundColor": "white",
                "padding": "15px",
                "marginBottom": "20px",
                "borderRadius": "10px"
            },
            children=[
                dcc.Graph(id="main-chart", figure=main_fig)
            ]
        ),

        html.Div(
            style={
                "display": "grid",
                "gridTemplateColumns": "1fr 1fr",
                "gap": "20px"
            },
            children=[

                html.Div(
                    dcc.Graph(id="digital-heatmap-chart"),
                    style={"backgroundColor": "white", "padding": "10px", "borderRadius": "10px"}
                ),

                html.Div(
                    dcc.Graph(id="radar-chart"),
                    style={"backgroundColor": "white", "padding": "10px", "borderRadius": "10px"}
                ),

                html.Div(
                    dcc.Graph(id="income-violin-chart"),
                    style={"backgroundColor": "white", "padding": "10px", "borderRadius": "10px"}
                ),

                html.Div(
                    dcc.Graph(id="gender-score-chart"),
                    style={"backgroundColor": "white", "padding": "10px", "borderRadius": "10px"}
                ),
            ]
        )
    ]
)

# ---------------------------------------------------
# CALLBACK: BRUSHING + LINKING
# ---------------------------------------------------

@app.callback(
    Output("digital-heatmap-chart", "figure"),
    Output("radar-chart", "figure"),
    Output("income-violin-chart", "figure"),
    Output("gender-score-chart", "figure"),
    Output("selected-filter", "children"),
    Input("main-chart", "clickData")
)
def update_dashboard(clickData):

    filtered_df = df.copy()
    selected_text = "Showing all shopping preferences"

    if clickData:
        selected_pref = clickData["points"][0]["x"]
        filtered_df = df[df["shopping_preference"] == selected_pref]
        selected_text = f"Selected shopping preference: {selected_pref}"

    sample_df = filtered_df.sample(
        n=min(2000, len(filtered_df)),
        random_state=42
    )

    # ---------------------------------------------------
    # 1. DIGITAL BEHAVIOUR HEATMAP
    # ---------------------------------------------------

    dig_cols = [
        "daily_internet_hours",
        "social_media_hours",
        "smartphone_usage_years",
        "tech_savvy_score",
        "online_payment_trust_score"
    ]

    dig_labels = [
        "Daily Internet Hours",
        "Social Media Hours",
        "Smartphone Usage Years",
        "Tech Savvy Score",
        "Online Payment Trust"
    ]

    dig_by_pref = (
        filtered_df
        .groupby("shopping_preference")[dig_cols]
        .mean()
        .reset_index()
    )

    digital_heatmap_fig = go.Figure(
        data=go.Heatmap(
            z=dig_by_pref[dig_cols].values,
            x=dig_labels,
            y=dig_by_pref["shopping_preference"],
            colorscale="Blues",
            text=dig_by_pref[dig_cols].round(2).values,
            texttemplate="%{text}",
            colorbar=dict(title="Average Value")
        )
    )

    digital_heatmap_fig.update_layout(
        title="Digital Behaviour Heatmap by Shopping Preference",
        template="plotly_white",
        xaxis_title="Digital Behaviour Variables",
        yaxis_title="Shopping Preference"
    )

    # ---------------------------------------------------
    # 2. SHOPPING PREFERENCE PERSONALITY RADAR
    # ---------------------------------------------------

    radar_cols = [
        "brand_loyalty_score",
        "tech_savvy_score",
        "impulse_buying_score",
        "discount_sensitivity",
        "environmental_awareness",
        "need_touch_feel_score",
        "free_return_importance"
    ]

    radar_labels = [
        "Brand Loyalty",
        "Tech Savvy",
        "Impulse Buying",
        "Discount Sensitivity",
        "Eco Awareness",
        "Need Touch/Feel",
        "Free Return Importance"
    ]

    radar_data = (
        filtered_df
        .groupby("shopping_preference")[radar_cols]
        .mean()
    )

    radar_norm = (radar_data - radar_data.min()) / (radar_data.max() - radar_data.min())
    radar_norm = radar_norm.fillna(0)

    radar_fig = go.Figure()

    for pref in radar_norm.index:
        values = radar_norm.loc[pref].tolist()
        values += values[:1]
        labels = radar_labels + [radar_labels[0]]

        radar_fig.add_trace(
            go.Scatterpolar(
                r=values,
                theta=labels,
                fill="toself",
                name=pref
            )
        )

    radar_fig.update_layout(
        title="Shopping Preference Personality Radar",
        template="plotly_white",
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 1]
            )
        ),
        showlegend=True
    )

    # ---------------------------------------------------
    # 3. MONTHLY INCOME DISTRIBUTION BY SHOPPING PREFERENCE
    # ---------------------------------------------------

    income_violin_fig = px.violin(
        filtered_df,
        x="shopping_preference",
        y="monthly_income",
        color="shopping_preference",
        box=True,
        points=False,
        title="Monthly Income Distribution by Shopping Preference"
    )

    income_violin_fig.update_layout(
        template="plotly_white",
        xaxis_title="Shopping Preference",
        yaxis_title="Monthly Income"
    )

    # ---------------------------------------------------
    # 4. NORMALIZED SCORES BY GENDER
    # ---------------------------------------------------

    gender_scores = (
        filtered_df
        .groupby("gender")
        .agg(
            Avg_Online_Spend=("avg_online_spend", "mean"),
            Avg_Store_Spend=("avg_store_spend", "mean"),
            Brand_Loyalty=("brand_loyalty_score", "mean"),
            Impulse_Buying=("impulse_buying_score", "mean"),
            Eco_Awareness=("environmental_awareness", "mean"),
            Tech_Savvy=("tech_savvy_score", "mean"),
            Discount_Sensitivity=("discount_sensitivity", "mean")
        )
        .round(2)
    )

    gender_norm = (gender_scores - gender_scores.min()) / (
        gender_scores.max() - gender_scores.min()
    )

    gender_norm = gender_norm.fillna(0)

    gender_score_fig = go.Figure()

    for gender in gender_norm.index:
        gender_score_fig.add_trace(
            go.Bar(
                x=[
                    "Avg Online Spend",
                    "Avg Store Spend",
                    "Brand Loyalty",
                    "Impulse Buying",
                    "Eco Awareness",
                    "Tech Savvy",
                    "Discount Sensitivity"
                ],
                y=gender_norm.loc[gender],
                name=gender
            )
        )

    gender_score_fig.update_layout(
        title="Normalized Consumer Scores by Gender",
        template="plotly_white",
        barmode="group",
        xaxis_title="Consumer Metrics",
        yaxis_title="Normalized Score (0–1)"
    )

    return (
        digital_heatmap_fig,
        radar_fig,
        income_violin_fig,
        gender_score_fig,
        selected_text
    )


# ---------------------------------------------------
# RUN APP
# ---------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True)