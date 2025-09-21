import pyvjoy

j = pyvjoy.VJoyDevice(1)  # device ID 1
status = j.get_vjd_status()
print(status)
