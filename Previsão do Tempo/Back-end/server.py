import os
from flask import Flask, request, jsonify
import requests
import sqlite3
from urllib.parse import quote_plus

app = Flask(__name__)

API_KEY = os.environ.get("OPENWEATHER_API_KEY", "").strip()

@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type,Authorization"
    response.headers["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS"
    return response

# ------------------------
# CRIAR BANCO
# ------------------------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        city TEXT,
        temp REAL,
        description TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ------------------------
# ROTA: BUSCAR CLIMA
# ------------------------
@app.route("/weather")
def get_weather():
    city = request.args.get("city")

    if not city:
        return jsonify({"error": "Cidade não informada"})

    # Se houver chave da OpenWeather, usar API antiga
    if API_KEY:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={quote_plus(city)}&appid={API_KEY}&units=metric&lang=pt_br"

        response = requests.get(url)
        data = response.json()

        if response.status_code != 200:
            return jsonify({"error": data.get("message", "Erro ao buscar clima")}), response.status_code

        result = {
            "city": data["name"],
            "temp": data["main"]["temp"],
            "description": data["weather"][0]["description"]
        }
    else:
        # Fallback: usar Nominatim para geocoding (sem chave) + Open-Meteo (sem chave)
        nominatim_url = f"https://nominatim.openstreetmap.org/search?format=json&q={quote_plus(city)}"
        headers = {"User-Agent": "previsao-do-tempo-app/1.0 (+https://example.com)"}
        geo_resp = requests.get(nominatim_url, headers=headers)
        try:
            geo_data = geo_resp.json()
        except Exception:
            return jsonify({"error": "Erro no serviço de geocodificação."}), 502

        if not geo_data:
            return jsonify({"error": "Cidade não encontrada (geocoding)."}), 404

        lat = geo_data[0].get("lat")
        lon = geo_data[0].get("lon")
        display_name = geo_data[0].get("display_name", city)

        om_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&temperature_unit=celsius&timezone=auto"
        om_resp = requests.get(om_url)
        try:
            om_data = om_resp.json()
        except Exception:
            return jsonify({"error": "Erro no serviço de clima (Open-Meteo)."}), 502

        if "current_weather" not in om_data:
            return jsonify({"error": "Dados de clima indisponíveis."}), 502

        temp = om_data["current_weather"].get("temperature")
        code = om_data["current_weather"].get("weathercode")

        # Mapa simples de weathercode para descrição (resumo)
        weather_codes = {
            0: "Céu limpo",
            1: "Principalmente limpo",
            2: "Parcialmente nublado",
            3: "Nublado",
            45: "Neblina",
            48: "Névoa com depósitos de gelo",
            51: "Garoa leve",
            53: "Garoa moderada",
            55: "Garoa densa",
            61: "Chuva fraca",
            63: "Chuva moderada",
            65: "Chuva forte",
            71: "Neve fraca",
            73: "Neve moderada",
            75: "Neve forte",
            80: "Aguaceiros fracos",
            81: "Aguaceiros",
            82: "Aguaceiros intensos",
            95: "Tempestade com trovoadas",
        }

        description = weather_codes.get(code, "Desconhecido")

        result = {
            "city": display_name,
            "temp": temp,
            "description": description
        }

    # ------------------------
    # SALVAR NO BANCO
    # ------------------------
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO history (city, temp, description) VALUES (?, ?, ?)",
        (result["city"], result["temp"], result["description"])
    )

    conn.commit()
    conn.close()

    return jsonify(result)

# ------------------------
# ROTA: HISTÓRICO
# ------------------------
@app.route("/history")
def get_history():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM history")
    rows = cursor.fetchall()

    conn.close()

    history = [
        {
            "id": r[0],
            "city": r[1],
            "temp": r[2],
            "description": r[3]
        }
        for r in rows
    ]

    return jsonify(history)

app.run(debug=True)