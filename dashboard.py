import sqlite3
import pandas as pd
import streamlit as st

st.title("Drying Curve Logger")

@st.fragment(run_every=5)
def show():
    db = sqlite3.connect("drying.db")
    df = pd.read_sql("SELECT * FROM log", db)
    db.close()
    x = df["data"].str.extract(
        r"^(\d\d-\d\d \d\d:\d\d:\d\d) batch=(\d+) moisture=([\d.]+) temp=([\d.]+)")
    x.columns = ["t", "batch", "moisture", "temp"]
    got = pd.to_datetime(df["received"])
    t = pd.to_datetime(got.dt.year.astype(str) + "-" + x["t"],
                       format="%Y-%d-%m %H:%M:%S", errors="coerce")
    x["t"] = t.mask(t > got + pd.Timedelta(days=1), t - pd.DateOffset(years=1))
    x = x.dropna().drop_duplicates().sort_values("t")
    if x.empty:
        st.write("No data received yet")
        return
    x = x.astype({"batch": int, "moisture": float, "temp": float})
    b = st.selectbox("Batch", sorted(x["batch"].unique(), reverse=True))
    d = x[x["batch"] == b].copy()
    d["minutes"] = (d["t"] - d["t"].min()).dt.total_seconds() / 60
    st.metric("Moisture (%)", d["moisture"].iloc[-1])
    st.metric("Temperature (C)", d["temp"].iloc[-1])
    st.subheader("Moisture and Temperature vs Time")
    st.line_chart(d, x="minutes", y=["moisture", "temp"])
    st.subheader("Moisture vs Temperature")
    st.vega_lite_chart(d, {
        "mark": {"type": "line", "point": True},
        "encoding": {
            "x": {"field": "temp", "type": "quantitative"},
            "y": {"field": "moisture", "type": "quantitative"},
            "order": {"field": "minutes"}
        }
    })

show()