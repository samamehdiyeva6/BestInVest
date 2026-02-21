import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel('gemini-1.5-flash')

def analyze_startup_pitch(description):
    prompt = f"Aşağıdakı startap təsvirini bir investor kimi analiz et və 1-10 arası innovasiya balı ver: {description}"
    response = model.generate_content(prompt)
    return response.text

def check_for_duplicates(new_description, existing_descriptions):
    prompt = f"Yeni startap təsviri: {new_description}. Mövcud startaplar: {existing_descriptions}. Bu yeni startap dublikatdırmı? Faizlə cavab ver."
    response = model.generate_content(prompt)
    return response.text