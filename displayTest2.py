import time
import re
import Adafruit_SSD1306
from PIL import Image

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

try:
        while True:
                for image in frames:
                        start = time.time()
                        disp.image(image)
                        disp.display()
                        wait = 0.094 - (time.time() - start)
                        if wait > 0:
                                time.sleep(wait)
except KeyboardInterrupt:
        disp.clear()
        disp.display()