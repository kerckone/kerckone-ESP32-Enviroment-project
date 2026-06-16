#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BMP280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <DHT.h>

#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 32
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

#define DHTPIN 13
#define DHTTYPE DHT22
DHT dht(DHTPIN, DHTTYPE);

#define SDA_PIN 21
#define SCL_PIN 22

#define BMP_SCK 18
#define BMP_MISO 19
#define BMP_MOSI 23
#define BMP_CS 5
Adafruit_BMP280 bmp(BMP_CS, BMP_MOSI, BMP_MISO, BMP_SCK);


#define LM75A_ADDR 0x48

float t_dht, h_dht;
float t_bmp, pressure;
float t_lm;

float readLM75A() {
  Wire.beginTransmission(LM75A_ADDR);
  Wire.write(0);
  Wire.endTransmission();

  Wire.requestFrom(LM75A_ADDR, 2);

  if (Wire.available() == 2) {
    int msb = Wire.read();
    int lsb = Wire.read();

    int temp = (msb << 8) | lsb;
    temp >>= 5;

    return temp * 0.125;
  }
  return -1000;
}

void drawOLED() {
  display.clearDisplay();

  display.setTextSize(1);
  display.setCursor(0, 0);
  display.println("ENV MONITOR");

  display.setCursor(0, 10);
  display.print("T:");
  display.print(t_dht, 1);
  display.print("C ");

  display.print("H:");
  display.print(h_dht, 0);
  display.print("%");

  display.setCursor(0, 20);
  display.print("P:");
  display.print(pressure, 0);

  display.setCursor(64, 20);
  display.print("LM:");
  display.print(t_lm, 1);

  display.display();
}

void setup() {
  Serial.begin(115200);

  Wire.begin(SDA_PIN, SCL_PIN);
  dht.begin();

  if (!bmp.begin()) {
    Serial.println("BMP280 ERROR (SPI)");
  } else {
    Serial.println("BMP280 OK");
  }

  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED ERROR");
    while (true);
  }

  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println("HELLO");
  display.display();

delay(3000);

  Serial.println("SYSTEM STARTED");
}

void loop() {

  t_dht = dht.readTemperature();
  h_dht = dht.readHumidity();

  t_bmp = bmp.readTemperature();
  pressure = bmp.readPressure() / 100.0;

  t_lm = readLM75A();

  drawOLED();

  Serial.print("{");
  Serial.print("\"t_dht\":"); Serial.print(t_dht); Serial.print(",");
  Serial.print("\"hum\":"); Serial.print(h_dht); Serial.print(",");
  Serial.print("\"t_bmp\":"); Serial.print(t_bmp); Serial.print(",");
  Serial.print("\"pressure\":"); Serial.print(pressure); Serial.print(",");
  Serial.print("\"t_lm\":"); Serial.print(t_lm);
  Serial.println("}");

  delay(1000);
}
