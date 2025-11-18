import requests
import json

# N8N Webhook Test URL
WEBHOOK_URL = "https://n8n-railway-production-a164.up.railway.app/webhook/23567fb8-c4aa-46b4-b6d3-ee1c4fa626c2"

# N8N'e göndereceğimiz örnek analiz verileri
payload = {
    "analysis_area": "front",
    "predicted_class": 2,
    "confidence": 0.87,
    "user_id": "user_12345"
}

# JSON olarak gönderiyoruz
headers = {
    "Content-Type": "application/json"
}

try:
    print("Gönderilen veri:")
    print(json.dumps(payload, indent=4))

    response = requests.post(WEBHOOK_URL, json=payload, headers=headers)

    print("\nStatus Code:", response.status_code)

    try:
        print("Response JSON:", response.json())
    except:
        print("Response Text:", response.text)

except Exception as e:
    print("Hata:", e)
