import socket
import select
import time
import re
import os
import threading
import traceback
import RPi.GPIO as GPIO
import Adafruit_SSD1306
from PIL import Image

import cv2
import numpy as np
try:
    from tflite_runtime.interpreter import Interpreter
except ImportError:
    from tensorflow.lite.python.interpreter import Interpreter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- Motor pins (BCM) ----------
L_EN, L_FOR, L_REV = 13, 19, 26
R_EN, R_FOR, R_REV = 12, 24, 23
SPEED = 60
MOVE_TIME = 0.3

GPIO.setwarnings(False)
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

text = open(os.path.join(BASE_DIR, 'animation.ino'), encoding='utf-8', errors='ignore').read()
pattern = re.compile(r'frame(\d+)\s*\[\s*\d*\s*\]\s*=\s*\{(.*?)\}', re.DOTALL)
found = {}
for num, body in pattern.findall(text):
    data = bytes(int(h, 16) for h in re.findall(r'0x([0-9a-fA-F]{1,2})', body))
    if len(data) == width * height // 8:
        found[int(num)] = data
frames = [Image.frombytes('1', (width, height), found[i]) for i in sorted(found)]
print('Loaded', len(frames), 'frames')

# ---------- Vision (runs in its own thread) ----------
MODEL_PATH = os.path.join(BASE_DIR, 'movenet_lightning.tflite')
PROCESS_EVERY = 2
MIN_SCORE = 0.3
CONFIRM_FRAMES = 3
DEBUG_AI = True

ai_action = None
ai_enabled = False
vision_running = True

NOSE, L_SH, R_SH = 0, 5, 6
L_WR, R_WR = 9, 10

def classify(kp):
    """kp: 17x3 array of (y, x, score), coordinates 0..1."""
    ok = lambda i: kp[i][2] > MIN_SCORE
    if not (ok(NOSE) and ok(L_SH) and ok(R_SH)):
        return 'no_person'
    nose_x = kp[NOSE][1]
    l_up = ok(L_WR) and kp[L_WR][0] < kp[L_SH][0]
    r_up = ok(R_WR) and kp[R_WR][0] < kp[R_SH][0]
    if l_up and r_up:
        return 'both_hands_up'
    if l_up:
        return 'left_hand_up'
    if r_up:
        return 'right_hand_up'
    if nose_x < 0.35:
        return 'person_left'
    if nose_x > 0.65:
        return 'person_right'
    return 'person_center'

def vision_loop_inner():
    global ai_action
    interp = Interpreter(model_path=MODEL_PATH)
    interp.allocate_tensors()
    inp = interp.get_input_details()[0]
    out = interp.get_output_details()[0]
    size = inp['shape'][1]

    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
    print('Camera open:', cap.isOpened())
    if not cap.isOpened():
        print('Camera failed to open')
        return

    count, last, streak = 0, None, 0
    while vision_running:
        ok, frame = cap.read()
        if not ok:
            time.sleep(0.1)
            continue
        if not ai_enabled:
            time.sleep(0.1)
            continue
        count += 1
        if count % PROCESS_EVERY:
            continue

        img = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), (size, size))
        img = np.expand_dims(img, 0).astype(inp['dtype'])
        interp.set_tensor(inp['index'], img)
        interp.invoke()
        kp = interp.get_tensor(out['index'])[0][0]

        action = classify(kp)
        if DEBUG_AI:
            print('AI sees:', action)
        streak = streak + 1 if action == last else 1
        last = action
        if streak >= CONFIRM_FRAMES:
            ai_action = action
    cap.release()

def vision_loop():
    try:
        vision_loop_inner()
    except Exception:
        traceback.print_exc()

threading.Thread(target=vision_loop, daemon=True).start()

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
last_react = 0
REACT_COOLDOWN = 0.6

def start_move(l, r):
    global move_until
    drive(l, r)
    move_until = time.time() + MOVE_TIME

try:
    while True:
        button = next_key(0.094 if animating else 0.05)

        if button == 'BTN_1':
            print('Animation')
            animating = True
        elif button == 'BTN_5':
            ai_enabled = not ai_enabled
            ai_action = None
            print('AI mode', 'ON' if ai_enabled else 'OFF')
            if not ai_enabled:
                animating = False
                stop()
                disp.clear()
                disp.display()
        elif button == 'BTN_8':
            print('Forward')
            start_move(SPEED, SPEED)
        elif button == 'BTN_2':
            print('Back')
            start_move(-SPEED, -SPEED)
        elif button == 'BTN_4':
            print('Left')
            start_move(-SPEED, SPEED)
        elif button == 'BTN_6':
            print('Right')
            start_move(SPEED, -SPEED)
        elif button == 'BTN_OK':
            print('Program Exiting...')
            raise SystemExit()
        elif button is not None:
            print('Button not recognized')
            animating = False
            stop()
            disp.clear()
            disp.display()

        # ----- AI reactions -----
        now = time.time()
        if ai_enabled and ai_action and now - last_react > REACT_COOLDOWN:
            act = ai_action
            if act == 'both_hands_up':
                print('AI: both hands up -> animation')
                animating = True
                last_react = now
            elif act == 'left_hand_up':
                print('AI: left hand up -> forward')
                start_move(SPEED, SPEED)
                last_react = now
            elif act == 'right_hand_up':
                print('AI: right hand up -> back')
                start_move(-SPEED, -SPEED)
                last_react = now
            elif act == 'person_left':
                print('AI: person left -> turn left')
                start_move(-SPEED, SPEED)
                last_react = now
            elif act == 'person_right':
                print('AI: person right -> turn right')
                start_move(SPEED, -SPEED)
                last_react = now
            elif act == 'no_person' and animating:
                animating = False
                disp.clear()
                disp.display()
                last_react = now

        if move_until and time.time() > move_until:
            stop()
            move_until = 0

        if animating and frames:
            disp.image(frames[frame_idx])
            disp.display()
            frame_idx = (frame_idx + 1) % len(frames)

except (KeyboardInterrupt, SystemExit):
    pass

vision_running = False
stop()
disp.clear()
disp.display()
GPIO.cleanup()
