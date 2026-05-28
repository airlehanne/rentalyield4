import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Sydney Rental Yield Predictor", layout="wide")

st.title("Sydney Rental Yield Predictor")
st.write("Historical rental yield from 2011–2020, with predictive projections from 2021–2031.")

df = pd.read_csv("panel.csv")

df["Rental_Yield_Pct"] = (
    df["Median_Rent_Weekly"] * 52 / df["Median_Property_Value"]
) * 100

future_years = list(range(2021, 2032))
prediction_rows = []

for sa2_name in df["SA2_NAME"].dropna().unique():
    suburb_data = df[df["SA2_NAME"] == sa2_name].sort_values("Year")

    train_data = suburb_data[suburb_data["Year"] <= 2020]

    if len(train_data) >= 2:
        x = train_data["Year"].values
        y = train_data["Rental_Yield_Pct"].values

        slope, intercept = np.polyfit(x, y, 1)

        latest_row = suburb_data.iloc[-1].copy()

        for year in future_years:
            new_row = latest_row.copy()
            new_row["Year"] = year
            new_row["Rental_Yield_Pct"] = slope * year + intercept
            new_row["Data_Type"] = "Predicted"
            prediction_rows.append(new_row)

historical_df = df[df["Year"] <= 2020].copy()
historical_df["Data_Type"] = "Historical"

prediction_df = pd.DataFrame(prediction_rows)

app_df = pd.concat([historical_df, prediction_df], ignore_index=True)

st.sidebar.header("Filters")

year = st.sidebar.selectbox(
    "Select year",
    list(range(2011, 2032))
)

filtered = app_df[app_df["Year"] == year]

sa2_name = st.sidebar.selectbox(
    "Select SA2 name",
    sorted(app_df["SA2_NAME"].dropna().unique())
)

selected = filtered[filtered["SA2_NAME"] == sa2_name]

st.header(sa2_name)

if not selected.empty:
    row = selected.iloc[0]

    col1, col2, col3 = st.columns(3)

    col1.metric("Rental Yield", f"{row['Rental_Yield_Pct']:.2f}%")
    col2.metric("Median Property Value", f"${row['Median_Property_Value']:,.0f}")
    col3.metric("Weekly Rent", f"${row['Median_Rent_Weekly']:,.0f}")

    if row["Data_Type"] == "Predicted":
        st.warning("This is a predicted value based on the historical 2011–2020 trend.")
else:
    st.warning("No data available for this selection.")

st.subheader("Rental Yield Trend: 2011–2031")

trend = app_df[app_df["SA2_NAME"] == sa2_name].sort_values("Year")

fig_trend = px.line(
    trend,
    x="Year",
    y="Rental_Yield_Pct",
    markers=True,
    color="Data_Type",
    labels={
        "Rental_Yield_Pct": "Rental Yield (%)",
        "Year": "Year"
    }
)

st.plotly_chart(fig_trend, use_container_width=True)

st.subheader(f"Top 10 Rental Yield SA2s in {year}")

top10 = filtered.sort_values("Rental_Yield_Pct", ascending=False).head(10)

fig = px.bar(
    top10,
    x="Rental_Yield_Pct",
    y="SA2_NAME",
    orientation="h",
    labels={
        "Rental_Yield_Pct": "Rental Yield (%)",
        "SA2_NAME": "SA2 Name"
    }
)

fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, use_container_width=True)

st.subheader("Property Value vs Rental Yield")

scatter = px.scatter(
    filtered,
    x="Median_Property_Value",
    y="Rental_Yield_Pct",
    hover_name="SA2_NAME",
    color="Data_Type",
    labels={
        "Median_Property_Value": "Median Property Value ($)",
        "Rental_Yield_Pct": "Rental Yield (%)"
    }
)

st.plotly_chart(scatter, use_container_width=True)

st.subheader("Selected SA2 Data")
st.dataframe(selected)