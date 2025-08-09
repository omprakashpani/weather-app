import requests
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk, ImageDraw
from io import BytesIO
from datetime import datetime
import math
import random

API_KEY = "92d84f457f9500b619485ca2995aa3a2" 
IP_API_URL = "https://ipapi.co/json/"
WEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"

def detect_location():
    
    try:
        loc = requests.get(IP_API_URL, timeout=5).json()
        return loc.get("city"), loc.get("country_name")
    except Exception:
        return None, None

def get_weather(city):
    
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        res = requests.get(WEATHER_URL, params=params, timeout=5).json()
        if res.get("cod") != 200:
            return None, res.get("message", "Unknown error")
        return res, None
    except Exception as e:
        return None, str(e)

def draw_background(is_day):
    
    bg = Image.new("RGB", (350, 400), "#87CEEB" if is_day else "#0B0B45")
    if not is_day:
        draw = ImageDraw.Draw(bg)
        for _ in range(70):
            x = random.randint(0, 350)
            y = random.randint(0, 400)
            r = random.randint(1, 2)
            draw.ellipse((x, y, x+r, y+r), fill="white")
    return ImageTk.PhotoImage(bg)

def show_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Input Required", "Please enter a city name.")
        return

    data, error = get_weather(city)
    if error:
        messagebox.showerror("Error", f"Could not fetch weather: {error}")
        return

    weather = data["weather"][0]["description"].title()
    temp = data["main"]["temp"]
    feels = data["main"]["feels_like"]
    sunrise = data["sys"]["sunrise"]
    sunset = data["sys"]["sunset"]
    current_time = data["dt"]
    is_day = sunrise <= current_time <= sunset

    bg_img = draw_background(is_day)
    background_label.config(image=bg_img)
    background_label.image = bg_img

    icon_code = data["weather"][0]["icon"]
    icon_url = f"http://openweathermap.org/img/wn/{icon_code}@4x.png"
    icon_data = requests.get(icon_url).content
    img = Image.open(BytesIO(icon_data))
    tk_img = ImageTk.PhotoImage(img)
    icon_label.config(image=tk_img)
    icon_label.image = tk_img

    result_label.config(
        text=f"{weather}\n🌡 {temp}°C (Feels like {feels}°C)",
        bg="#87CEEB" if is_day else "#0B0B45",
        fg="black" if is_day else "white"
    )

root = tk.Tk()
root.title("Weather App")
root.geometry("350x400")
root.resizable(False, False)

background_label = tk.Label(root)
background_label.place(x=0, y=0, relwidth=1, relheight=1)

tk.Label(root, text="Weather App", font=("Arial", 18, "bold")).pack(pady=5)

auto_city, auto_country = detect_location()
detected_label = tk.Label(root, text="", font=("Arial", 10))
detected_label.pack()

if auto_city:
    detected_label.config(text=f"Detected: {auto_city}, {auto_country}")
else:
    detected_label.config(text="Location not detected.")

city_entry = tk.Entry(root, width=25, font=("Arial", 12))
city_entry.pack(pady=5)
if auto_city:
    city_entry.insert(0, auto_city)

tk.Button(root, text="Get Weather", font=("Arial", 10, "bold"), command=show_weather).pack(pady=5)

icon_label = tk.Label(root, bg="white")
icon_label.pack(pady=5)

result_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
result_label.pack(pady=10)

root.mainloop()
