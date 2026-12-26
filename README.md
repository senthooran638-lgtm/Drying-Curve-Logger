# Drying Curve Logger

ESP32-S3 reads moisture and temperature, sends them over MQTT,
and stores readings on the board when the connection is down.
A Python server saves data to SQLite; Streamlit shows batch graphs.

Run (two separate windows):
pip install paho-mqtt streamlit pandas
python server.py
python -m streamlit run dashboard.py

Status: Wokwi simulation only (potentiometers used as sensors).
