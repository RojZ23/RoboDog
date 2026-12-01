from picamera import PiCamera
from picamera.array import PiRGBArray
from time import sleep


with PiCamera() as cam:
    cam.resolution = (640, 480)
    sleep(2)
    with PiRGBArray(cam) as out:
        cam.capture(out, format="rgb")
        print("Mean brightness:", out.array.mean())
    cam.capture("test.jpg")
print("Saved test.jpg")