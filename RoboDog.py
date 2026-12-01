import RPi.GPIO as GPIO
import time
import numpy as np
from picamera import PiCamera
from picamera.array import PiRGBArray

# ---------- Pins (BCM) ----------
L_EN, L_FOR, L_REV = 13, 19, 26
R_EN, R_FOR, R_REV = 12, 24, 23

# ---------- Tuning ----------
WIDTH, HEIGHT = 160, 128
BASE_SPEED   = 60
TURN_GAIN    = 50
DEADZONE     = 0.10
COLOR_TOL    = 40
MIN_AREA     = 0.01
TARGET_AREA  = 0.15
TOLERANCE    = 0.05
LOST_TIMEOUT = 1.0

# ---------- Motor setup ----------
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

# ---------- Color tracking ----------
def sample_target(img):
    cy, cx = HEIGHT // 2, WIDTH // 2
    patch = img[cy-5:cy+5, cx-5:cx+5].reshape(-1, 3)
    return patch.mean(axis=0)

def find_target(img, color):
    diff = np.abs(img.astype(np.int16) - color.astype(np.int16))
    mask = (diff < COLOR_TOL).all(axis=2)
    area = float(mask.mean())
    if area < MIN_AREA:
        return None
    xs = np.nonzero(mask)[1]
    return float(xs.mean()), area

# ---------- Main ----------
try:
    with PiCamera() as cam:
        cam.resolution = (WIDTH, HEIGHT)
        cam.framerate = 20
        time.sleep(2)
        raw = PiRGBArray(cam, size=(WIDTH, HEIGHT))

        print("Hold target in the CENTER of the view... sampling in 5 s")
        time.sleep(5)

        color = None
        for i, frame in enumerate(cam.capture_continuous(raw,
format="rgb", use_video_port=True)):
            img = frame.array
            raw.truncate(0)
            if i == 10:
                color = sample_target(img)
                break

        print("Tracking color (R,G,B):", color.astype(int))
        if color.max() < 30:
            raise SystemExit("Frame too dark - uncover the lens / add light and rerun")

        last_seen = time.time()
        for frame in cam.capture_continuous(raw, format="rgb",
use_video_port=True):
            img = frame.array
            raw.truncate(0)

            result = find_target(img, color)
            if result is not None:
                last_seen = time.time()
                cx, area = result
                err = (cx - WIDTH / 2) / (WIDTH / 2)

                fwd = BASE_SPEED if area < TARGET_AREA - TOLERANCE else 0
                turn = 0 if abs(err) < DEADZONE else err * TURN_GAIN
                drive(fwd + turn, fwd - turn)
                print("err=%.2f area=%.2f fwd=%d turn=%.0f" % (err, area, fwd, turn))
            elif time.time() - last_seen > LOST_TIMEOUT:
                stop()

except KeyboardInterrupt:
    pass
finally:
    stop()
    l_pwm.stop()
    r_pwm.stop()
    GPIO.cleanup()