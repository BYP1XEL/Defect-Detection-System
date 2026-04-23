import cv2
import numpy as np
import serial
import time

# Arduino'nun bağlı olduğu portu buraya yaz (Örn: 'COM3')
# Eğer Arduino bağlı değilse kodu test etmek için serial kısmını yoruma alabilirsin.
arduino_port = 'COM3' 
baud_rate = 9600

try:
    ser = serial.Serial(arduino_port, baud_rate, timeout=1)
    time.sleep(2) # Bağlantı için bekle
    print("Arduino'ya bağlanıldı.")
except:
    ser = None
    print("Uyarı: Arduino bulunamadı, sadece simülasyon çalışacak.")

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # Görüntüyü HSV renk uzayına çevir (Renk tespiti için en iyisi)
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

    # Kırmızı renk için alt ve üst sınırlar (Hatalı ürün rengi)
    lower_red = np.array([0, 120, 70])
    upper_red = np.array([10, 255, 255])

    # Kırmızı rengi maskele
    mask = cv2.inRange(hsv, lower_red, upper_red)
    
    # Kırmızı objenin sınırlarını bul
    contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

    defect_detected = False

    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area > 2000: # Sadece belirli bir boyuttan büyükleri dikkate al
            x, y, w, h = cv2.boundingRect(cnt)
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.putText(frame, "DEFECT DETECTED", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
            defect_detected = True

    # Arduino'ya sinyal gönder
    if defect_detected and ser is not None:
        ser.write(b'1')
        print("Hatalı ürün ayrıştırılıyor!")
        time.sleep(1) # Sürekli sinyal göndermemek için bekle

    cv2.imshow("Industrial Quality Control", frame)

    # Çıkış için 'q' tuşuna bas
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
if ser:
    ser.close()