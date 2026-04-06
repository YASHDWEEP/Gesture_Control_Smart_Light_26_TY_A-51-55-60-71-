// ==============================
// DEFINE LED PIN
// ==============================
int ledPin = 13;   // GPIO pin where LED is connected

// ==============================
// SETUP FUNCTION (RUNS ONCE)
// ==============================
void setup() {
  Serial.begin(115200);        // Start serial communication
  pinMode(ledPin, OUTPUT);     // Set LED pin as output
  Serial.println("ESP32 Ready");
}

// ==============================
// LOOP FUNCTION (RUNS CONTINUOUSLY)
// ==============================
void loop() {

  // Check if data is available from Python
  if (Serial.available()) {

    // Read incoming command (till newline)
    String cmd = Serial.readStringUntil('\n');
    cmd.trim();   // Remove extra spaces

    // ==============================
    // COMMAND: TURN LIGHT ON
    // ==============================
    if (cmd == "ON") {
      digitalWrite(ledPin, HIGH);   // LED ON
      Serial.println("Light ON");
    }

    // ==============================
    // COMMAND: TURN LIGHT OFF
    // ==============================
    else if (cmd == "OFF") {
      digitalWrite(ledPin, LOW);    // LED OFF
      Serial.println("Light OFF");
    }
  }
}