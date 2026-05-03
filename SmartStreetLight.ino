/*
 * Smart Street Light System with Panic Button
 * Hardware: Arduino / ESP8266, Ultrasonic Sensor, Relay/LEDs, Push Button.
 * Platform: Blynk IoT
 * 
 * Features:
 * - Detects vehicle movement to increase brightness from 30% to 100%.
 * - Maintains 30% baseline for road safety (speed breakers visibility).
 * - Panic button feature for pedestrian safety at night (alerts via Blynk).
 */

#define BLYNK_TEMPLATE_ID "TMPL_YOUR_ID"
#define BLYNK_DEVICE_NAME "Smart Street Light"
#define BLYNK_AUTH_TOKEN "YOUR_BLYNK_AUTH_TOKEN"

#include <ESP8266WiFi.h>
#include <BlynkSimpleEsp8266.h>

char ssid[] = "YOUR_SSID";
char pass[] = "YOUR_PASSWORD";

// Hardware Pins
const int trigPin = D1;
const int echoPin = D2;
const int ledPin = D3;      // PWM capable pin for dimming
const int panicButtonPin = D5;

// Variables
long duration;
int distance;
const int detectThreshold = 50; // cm
bool panicState = false;

// Blynk Virtual Pins
// V0: LED Brightness Status
// V1: Panic Alert Trigger

BlynkTimer timer;

void checkSensors() {
  // 1. Ultrasonic Sensor for Vehicle Detection
  digitalWrite(trigPin, LOW);
  delayMicroseconds(2);
  digitalWrite(trigPin, HIGH);
  delayMicroseconds(10);
  digitalWrite(trigPin, LOW);
  
  duration = pulseIn(echoPin, HIGH);
  distance = duration * 0.034 / 2;
  
  // 2. Panic Button for Pedestrian Safety
  if (digitalRead(panicButtonPin) == HIGH) {
    if (!panicState) {
      panicState = true;
      Serial.println("PANIC BUTTON PRESSED!");
      // Flash lights to 100% and send alert
      analogWrite(ledPin, 255);
      Blynk.virtualWrite(V1, 1); 
      Blynk.logEvent("panic_alert", "Emergency! Panic button pressed at Street Light #4");
    }
  } else {
    panicState = false;
    Blynk.virtualWrite(V1, 0);
  }
  
  // 3. Normal Lighting Logic (if no panic)
  if (!panicState) {
    if (distance > 0 && distance < detectThreshold) {
      // Vehicle detected: 100% brightness
      analogWrite(ledPin, 255);
      Blynk.virtualWrite(V0, 100);
      Serial.println("Vehicle detected - Brightness 100%");
    } else {
      // No vehicle: 30% baseline brightness (PWM value ~76 out of 255)
      // Maintains visibility for speed breakers
      analogWrite(ledPin, 76);
      Blynk.virtualWrite(V0, 30);
    }
  }
}

void setup() {
  Serial.begin(115200);
  
  pinMode(trigPin, OUTPUT);
  pinMode(echoPin, INPUT);
  pinMode(ledPin, OUTPUT);
  pinMode(panicButtonPin, INPUT_PULLUP);
  
  Blynk.begin(BLYNK_AUTH_TOKEN, ssid, pass);
  
  // Check sensors every 500ms
  timer.setInterval(500L, checkSensors);
}

void loop() {
  Blynk.run();
  timer.run();
}
