import streamlit as st
import pandas as pd
import numpy as np
import random
import folium
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder
from streamlit_folium import st_folium

st.set_page_config(page_title="AI Waste Smart City System", layout="wide")

st.title("♻ AI Smart City Waste Intelligence System")

# ---------------------------------------------------
# TRAINING DATA
# ---------------------------------------------------

data = {
    "Area":[
        "Market","Market","BusStation","BusStation",
        "College","College","Residential","Residential"
    ],
    "Population":[5000,5500,4000,4500,3000,3400,2000,2500],
    "Temperature":[30,34,29,33,28,31,27,30],
    "Event":[1,0,1,0,0,0,0,0],
    "WasteKG":[420,350,300,240,180,160,100,140]
}

df = pd.DataFrame(data)

encoder = LabelEncoder()
df["AreaCode"] = encoder.fit_transform(df["Area"])

X = df[["AreaCode","Population","Temperature","Event"]]
y = df["WasteKG"]

model = RandomForestRegressor(n_estimators=200, random_state=42)
model.fit(X, y)

# ---------------------------------------------------
# WASTE VALUE SYSTEM
# ---------------------------------------------------

waste_map = {
    "Market":"Plastic",
    "BusStation":"Paper",
    "College":"Plastic",
    "Residential":"Organic"
}

value_map = {
    "Plastic":20,
    "Paper":8,
    "Organic":0
}

# ---------------------------------------------------
# LIVE SIMULATION DATA
# ---------------------------------------------------

def generate_data():

    city = pd.DataFrame({
        "Area":["Market","BusStation","College","Residential"],
        "Population":[
            random.randint(5000,6500),
            random.randint(4000,5200),
            random.randint(3000,4000),
            random.randint(2000,3000)
        ],
        "Temperature":[
            random.randint(30,38),
            random.randint(29,36),
            random.randint(28,34),
            random.randint(27,33)
        ],
        "Event":[random.choice([0,1]),random.choice([0,1]),0,0],
        "lat":[16.5062,16.5075,16.5088,16.5050],
        "lon":[80.6480,80.6495,80.6470,80.6460]
    })

    city["AreaCode"] = encoder.transform(city["Area"])

    city["PredictedWaste"] = model.predict(
        city[["AreaCode","Population","Temperature","Event"]]
    )

    city["WasteType"] = city["Area"].map(waste_map)
    city["ValuePerKG"] = city["WasteType"].map(value_map)

    city["EconomicValue"] = city["PredictedWaste"] * city["ValuePerKG"]

    city["RiskScore"] = (
        city["PredictedWaste"] * 0.7 +
        city["EconomicValue"] * 0.3 / 100
    )

    return city.sort_values("RiskScore", ascending=False)

city = generate_data()

# ---------------------------------------------------
# USER INPUT
# ---------------------------------------------------

st.sidebar.header("Control Panel")

area = st.sidebar.selectbox("Select Area", city["Area"])
row = city[city["Area"] == area].iloc[0]

# ---------------------------------------------------
# METRICS
# ---------------------------------------------------

col1, col2, col3 = st.columns(3)

col1.metric("Waste KG", round(row["PredictedWaste"],2))
col2.metric("Waste Type", row["WasteType"])
col3.metric("Value ₹", round(row["EconomicValue"],2))

# ---------------------------------------------------
# AI DECISION
# ---------------------------------------------------

st.subheader("🧠 AI Decision Engine")

if row["RiskScore"] > 350:
    st.error("CRITICAL HOTSPOT")
elif row["RiskScore"] > 250:
    st.warning("HIGH PRIORITY AREA")
else:
    st.success("NORMAL AREA")

reasons = []

if row["PredictedWaste"] > 300:
    reasons.append("High waste generation detected")

if row["EconomicValue"] > 5000:
    reasons.append("High recyclable value")

if row["Event"] == 1:
    reasons.append("Event increases waste load")

for r in reasons:
    st.write("✔", r)

# ---------------------------------------------------
# HEATMAP
# ---------------------------------------------------

st.subheader("🌍 City Heatmap")

m = folium.Map(location=[16.5062,80.6480], zoom_start=14)

for _,r in city.iterrows():

    if r["RiskScore"] > 350:
        color = "red"
    elif r["RiskScore"] > 250:
        color = "orange"
    else:
        color = "green"

    folium.CircleMarker(
        location=[r["lat"], r["lon"]],
        radius=18,
        popup=f"{r['Area']} Risk:{round(r['RiskScore'],2)}",
        color=color,
        fill=True
    ).add_to(m)

st_folium(m, width=800, height=500)

# ---------------------------------------------------
# SUMMARY
# ---------------------------------------------------

st.subheader("📊 City Summary")

st.write("Total Waste Value: ₹", round(city["EconomicValue"].sum(),2))
st.write("Top Priority Area:", city.iloc[0]["Area"])

st.success("AI system combines prediction + risk + economic value + heatmap")