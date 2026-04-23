#include <Servo.h>

Servo sorterServo;
int servoPin = 9;
int pos = 0;

void setup() {
  Serial.begin(9600); // Python ile haberleşme hızı
  sorterServo.attach(servoPin);
  sorterServo.write(0); // Başlangıç pozisyonu
}

void loop() {
  if (Serial.available() > 0) {
    char command = Serial.read();
    
    // Eğer Python '1' (Hatalı ürün) gönderirse
    if (command == '1') {
      sorterServo.write(90); // Ürünü itmek için 90 dereceye dön
      delay(1000);           // 1 saniye bekle
      sorterServo.write(0);  // Geri dön
    }
  }
}