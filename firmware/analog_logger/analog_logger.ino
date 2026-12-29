// Isolated low-voltage analog logger for a 5 V or 3.3 V Arduino-class board.
// Reads A0, converts the ADC count to millivolts using a 5.000 V reference
// assumption, and emits CRC-protected frames. Do not connect this sketch to
// mains voltage or any circuit above the board's rated I/O voltage.

const unsigned long SAMPLE_PERIOD_MS = 200;
unsigned long sequenceNumber = 0;

uint16_t crc16Ccitt(const String &payload) {
  uint16_t crc = 0xFFFF;
  for (unsigned int i = 0; i < payload.length(); i++) {
    crc ^= (uint16_t)payload[i] << 8;
    for (uint8_t bit = 0; bit < 8; bit++) {
      if (crc & 0x8000) {
        crc = (uint16_t)((crc << 1) ^ 0x1021);
      } else {
        crc = (uint16_t)(crc << 1);
      }
    }
  }
  return crc;
}

void printHex4(uint16_t value) {
  const char *digits = "0123456789ABCDEF";
  Serial.print(digits[(value >> 12) & 0x0F]);
  Serial.print(digits[(value >> 8) & 0x0F]);
  Serial.print(digits[(value >> 4) & 0x0F]);
  Serial.print(digits[value & 0x0F]);
}

void setup() {
  Serial.begin(115200);
}

void loop() {
  int adc = analogRead(A0);
  long millivolts = (long)adc * 5000L / 1023L;
  String payload = "ES," + String(sequenceNumber) + "," + String(adc) + "," + String(millivolts);
  uint16_t crc = crc16Ccitt(payload);
  Serial.print("$");
  Serial.print(payload);
  Serial.print("*");
  printHex4(crc);
  Serial.println();
  sequenceNumber++;
  delay(SAMPLE_PERIOD_MS);
}
