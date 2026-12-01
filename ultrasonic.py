import time
import RPi.GPIO as GPIO

trigger = 20
echo = 21

GPIO.setmode(GPIO.BCM)
GPIO.setup(trigger,GPIO.OUT)
GPIO.setup(echo,GPIO.IN)

def range_check():
    GPIO.output(trigger, True)
    time.sleep(0.00001)
    GPIO.output(trigger, False)
    while GPIO.input(echo) == False:
        start_timer = time.time()
    while GPIO.input(echo) == True:
        stop_timer = time.time()
        
    elapsed_time = stop_timer-start_timer
    distance = (elapsed_time * 34300)/2
    return distance

try:
    while True:
        distance = range_check()
        print('%.1f' % distance)
        time.sleep(.25)

except KeyboardInterrupt:
    GPIO.cleanup()
