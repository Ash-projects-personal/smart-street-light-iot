# smart-street-light-iot

Built this for my Green Computing class. It's a prototype for a smart street lighting system designed to save energy while keeping roads safe.

## What this does

Traditional street lights run at 100% brightness all night, wasting a massive amount of electricity. Some smart systems turn off completely when no cars are around, but that's dangerous because drivers can't see speed breakers or potholes from a distance.

This system uses an ultrasonic sensor to detect approaching vehicles. When a car is near, it ramps up to 100% brightness. When the road is empty, it dims down to a 30% baseline — saving 70% of the energy while still providing enough ambient light to see road hazards.

I also added a Panic Button feature for pedestrian safety at night (especially for women). Hitting the button flashes the lights to 100% and triggers an emergency push notification via the Blynk IoT app, showing exactly which street light was activated.

## Hardware Required
- ESP8266 / NodeMCU
- HC-SR04 Ultrasonic Sensor
- LED / Relay module
- Push Button
- Blynk IoT Account

## How to run
1. Open in Arduino IDE.
2. Install the `Blynk` library.
3. Replace the Wi-Fi credentials and Blynk Auth Token.
4. Flash to the board.

## Files
- `SmartStreetLight.ino`: The main logic for sensor reading, PWM dimming, and IoT alerts.
