#include <ESP8266WiFi.h>

// Enter your mobile hotspot credentials here
const char* ssid     = "Nord 5";
const char* password = "69420999";

void setup() {
    // Initialize the serial communication channel for debugging
    Serial.begin(9600);
    delay(10);
    
    Serial.println("\n\n--- ESP8266 Wi-Fi Connection Demo ---");

    // Explicitly set the ESP8266 to Station Mode 
    // This prevents it from broadcasting its own access point network
    WiFi.mode(WIFI_STA);
    
    // Start the connection sequence
    WiFi.begin(ssid, password);
    
    Serial.print("Connecting to Hotspot: ");
    Serial.println(ssid);

    // Monitor the hardware connection status state machine (Polling style)
    // It will loop here until the status changes to WL_CONNECTED
    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print("."); // Visual progress indicator
    }

    // Connection successful
    Serial.println("");
    Serial.println("Wi-Fi connected successfully!");
    
    // Print the local IP Address assigned by your phone's DHCP server
    Serial.print("IP Address assigned to ESP8266: ");
    Serial.println(WiFi.localIP());
    
    // Print the Received Signal Strength Indication (RSSI) in dBm
    Serial.print("Signal Strength (RSSI): ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
}

void loop() {
    // Keep track of connection health in the main background loop
    if (WiFi.status() != WL_CONNECTED) {
        Serial.println("Connection lost! Retrying...");
        WiFi.begin(ssid, password);
        while (WiFi.status() != WL_CONNECTED) {
            delay(500);
        }
        Serial.println("Reconnected!");
    }
    
    // Your main internet-driven code (HTTP requests, MQTT, Telemetry data) goes here
    delay(1000); 
}