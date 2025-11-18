import cv2
import numpy as np

# Kamerayı başlat (0 = varsayılan webcam)
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Kamera açılamadı.")
    exit()

while True:
    ret, frame = cap.read()
    if not ret:
        print("🎥 Video akışı okunamadı.")
        break

    # Görüntüyü yansıtarak daha doğal görünmesini sağla (ayna efekti)
    frame = cv2.flip(frame, 1)

    # Görüntü boyutları
    height, width, _ = frame.shape
    mid_x, mid_y = width // 2, height // 2

    # Çizgi ekleyerek kafayı 4 bölgeye ayır
    cv2.line(frame, (mid_x, 0), (mid_x, height), (0, 255, 0), 2)
    cv2.line(frame, (0, mid_y), (width, mid_y), (0, 255, 0), 2)

    # Metin olarak bölge adlarını ekle
    cv2.putText(frame, "Bölge 1 (Ön Sol)", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, "Bölge 2 (Ön Sag)", (mid_x + 10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, "Bölge 3 (Arka Sol)", (10, mid_y + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    cv2.putText(frame, "Bölge 4 (Arka Sag)", (mid_x + 10, mid_y + 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    # Görüntüyü göster
    cv2.imshow("Kafa Tarama Sistemi", frame)

    # q tuşuna basıldığında çık
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Kamerayı kap
