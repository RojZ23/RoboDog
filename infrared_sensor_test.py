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
        if GPIO.input(r_line) == False:
            print('Right Line Sensor Detects Black')
        elif GPIO.input(r_obs) == False:
            print('Right Obstacle Sensor Detects Object')
        elif GPIO.input(l_line) == False:
            print('Left Line Sensor Detects Black')
        elif GPIO.input(l_obs) == False:
            print('Left Obstacle Sensor Detects Object')
        elif GPIO.input(echo) == True:
            print('Echo High')
        time.sleep(0.5)
        
except KeyboardInterrupt:
    GPIO.cleanup()
