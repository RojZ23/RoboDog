import RPi.GPIO as GPIO
import time

pins = [4, 17, 27, 22, 21]
r_line = 4
r_obs = 17
l_line = 27
l_obs = 22
echo = 21

GPIO.setmode(GPIO.BCM)
GPIO.setup(pins, GPIO.IN, pull_up_down=GPIO.PUD_DOWN)

try:
    while True:
        if GPIO.input(r_line) == True:
            print('Right Line Sensor High')
        elif GPIO.input(r_obs) == True:
            print('Right Obstacle Sensor High')
        elif GPIO.input(l_line) == True:
            print('Left Line Sensor High')
        elif GPIO.input(l_obs) == True:
            print('Left Obstacle Sensor High')
        elif GPIO.input(echo) == True:
            print('Echo High')
        time.sleep(0.5)

except KeyboardInterrupt:
    GPIO.cleanup()
