import os
import json
import re
from datetime import datetime
import requests
from flask import Flask, render_template, request, jsonify, session
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "super-secret-weather-advisor-key-1337")

# WMO Weather Interpretation Codes (WMO code -> Description, Emoji)
WMO_WEATHER_CODES = {
    0: ("Clear sky", "☀️"),
    1: ("Mainly clear", "🌤️"),
    2: ("Partly cloudy", "⛅"),
    3: ("Overcast", "☁️"),
    45: ("Fog", "🌫️"),
    48: ("Depositing rime fog", "🌫️"),
    51: ("Light drizzle", "🌦️"),
    53: ("Moderate drizzle", "🌦️"),
    55: ("Dense drizzle", "🌦️"),
    56: ("Light freezing drizzle", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️"),
    61: ("Slight rain", "🌧️"),
    63: ("Moderate rain", "🌧️"),
    65: ("Heavy rain", "🌧️"),
    66: ("Light freezing rain", "🌧️"),
    67: ("Heavy freezing rain", "🌧️"),
    71: ("Slight snow fall", "❄️"),
    73: ("Moderate snow fall", "❄️"),
    75: ("Heavy snow fall", "❄️"),
    77: ("Snow grains", "❄️"),
    80: ("Slight rain showers", "🌦️"),
    81: ("Moderate rain showers", "🌦️"),
    82: ("Violent rain showers", "⛈️"),
    85: ("Slight snow showers", "🌨️"),
    86: ("Heavy snow showers", "🌨️"),
    95: ("Thunderstorm", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️"),
}

def get_coordinates(city_name):
    """
    Translates a city name into geographical coordinates using Open-Meteo Geocoding API.
    """
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        if "results" in data and len(data["results"]) > 0:
            result = data["results"][0]
            return {
                "lat": result["latitude"],
                "lon": result["longitude"],
                "name": result["name"],
                "country": result.get("country", ""),
                "admin1": result.get("admin1", ""),  # e.g., state, province
            }
    except Exception as e:
        app.logger.error(f"Geocoding API error: {str(e)}")
    return None

def get_weather_forecast(lat, lon):
    """
    Retrieves weather forecast for coordinates and returns formatted 6-day weather.
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=weathercode,temperature_2m_max,temperature_2m_min,precipitation_sum,windspeed_10m_max&timezone=auto"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        daily = data.get("daily", {})
        times = daily.get("time", [])[:6]
        weathercodes = daily.get("weathercode", [])[:6]
        temp_maxs = daily.get("temperature_2m_max", [])[:6]
        temp_mins = daily.get("temperature_2m_min", [])[:6]
        precipitation = daily.get("precipitation_sum", [])[:6]
        windspeeds = daily.get("windspeed_10m_max", [])[:6]
        
        forecast = []
        for i in range(len(times)):
            dt = datetime.strptime(times[i], "%Y-%m-%d")
            day_name = dt.strftime("%A")
            
            code = weathercodes[i]
            desc, emoji = WMO_WEATHER_CODES.get(code, ("Unknown Weather", "❓"))
            
            forecast.append({
                "date": times[i],
                "day_name": day_name,
                "weather_code": code,
                "description": desc,
                "emoji": emoji,
                "temp_max": temp_maxs[i],
                "temp_min": temp_mins[i],
                "precipitation": precipitation[i],
                "windspeed": windspeeds[i]
            })
        return forecast
    except Exception as e:
        app.logger.error(f"Weather API error: {str(e)}")
    return None

@app.route("/")
def index():
    # Return index.html. API key might be saved in session.
    api_key_set = bool(os.environ.get("OPENAI_API_KEY") or session.get("openai_api_key"))
    return render_template("index.html", api_key_set=api_key_set)

@app.route("/set_api_key", methods=["POST"])
def set_api_key():
    data = request.json or {}
    key = data.get("api_key", "").strip()
    if key:
        session["openai_api_key"] = key
        return jsonify({"success": True, "message": "API key saved successfully in session."})
    return jsonify({"success": False, "message": "API key cannot be empty."}), 400

@app.route("/clear_api_key", methods=["POST"])
def clear_api_key():
    session.pop("openai_api_key", None)
    return jsonify({"success": True, "message": "API key cleared from session."})

@app.route("/weather", methods=["GET"])
def weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "City parameter is required."}), 400
    
    geo = get_coordinates(city)
    if not geo:
        return jsonify({"error": f"Could not find coordinates for city: '{city}'."}), 404
        
    forecast = get_weather_forecast(geo["lat"], geo["lon"])
    if not forecast:
        return jsonify({"error": "Failed to fetch weather forecast data."}), 500
        
    return jsonify({
        "city_info": geo,
        "forecast": forecast
    })

@app.route("/recommendations", methods=["POST"])
def recommendations():
    data = request.json or {}
    city_name = data.get("city_name")
    forecast = data.get("forecast")
    
    if not city_name or not forecast:
        return jsonify({"error": "Missing city_name or forecast data."}), 400
        
    # Retrieve OpenAI API Key
    api_key = os.environ.get("OPENAI_API_KEY") or session.get("openai_api_key")
    if not api_key:
        return jsonify({"error": "OpenAI API Key is missing. Please set it in the settings panel or in the environment."}), 401

    try:
        # Import Lyzr-Automata classes inside route to prevent startup failure if dependencies aren't fully resolved
        from lyzr_automata.ai_models.openai import OpenAIModel
        from lyzr_automata import Agent, Task
        from lyzr_automata.pipelines.linear_sync_pipeline import LinearSyncPipeline
        
        # 1. Setup the Lyzr AI Model (OpenAI wrapper)
        openai_model = OpenAIModel(
            api_key=api_key,
            parameters={
                "model": "gpt-4o-mini",
                "temperature": 0.5,
                "max_tokens": 1500,
            }
        )
        
        # 2. Define the Lyzr AI Agent
        weather_advisor = Agent(
            role="Expert Fashion & Activity Consultant",
            prompt_persona="You are a warm, stylish, and highly practical personal stylist and lifestyle coordinator. You specialize in analyzing weather forecasts to suggest perfect color-coordinated, weather-appropriate outfits and suggest outdoor/indoor activities for each day of the forecast."
        )
        
        # Format the forecast nicely for the prompt
        forecast_summary = []
        for f in forecast:
            forecast_summary.append(
                f"- {f['day_name']} ({f['date']}): {f['description']} {f['emoji']}, Temp: {f['temp_min']}°C to {f['temp_max']}°C, Precip: {f['precipitation']}mm, Wind: {f['windspeed']}km/h"
            )
        forecast_text = "\n".join(forecast_summary)
        
        # 3. Define the Lyzr AI Task
        task_instruction = f"""
        Analyze this 6-day weather forecast for the city of {city_name} and generate custom clothing and activity suggestions for each of the 6 days.
        
        Forecast Data:
        {forecast_text}
        
        For each day, you must provide:
        - date: The date (matching the forecast data)
        - day_name: The day name (matching the forecast data)
        - summary: A brief 1-sentence weather summary
        - clothing: 2-3 bullet points suggesting specific clothing items, colors, layers, and shoes
        - essentials: 1-2 bullet points recommending handy items to carry (e.g. sunglasses, umbrella, water bottle, extra layers)
        - activities: 2 bullet points describing suitable activities for this weather (e.g. perfect for running in the park, recommend staying indoors reading, visit a museum)
        
        Your response MUST be valid JSON and fit the following structure:
        [
          {{
            "date": "YYYY-MM-DD",
            "day_name": "Monday",
            "summary": "...",
            "clothing": ["Suggest item 1", "Suggest item 2"],
            "essentials": ["Essential item 1"],
            "activities": ["Activity 1", "Activity 2"]
          }},
          ... (and so on for all 6 days)
        ]
        
        Respond only with the raw JSON array. Do not include markdown code block formatting (such as ```json ... ```).
        """
        
        recommendation_task = Task(
            name="Generate Clothing & Activity Suggestions",
            instructions=task_instruction,
            agent=weather_advisor,
            model=openai_model
        )
        
        # 4. Execute the pipeline
        pipeline = LinearSyncPipeline(
            name="Weather Recommendations Pipeline",
            tasks=[recommendation_task]
        )
        pipeline_output = pipeline.run()
        
        # Extract the output
        raw_output = pipeline_output[0]['task_output']
        
        # Remove markdown JSON wrappers if the model still generated them
        clean_output = raw_output.strip()
        if clean_output.startswith("```"):
            clean_output = re.sub(r"^```(json)?\s*", "", clean_output)
            clean_output = re.sub(r"\s*```$", "", clean_output)
            
        recommendations_json = json.loads(clean_output.strip())
        return jsonify({"recommendations": recommendations_json})
        
    except json.JSONDecodeError as je:
        app.logger.error(f"JSON Decode Error from Lyzr AI: {str(je)} | Output: {raw_output}")
        return jsonify({"error": "Failed to parse AI output into JSON format. Please try again.", "raw_output": raw_output}), 500
    except Exception as e:
        app.logger.error(f"Lyzr Agent error: {str(e)}")
        return jsonify({"error": f"Error running Lyzr AI Advisor: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
