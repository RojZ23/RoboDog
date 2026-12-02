import socket
import select
import time
import re
import RPi.GPIO as GPIO
import Adafruit_SSD1306
from PIL import Image

# ---------- Motor pins (BCM), same as RoboDog.py ----------
L_EN, L_FOR, L_REV = 13, 19, 26
R_EN, R_FOR, R_REV = 12, 24, 23
SPEED = 60
MOVE_TIME = 0.3

GPIO.setmode(GPIO.BCM)
GPIO.setup([L_EN, L_FOR, L_REV, R_EN, R_FOR, R_REV], GPIO.OUT)
GPIO.output([L_FOR, L_REV, R_FOR, R_REV], GPIO.LOW)
l_pwm = GPIO.PWM(L_EN, 1000)
r_pwm = GPIO.PWM(R_EN, 1000)
l_pwm.start(0)
r_pwm.start(0)

def set_side(pwm, pin_for, pin_rev, speed):
    speed = max(-100, min(100, float(speed)))
    GPIO.output(pin_for, 1 if speed > 0 else 0)
    GPIO.output(pin_rev, 1 if speed < 0 else 0)
    pwm.ChangeDutyCycle(abs(speed))

def drive(left, right):
    set_side(l_pwm, L_FOR, L_REV, left)
    set_side(r_pwm, R_FOR, R_REV, right)

def stop():
    drive(0, 0)

# ---------- OLED ----------
disp = Adafruit_SSD1306.SSD1306_128_64(rst=None)
disp.begin()
disp.clear()
disp.display()
width = disp.width
height = disp.height

text = open('animation.ino', encoding='utf-8', errors='ignore').read()
pattern = re.compile(r'frame(\d+)\s*\[\s*\d*\s*\]\s*=\s*\{(.*?)\}', re.DOTALL)
found = {}
for num, body in pattern.findall(text):
    data = bytes(int(h, 16) for h in re.findall(r'0x([0-9a-fA-F]{1,2})', body))
    if len(data) == width * height // 8:
        found[int(num)] = data
frames = [Image.frombytes('1', (width, height), found[i]) for i in sorted(found)]
print('Loaded', len(frames), 'frames')

# ---------- IR remote socket ----------
SOCKPATH = "/var/run/lirc/lircd"
sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
print('Starting up on %s' % SOCKPATH)
sock.connect(SOCKPATH)

def next_key(timeout):
    ready, _, _ = select.select([sock], [], [], timeout)
    if not ready:
        return None
    data = sock.recv(128)
    if not data:
        return None
    last_line = data.strip().split(b'\n')[-1]
    ir_data = last_line.split()
    if len(ir_data) < 3:
        return None
    return ir_data[2].decode("utf-8")

# ---------- Main loop ----------
animating = False
frame_idx = 0
move_until = 0

try:
    while True:
        button = next_key(0.094 if animating else 0.05)

        if button == 'BTN_1':
            print('Animation')
            animating = True
        elif button == 'BTN_8':
            print('Forward')
            drive(SPEED, SPEED)
            move_until = time.time() + MOVE_TIME
        elif button == 'BTN_2':
            print('Back')
            drive(-SPEED, -SPEED)
            move_until = time.time() + MOVE_TIME
        elif button == 'BTN_4':
            print('Left')
            drive(-SPEED, SPEED)
            move_until = time.time() + MOVE_TIME
        elif button == 'BTN_6':
            print('Right')
            drive(SPEED, -SPEED)
            move_until = time.time() + MOVE_TIME
        elif button == 'BTN_OK':
            print('Program Exiting...')
            raise SystemExit()
        elif button is not None:
            print('Button not recognized')
            animating = False
            stop()
            disp.clear()
            disp.display()

        if move_until and time.time() > move_until:
            stop()
            move_until = 0

        if animating:
            disp.image(frames[frame_idx])
            disp.display()
            frame_idx = (frame_idx + 1) % len(frames)

except (KeyboardInterrupt, SystemExit):
    pass

stop()
disp.clear()
disp.display()
GPIO.cleanup()


