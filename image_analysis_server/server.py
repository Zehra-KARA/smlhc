from flask import Flask, request, jsonify
import cv2
import numpy as np
import os
import datetime
import requests
import json

from tensorflow.keras.models import load_model
from tensorflow.keras.preprocessing.image import img_to_array

# Head pose / açı kuralları / otomatik çekim / ses
from head_pose import get_head_pose
from angle_rules import is_front, is_right45, is_left45, is_top, is_back
from capture_manager import CaptureManager
from voice_feedback import speak

app = Flask(__name__)

# -------------------------
# 📌 MODEL
# -------------------------
MODEL_PATH = r"C:\SmlHc\image_analysis_server\hair_density_model.h5"




model = load_model(MODEL_PATH)
IMG_SIZE = (224, 224)

# -------------------------
# 📌 KAYIT KLASÖRLERİ
# -------------------------
BASE_SAVE_DIR = "kayıtlar"
REGIONS = ["front", "right45", "left45", "top", "back"]

for region in REGIONS:
    os.makedirs(os.path.join(BASE_SAVE_DIR, region), exist_ok=True)

# -------------------------
# 📌 Eski yüz tespit modeli (crop için)
# -------------------------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)
back_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_profileface.xml"
)

# -------------------------
# 📌 N8N Webhook
# -------------------------
N8N_WEBHOOK_URL = "https://n8n-railway-production-a164.up.railway.app/webhook/23567fb8-c4aa-46b4-b6d3-ee1c4fa626c2"


def send_results_to_n8n(region_name, predicted_class, confidence, filename, user_id):
    data = {
        "analysis_area": region_name,
        "predicted_class": str(predicted_class),
        "confidence": str(confidence),
        "user_id": user_id,
    }

    files = {}
    if filename and os.path.exists(filename):
        files["image"] = (
            os.path.basename(filename),
            open(filename, "rb"),
            "image/jpeg",
        )

    try:
        resp = requests.post(N8N_WEBHOOK_URL, data=data, files=files)
        print("N8N Response:", resp.status_code, resp.text)
    except Exception as e:
        print("N8N Error:", e)


# -------------------------
# 📌 Bölge / sıra takibi
# -------------------------
region_index = 0
region_done = [False] * len(REGIONS)

# Her bölge için otomatik çekim yöneticisi
capture_managers = {r: CaptureManager() for r in REGIONS}


# -------------------------
# 📌 Yardımcı: eğitilecek ROI’yi seç
# -------------------------
def get_face_roi(region_name, img):
    """
    Görüntüden ilgili yüz / kafa bölgesini kırpar.
    Head pose kontrolü burada DEĞİL, sadece crop var.
    """
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    if region_name == "back":
        faces = back_cascade.detectMultiScale(gray, 1.1, 4)
    else:
        faces = face_cascade.detectMultiScale(gray, 1.1, 4)

    if len(faces) == 0:
        # Yüz bulunamazsa tüm resmi kullan
        return img

    x, y, w, h = max(faces, key=lambda rect: rect[2] * rect[3])
    roi = img[y: y + h, x: x + w]

    # Çok küçükse tüm resmi kullan
    if roi.shape[0] * roi.shape[1] < 8000:
        return img

    return roi


# -------------------------
# 📌 Ana endpoint: /predict_video_frame
# -------------------------
@app.route("/predict_video_frame", methods=["POST"])
def predict_video_frame():
    global region_index, region_done, capture_managers

    if "image" not in request.files or "user_id" not in request.form:
        return jsonify({"error": "No image or user_id provided"}), 400

    user_id = request.form["user_id"]
    file = request.files["image"]

    file_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if img is None:
        return jsonify({"error": "Invalid image"}), 400

    region_name = REGIONS[region_index]

    # -------------------------
    # 1) HEAD POSE HESABI
    # -------------------------
    pose = get_head_pose(img)
    if pose is None:
        instruction = "Yüz algılanamadı, lütfen kameraya doğru bak ve tekrar dene."
        speak(instruction)
        return jsonify(
            {
                "region": region_name,
                "status": "adjust_position",
                "reason": "no_face",
                "instruction": instruction,
            }
        ), 200

    pitch, yaw, roll = pose

    # -------------------------
    # 2) AÇI KURAL KONTROLÜ
    # -------------------------
    ok = False
    instruction = ""

    if region_name == "front":
        ok = is_front(yaw, pitch)
        if not ok:
            instruction = (
                "Lütfen yüzünü tam karşıya çevir ve telefonu yere paralel tut."
            )
    elif region_name == "right45":
        ok = is_right45(yaw, pitch)
        if not ok:
            instruction = (
                "Lütfen yüzünü kameraya göre yaklaşık kırk beş derece sağa çevir."
            )
    elif region_name == "left45":
        ok = is_left45(yaw, pitch)
        if not ok:
            instruction = (
                "Lütfen yüzünü kameraya göre yaklaşık kırk beş derece sola çevir."
            )
    elif region_name == "top":
        ok = is_top(yaw, pitch)
        if not ok:
            instruction = (
                "Lütfen telefonu başının üstüne al ve tepe kısmını kameranın ortasına getir."
            )
    elif region_name == "back":
        ok = is_back(yaw, pitch)
        if not ok:
            instruction = (
                "Lütfen telefonu başının arkasına götür ve ense bölgesini kadraja al."
            )

    # -------------------------
    # 3) AÇIYA GÖRE OTOMATİK ÇEKİM KARARI
    # -------------------------
    cm = capture_managers[region_name]
    state = cm.check(ok)  # ok: açı doğru mu?

    if state == "adjust":
        # Açı yanlış → kullanıcının pozisyonu düzeltmesi lazım
        if instruction:
            speak(instruction)
        return jsonify(
            {
                "region": region_name,
                "status": "adjust_position",
                "yaw": float(yaw),
                "pitch": float(pitch),
                "roll": float(roll),
                "instruction": instruction,
            }
        ), 200

    if state == "hold":
        # Açı doğru ama süre dolmadı → sabit kal uyarısı
        hold_instruction = "Açı doğru, lütfen kafanı 1 saniye kadar sabit tut."
        # İstersen sık olmasın diye sadece bazen seslendir
        # speak(hold_instruction)
        return jsonify(
            {
                "region": region_name,
                "status": "hold_still",
                "yaw": float(yaw),
                "pitch": float(pitch),
                "roll": float(roll),
                "instruction": hold_instruction,
            }
        ), 200

    # state == "capture" ise buraya düşer → fotoğraf çekilecek

    # -------------------------
    # 4) ARTIK GERÇEKTEN FOTOĞRAF ÇEKİLİYOR
    # -------------------------
    roi = get_face_roi(region_name, img)

    face_resized = cv2.resize(roi, IMG_SIZE)
    img_array = img_to_array(face_resized) / 255.0
    img_array = np.expand_dims(img_array, axis=0)

    preds = model.predict(img_array)
    predicted_class = int(np.argmax(preds, axis=1)[0])
    confidence = float(np.max(preds))

    # Görseli kaydet
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    user_dir = os.path.join(BASE_SAVE_DIR, region_name, user_id)
    os.makedirs(user_dir, exist_ok=True)
    filename = os.path.join(user_dir, f"{region_name}_{timestamp}.jpg")
    cv2.imwrite(filename, roi)

    # N8N’e gönder
    send_results_to_n8n(region_name, predicted_class, confidence, filename, user_id)

    # Bölgeyi tamamlandı işaretle
    region_done[region_index] = True

    # Sıradaki bölgeye geç
    if all(region_done):
        region_index = 0
        region_done = [False] * len(REGIONS)
        # capture_managers resetlemek istersen:
        capture_managers = {r: CaptureManager() for r in REGIONS}
    else:
        for i, done in enumerate(region_done):
            if not done:
                region_index = i
                break

    speak(f"{region_name} açısı için çekim tamamlandı.")

    return jsonify(
        {
            "region": region_name,
            "status": "done",
            "predicted_class": predicted_class,
            "confidence": confidence,
            "saved_image": filename,
            "yaw": float(yaw),
            "pitch": float(pitch),
            "roll": float(roll),
        }
    ), 200


# -------------------------
# 📌 SUNUCUYU BAŞLAT
# -------------------------
if __name__ == "__main__":
    # Geliştirme aşamasında debug=True işini kolaylaştırır
    app.run(host="0.0.0.0", port=5000, debug=True)
