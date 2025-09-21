import hid
import pyvjoy
import time

# -------------------------------
VID = 0x44f   # replace with your wheel's vendor ID
PID = 0xb604   # replace with your wheel's product ID
VJOY_ID = 1

# -------------------------------
# Open HID device
dev = hid.device()
dev.open(VID, PID)
dev.set_nonblocking(True)

print("Wheel detected! Reading HID reports...")

# -------------------------------
# Initialize vJoy
j = pyvjoy.VJoyDevice(VJOY_ID)



# Mapping from HID report values to vJoy button indices
BUTTON_REPORTS = {
    (1, 16, 0, 124, 4, 255, 255): 1,   # Button 1
    (1, 64, 0, 124, 4, 255, 255): 2,   # Button 2
    (1, 128, 0, 124, 4, 255, 255): 3,  # Button 3
    (1, 0, 2, 124, 4, 255, 255): 4     # Button 4
}

# Store the last pressed button
last_button = None

test = int(16383 / 127)

def map_buttons(report):
    """
    Takes a HID report list and returns the currently pressed button index (1-4)
    or None if no button is pressed.
    Keeps track of last pressed button to handle 'release' reports.
    """
    global last_button
    
    report_tuple = tuple(report)
    
    if report_tuple in BUTTON_REPORTS:
        # A button is pressed
        last_button = BUTTON_REPORTS[report_tuple]
        return last_button
    else:
        # No recognized button in this report, return last pressed if it exists
        return last_button
    
def map_steering_byte(byte_val):
    """
    Map a single steering byte (0-255) to vJoy axis (0-32767)
    
    Byte interpretation:
    - 0 -> full right
    - 127 -> full right
    - 128 -> full left
    - 255 -> near middle
    """
    
    if byte_val >= 128 and byte_val <= 255:
        steering_vjoy = int(test * (byte_val - 128))
    else:
        steering_vjoy = int(16383 + (test * byte_val))

    if steering_vjoy > 32767:
        steering_vjoy = 32767
    
    # Send to vJoy
    print(steering_vjoy)
    j.set_axis(pyvjoy.HID_USAGE_X, steering_vjoy)
    return steering_vjoy

def map_accelerate(byte_val):
    """
    Map accelerator byte (0-255) to vJoy axis (0-32767)
    0 -> fully pressed
    255 -> released
    """
    # Invert and map to vJoy axis
    vjoy_val = int((255 - byte_val) / 255 * 32767)
    j.set_axis(pyvjoy.HID_USAGE_Y, vjoy_val)  # HID_USAGE_Y = Accelerator
    return vjoy_val

def map_brake(byte_val):
    """
    Map brake byte (0-255) to vJoy axis (0-32767)
    0 -> fully pressed
    255 -> released
    """
    # Invert and map to vJoy axis
    vjoy_val = int((255 - byte_val) / 255 * 32767)
    j.set_axis(pyvjoy.HID_USAGE_RZ, vjoy_val)  # HID_USAGE_RZ = Brake
    return vjoy_val

# -------------------------------
# Main loop
while True:
    data = dev.read(64)  # read one HID report

    # -------------------------------
    # TODO: Parse HID report to axes/buttons
    steering_value = 16000
    throttle_value = 32767
    brake_value = 0
    button1_pressed = False
    button2_pressed = False

    if data:
        # print(data)  # Observe which bytes change
        
        
        # button_index  = map_buttons(data)
        # print(f"Report: {data} -> Button: {button_index }")

        for i in range(1, 5):
            j.set_button(i, 0)

        # Press mapped button if exists
        # if button_index is not None:
        #     j.set_button(button_index, 1)

        map_steering_byte(data[4])
        map_accelerate(data[5])
        map_brake(data[6])
        

    time.sleep(0.005)