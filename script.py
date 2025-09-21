import hid

VID = 0x44f   # replace with your wheel's vendor ID
PID = 0xb604   # replace with your wheel's product ID

dev = usb.core.find(idVendor=VID, idProduct=PID)
if dev is None:
    raise ValueError("Wheel not found")

dev.set_configuration()
cfg = dev.get_active_configuration()
interface = cfg[(0, 0)]
endpoint = interface[0]  # usually the first endpoint is IN

while True:
    try:
        data = dev.read(endpoint.bEndpointAddress, endpoint.wMaxPacketSize)
        print(data)  # Observe which bytes change for steering, pedals, buttons
    except Exception as e:
        print("Read error:", e)

        