import serial
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from collections import deque
import sys
import time

# --- CONFIGURATION ---
SERIAL_PORT = 'COM12'
BAUD_RATE = 115200
WINDOW_SIZE = 100

def try_connect():
    """Attempts to connect to the serial port, retrying if it fails."""
    while True:
        try:
            ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
            print(f"\n[SUCCESS] Connected to telemetry stream on {SERIAL_PORT}.")
            return ser
        except Exception:
            print(f"\r[WAITING] Disconnected. Ensure Receiver is on {SERIAL_PORT}... ", end="", flush=True)
            time.sleep(1)

# Establish initial connection
ser = try_connect()

# Setup tracking queues (pre-load at 1.5V midpoint)
raw_history = deque([1.5]*WINDOW_SIZE, maxlen=WINDOW_SIZE)
filt_history = deque([1.5]*WINDOW_SIZE, maxlen=WINDOW_SIZE)

# Set up Matplotlib figures
fig, ax = plt.subplots(figsize=(10, 5))
line_raw, = ax.plot([], [], color='#FF5555', label='Raw Sensor Signal', linewidth=1.2)
line_filt, = ax.plot([], [], color='#00AAFF', label='Kalman Filter Track', linewidth=2.2)

# Graph styling
ax.set_title('Real-Time Data Acquisition & State Estimation', fontsize=12, fontweight='bold')
ax.set_xlabel('Rolling Samples Window', fontsize=10)
ax.set_ylabel('Voltage Reading (V)', fontsize=10)
ax.set_ylim(-0.2, 3.5)  
ax.set_xlim(0, WINDOW_SIZE - 1)
ax.grid(True, linestyle=':', alpha=0.6)
ax.legend(loc='upper right')

# --- ANIMATION LOOP TRIGGER ---
def update(frame):
    global ser
    try:
        # If the port closed or dropped unexpectedly, attempt to recover live
        if not ser.is_open:
            try:
                ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
            except Exception:
                return line_raw, line_filt

        if ser.in_waiting > 200:
            ser.reset_input_buffer()
            
        while ser.in_waiting > 0:
            raw_line = ser.readline().decode('utf-8', errors='ignore').strip()
            
            if not raw_line or ',' not in raw_line:
                continue
                
            parts = raw_line.split(',')
            if len(parts) == 2:
                raw_history.append(float(parts[0]))
                filt_history.append(float(parts[1]))
        
        # Update line data paths
        x_axis = range(len(raw_history))
        line_raw.set_data(x_axis, raw_history)
        line_filt.set_data(x_axis, filt_history)
        
    except (serial.SerialException, OSError):
        # Handle mid-stream hardware unplug/disconnect events smoothly
        ser.close()
    except Exception as e:
        print(f"\nLoop warning: {e}")
        
    return line_raw, line_filt

# Maintain a steady animation loop
ani = FuncAnimation(fig, update, blit=True, interval=15, cache_frame_data=False)

print("Streaming active... Close the plot window or press Ctrl+C to stop.")
try:
    plt.show()
except KeyboardInterrupt:
    print("\nManual termination caught.")

# Safe cleanup on exit
if ser.is_open:
    ser.close()
print("COM Port released safely.")