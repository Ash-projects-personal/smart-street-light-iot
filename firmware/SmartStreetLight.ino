/*
  SmartStreetLight (rebuilt sketch)
  NodeMCU ESP8266, HC-SR04 ultrasonic sensor, LED on a PWM pin, Blynk.

  Behaviour:
  - Object within 50 cm: brightness 255 (100 percent). Bench scale on
    purpose; 50 cm stands in for a car on a desk prototype.
  - No object: brightness 76 (about 30 percent baseline).
  - Panic button: brightness 255 steady while active (it does not
    flash) and a Blynk logEvent naming this light.

  Bug fix versus the original sketch: the panic pin is INPUT_PULLUP,
  which reads LOW when pressed. The original code tested for HIGH, so
  panic triggered when the button was not pressed. This version tests
  for LOW.
*/

#include <ESP8266WiFi.h>
#include <BlynkSimpleEsp8266.h>

// Fill these in locally. They are intentionally not committed values.
char auth[] = "YOUR_BLYNK_AUTH_TOKEN";
char ssid[] = "YOUR_WIFI_SSID";
char pass[] = "YOUR_WIFI_PASSWORD";

const int TRIG_PIN = D5;
const int ECHO_PIN = D6;
const int LED_PIN = D1;
const int PANIC_PIN = D2;  // wired to ground through the button

const int VEHICLE_THRESHOLD_CM = 50;
const int PWM_FULL = 255;
const int PWM_BASELINE = 76;

bool panicWasActive = false;

long readDistanceCm() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);
  long duration = pulseIn(ECHO_PIN, HIGH, 30000);
  if (duration == 0) return 999;  // no echo: treat road as empty
  return duration / 58;
}

void setup() {
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(PANIC_PIN, INPUT_PULLUP);
  analogWrite(LED_PIN, PWM_BASELINE);
  Blynk.begin(auth, ssid, pass);
}

void loop() {
  Blynk.run();
  bool panicPressed = (digitalRead(PANIC_PIN) == LOW);  // the fix
  long distance = readDistanceCm();

  if (panicPressed) {
    analogWrite(LED_PIN, PWM_FULL);
    Blynk.virtualWrite(V0, 100);
    if (!panicWasActive) {
      Blynk.logEvent("panic_alert", "Panic button pressed at Street Light #4");
    }
    panicWasActive = true;
  } else {
    panicWasActive = false;
    if (distance < VEHICLE_THRESHOLD_CM) {
      analogWrite(LED_PIN, PWM_FULL);
      Blynk.virtualWrite(V0, 100);
    } else {
      analogWrite(LED_PIN, PWM_BASELINE);
      Blynk.virtualWrite(V0, 30);
    }
  }
  delay(200);
}
