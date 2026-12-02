# RoboDog 🐕🤖
 
A Raspberry Pi 3 Model B robot dog. The final version (`BuckFinal.py`) is driven with an IR remote and shows an animation on an OLED display. An earlier version (`RoboDog.py`) follows a colored object using its camera.
 
The final robot program is **`BuckFinal.py`**. It adds **IR remote control** and an **OLED animation** on top of the robot hardware. `RoboDog.py` is the earlier camera-tracking version, and all other Python files are individual hardware tests used to check each part of the robot before putting everything together.
 
---
 
## Demo Videos
 
| Video | Link |
|---|---|
| RoboDog showcase | [YouTube Short](https://youtube.com/shorts/jUHPRVybgXw?feature=share) |
| Camera, range sensor and other component tests | [YouTube Short](https://youtube.com/shorts/4bJH1lzZak0?feature=share) |
| Animation test on the OLED SSD1306 | [YouTube](https://youtu.be/mebkQjtY5DA?si=WcyRvZk_fiEBqQJS) |
| BuckFinal RoboDog test with remote | [YouTube Short]([https://youtube.com/shorts/4bJH1lzZak0?feature=share](https://youtube.com/shorts/cfS1Syxj7SE?feature=share)) |
| Google Drive folder (all videos) | [Google Drive](https://drive.google.com/drive/folders/1XY7ihgBFY6VmEdAXgBFSOR2ReUOOfze9?usp=drive_link) |
 
---
 
## Hardware Used
 
### On the robot
 
- Raspberry Pi 3 Model B
- Adafruit T-Cobbler Plus
- DC motors
- Arducam (Raspberry Pi camera)
- Ultrasonic range sensor
- Infrared line sensor
- Infrared object (obstacle) sensor
- Battery pack: 6 x AA batteries
- Speaker
- OLED display (SSD1306, 128x64, I2C)
- IR receiver
- IR remote controller
- Long male-to-male jumper wires
- Short male-to-male jumper wires
- Long male-to-female jumper wires
### Used for setup and development
 
- Keyboard
- TV (used as the monitor for the Raspberry Pi)
- HDMI cable
- Ethernet cable
- VNC server (to connect from a laptop to the Raspberry Pi remotely)
> **Note:** A Raspberry Pi 5 was used for a different project. This robot runs on the **Raspberry Pi 3 Model B**.
 
---
 
## Files
 
| File | Purpose |
|---|---|
| `BuckFinal.py` | **Final program.** Remote-controlled robot dog with OLED animation. |
| `RoboDog.py` | Earlier version. Color-tracking, object-following robot. |
| `motor_test.py` | Basic motor test: on/off only, no speed control. |
| `motor_fwd_rev.py` | Motor test with PWM speed control, forward and reverse. |
| `ultrasonic.py` | Ultrasonic range sensor test (prints distance in cm). |
| `infrared_sensor_test.py` | Tests the infrared line and obstacle sensors (detect = LOW). |
| `level_shifter_test.py` | Checks which sensor pins read HIGH, used to verify signals through the level shifter. |
| `Cameratest.py` | Camera test: measures brightness and saves a photo. |
| `audio_test.py` | Speaker test: plays a WAV file through the Pi's audio output. |
| `animation.ino` | Animation data (frames as byte arrays) for the OLED. It was first tested on an Arduino, then reused on the Raspberry Pi. Needed by `displayTest2.py` and `BuckFinal.py`. |
| `displayTest.py` | OLED test: shows text and smiley faces on the SSD1306 display. |
| `displayTest2.py` | OLED test: plays the animation frames from `animation.ino` on the display. |
 
---
 
## Pin Map (BCM numbering)
 
### Motors
 
| Function | Left motor | Right motor |
|---|---|---|
| Enable (PWM) | GPIO 13 | GPIO 12 |
| Forward | GPIO 19 | GPIO 24 |
| Reverse | GPIO 26 | GPIO 23 |
 
### Sensors
 
| Sensor | GPIO |
|---|---|
| Right line sensor | 4 |
| Right obstacle sensor | 17 |
| Left line sensor | 27 |
| Left obstacle sensor | 22 |
| Ultrasonic trigger | 20 |
| Ultrasonic echo | 21 |
 
### Pins used by each program
 
| Program | GPIOs used |
|---|---|
| `BuckFinal.py` | Motors: 13, 19, 26 (left) and 12, 24, 23 (right). OLED on I2C (2, 3). IR receiver on 25 (via LIRC). |
| `RoboDog.py` | Motors: 13, 19, 26 (left) and 12, 24, 23 (right). Camera on the CSI port. |
| `displayTest.py`, `displayTest2.py` | OLED on I2C (2, 3) only. |
| `ultrasonic.py` | 20 (trigger), 21 (echo) |
| `infrared_sensor_test.py`, `level_shifter_test.py` | 4, 17, 27, 22 (plus 21 for the ultrasonic echo) |
| `audio_test.py` | 18 |
 
### Other
 
| Part | Connection |
|---|---|
| Speaker | GPIO 18 (switched to ALT5 for audio, then back to input) |
| OLED display (SSD1306) | I2C bus: SDA (GPIO 2), SCL (GPIO 3), 3.3V and GND. No reset pin is used (`rst=None` in the code). |
| IR receiver | Signal pin on **GPIO 25**. Read through LIRC (`/var/run/lirc/lircd`). |
| Camera | Pi camera (CSI) port |
 
---
 
## Final Program: `BuckFinal.py`
 
This is the final version of the robot dog. It is driven by an **IR remote controller** instead of the camera, and it plays an **animation on the OLED display**.
 
### How it works
 
1. **Motors:** same pins and PWM setup as `RoboDog.py`, at `SPEED = 60`.
2. **OLED:** the SSD1306 display is started and the animation frames are loaded from `animation.ino` (frames named `frameN[] = { 0x.. }`, each 128x64 pixels).
3. **IR remote:** the IR receiver is wired to GPIO 25. The program connects to the LIRC socket at `/var/run/lirc/lircd` and waits for button presses.
4. **Main loop:** each button press triggers an action. Movement is a short burst (`MOVE_TIME = 0.3` seconds), after which the motors stop automatically.
5. **Exit:** press OK, or `Ctrl+C`. The motors stop, the display is cleared and the GPIO pins are cleaned up.
### Remote button map
 
| Button | Action |
|---|---|
| `BTN_1` | Start the OLED animation |
| `BTN_8` | Forward |
| `BTN_2` | Back |
| `BTN_4` | Turn left |
| `BTN_6` | Turn right |
| `BTN_OK` | Exit the program |
| Any other button | Stops the animation and motors, and clears the display |
 
### Running it
 
Make sure `animation.ino` is in the same folder and LIRC is running with the IR receiver on GPIO 25, then:
 
```bash
python3 BuckFinal.py
```
 
Demo video: *BuckFinal RoboDog test with remote: link coming soon.*
 
---
 
## Earlier Program: `RoboDog.py`
 
RoboDog uses the camera and simple color matching, with no machine learning.
 
### How it works
 
1. **Startup:** the camera starts at 160x128 and 20 fps, then waits for exposure to settle.
2. **Color sampling:** after a 5 second countdown, the robot samples the average color of a small patch in the **center** of the frame. Hold the target object there.
3. **Safety check:** if the sampled color is too dark (the lens is covered or there is not enough light), the program exits with a message.
4. **Tracking loop:** every frame, it finds all pixels close to the sampled color (within `COLOR_TOL` on each RGB channel).
   - If the matching area is too small (below `MIN_AREA`), the target is considered not visible.
   - Otherwise it calculates the horizontal position of the target (`err`, from -1 on the left to +1 on the right) and how much of the frame it fills (`area`).
5. **Driving:**
   - **Steering:** the robot turns toward the target. Small errors inside the `DEADZONE` are ignored to prevent wobbling.
   - **Distance:** the robot drives forward while the target looks small (far away) and stops moving forward once it fills enough of the frame.
6. **Lost target:** if the target is not seen for more than `LOST_TIMEOUT` seconds, the motors stop.
7. **Exit:** press `Ctrl+C`. The motors are stopped and the GPIO pins are cleaned up.
### Tuning values
 
| Setting | Value | Meaning |
|---|---|---|
| `WIDTH`, `HEIGHT` | 160, 128 | Camera resolution (small for speed) |
| `BASE_SPEED` | 60 | Forward speed (% PWM duty cycle) |
| `TURN_GAIN` | 50 | How strongly it steers toward the target |
| `DEADZONE` | 0.10 | Ignore small steering errors |
| `COLOR_TOL` | 40 | Color match tolerance per RGB channel |
| `MIN_AREA` | 0.01 | Minimum fraction of the frame to count as "seen" |
| `TARGET_AREA` | 0.15 | Desired size of the target in the frame (how close to get) |
| `TOLERANCE` | 0.05 | Stop moving forward once the target reaches `TARGET_AREA - TOLERANCE` |
| `LOST_TIMEOUT` | 1.0 s | Time without seeing the target before stopping |
 
### Running it
 
```bash
python3 RoboDog.py
```
 
Wait for the "Hold target in the CENTER of the view" message, hold the object in the middle of the camera view, and wait about 5 seconds. Then move the object around and the robot will follow.
 
---
 
## Test Files
 
### `motor_test.py`
Turns both motors fully on, with no speed control. It runs both motors forward for 1 second, stops, runs both in reverse for 1 second, then stops. This is the first check that the wiring and motor driver are correct.
 
### `motor_fwd_rev.py`
The same forward/reverse test, but with PWM on the enable pins (1 kHz, 99% duty cycle) and 2 seconds per move. This confirms that speed control works, which `RoboDog.py` relies on.
 
### `ultrasonic.py`
Sends a 10 µs pulse on the trigger pin (GPIO 20), times how long the echo pin (GPIO 21) stays high, and converts that to distance in centimeters using the speed of sound (34300 cm/s, halved for the round trip). It prints a reading four times per second.
 
### `infrared_sensor_test.py`
Reads the two infrared line sensors and two infrared obstacle sensors. These sensors pull the pin **LOW** when they detect something, so the script prints which sensor sees a black line or an object. It also reports if the ultrasonic echo pin is high.
 
### `level_shifter_test.py`
The same pins as the infrared test, but it reports when a pin reads **HIGH**. This was used to check whether sensor signals were reaching the Pi correctly through the level shifter.
 
### `Cameratest.py`
Starts the camera at 640x480, takes a frame, and prints its mean brightness (useful for checking the lens is not covered). It then saves `test.jpg` so the image can be checked.
 
### `displayTest.py`
Starts the SSD1306 OLED (128x64) and draws text in FreeSans 18 pt: "Hello from", "Rojina", and a row of smiley faces. It keeps redrawing until `Ctrl+C`, then clears the display. Use it to confirm the I2C wiring and display work.
 
### `displayTest2.py`
Reads the animation frames from `animation.ino`, converts each one into a 128x64 1-bit image and loops them on the display at about 94 ms per frame. It prints how many frames were loaded and clears the display on `Ctrl+C`. This is the same animation code used in `BuckFinal.py`.
 
### `animation.ino`
This file holds the OLED animation. Each frame is stored as a 128x64 byte array (`frameN[] = { 0x.. }`). It was first tested and shown on an **Arduino**, and then reused on the Raspberry Pi: `displayTest2.py` and `BuckFinal.py` read the frames straight out of this file, so it must be in the same folder as those scripts. Video of the animation running on the SSD1306 OLED: [YouTube](https://youtu.be/mebkQjtY5DA?si=WcyRvZk_fiEBqQJS).
 
### `audio_test.py`
Switches GPIO 18 to its audio function (ALT5) with the `gpio` command, plays `/home/pi/hello_42.wav` with `aplay`, then returns the pin to a normal input.
 
---
 
## Why the Arduino Was Not Used
 
The original plan was to use an **Arduino** to handle the low-level hardware (motors and sensors) and talk to the Raspberry Pi. This did not work out.
 
The Arduino runs on **5V** logic, while the Raspberry Pi GPIO pins are **3.3V only**, so a **level shifter** was needed between them to protect the Pi. The level shifter **stopped working**, which meant the Arduino and the Raspberry Pi could no longer communicate safely. Connecting the two directly without a working level shifter risks damaging the Pi, so that was not an option.
 
The Arduino was still useful for one thing: the OLED animation in `animation.ino` was first tested on it before being reused on the Raspberry Pi.
 
As a result, the Arduino was dropped as the robot controller and the Raspberry Pi now controls the motors, sensors, camera, OLED display, IR receiver and speaker directly through its own GPIO pins. `level_shifter_test.py` was written to diagnose this problem.
 
---
 
## Software Requirements
 
- Raspberry Pi OS on a Raspberry Pi 3 Model B
- Python 3
- `RPi.GPIO`
- `numpy`
- `picamera` (the legacy camera library; the camera must be enabled in the Pi settings)
- `Adafruit_SSD1306` and `Pillow` (OLED display)
- LIRC (IR receiver and remote, used by `BuckFinal.py`)
- `wiringpi` / the `gpio` command (only for `audio_test.py`)
- `aplay` (ALSA, for audio playback)
Install the Python packages:
 
```bash
sudo apt update
sudo apt install python3-rpi.gpio python3-numpy python3-picamera
```
 
> The `picamera` library only works with the legacy camera stack. It is not supported on the Raspberry Pi 5 or on newer Raspberry Pi OS versions that use `libcamera`.
 
---
 
## Quick Start
 
1. Wire everything up using the pin map above.
2. Test each part on its own, in this order:
   1. `python3 motor_test.py`
   2. `python3 motor_fwd_rev.py`
   3. `python3 ultrasonic.py`
   4. `python3 infrared_sensor_test.py`
   5. `python3 Cameratest.py`
   6. `python3 audio_test.py`
   7. `python3 displayTest.py`
   8. `python3 displayTest2.py`
3. Run the final program:
```bash
python3 BuckFinal.py
```
4. Use the remote to drive the robot (see the button map). Press `OK` or `Ctrl+C` to stop.
To run the earlier camera-tracking version instead, use `python3 RoboDog.py`.
 
 
# RoboDog: Project Reflection
 
## Overview
 
For this project I built RoboDog, a small robot dog that runs on a Raspberry Pi 3 Model B with DC motors, an Arducam, a set of sensors (ultrasonic, infrared line and infrared object), an SSD1306 OLED display and an IR receiver with a remote controller.
 
The project went through two versions. The first, `RoboDog.py`, samples the color of an object held in front of the camera, then steers toward it and stops when it is close enough. The final version, `BuckFinal.py`, is driven by an IR remote controller and plays an animation on the OLED display.
 
Along the way I wrote a separate test script for each part of the robot (motors, range sensor, infrared sensors, camera, speaker, level shifter and OLED display) so I could confirm every component worked before combining them.
 
## What Went Well
 
- **Testing one part at a time.** Writing small test files for the motors, sensors, camera, speaker and display made problems much easier to find. When something failed, I already knew which part to look at.
- **The color tracking works with simple code.** I expected that following an object would need something complicated, but comparing pixel colors against a sampled color and finding the center of the matches was enough to steer the robot.
- **Tuning values in one place.** Keeping settings like speed, turn gain, deadzone and color tolerance at the top of `RoboDog.py` made it quick to adjust how the robot behaved without rewriting the logic.
- **Remote control and animation.** The final robot responds to the IR remote with short, controlled movements, and the OLED animation plays smoothly. Testing the animation on an Arduino first and then reusing `animation.ino` on the Pi saved time.
- **Safe shutdown.** The programs stop the motors and clean up the GPIO pins when they exit, so the robot does not keep driving after the program ends.
## What Went Wrong: The Arduino and Level Shifter
 
My original plan was to use an Arduino alongside the Raspberry Pi. The Arduino runs on 5V logic and the Raspberry Pi's GPIO pins only tolerate 3.3V, so the two needed a level shifter between them. The level shifter stopped working, so the Arduino and the Pi could no longer communicate safely. Connecting them directly could have damaged the Pi, so I decided not to risk it.
 
I wrote `level_shifter_test.py` to check the signals reaching the Pi, but I could not get the setup working again. Instead of waiting on a replacement, I changed the design so the Raspberry Pi controls everything directly through its own GPIO pins.
 
This forced me to rethink the project, but the result was a simpler robot with fewer parts that could fail. It also taught me that logic voltage levels matter and are easy to overlook.
 
## Challenges
 
- **Voltage differences between boards.** Mixing 5V and 3.3V devices needs careful planning, and a single failed component can stop the whole design.
- **Lighting and color matching.** Tracking by color depends heavily on the lighting in the room. A color that matches well in one spot may not match in another, which is why the program samples the color fresh each time and has a tolerance setting.
- **Camera library limits.** The `picamera` library only works with the older camera stack, which is one reason I used the Raspberry Pi 3 Model B for this robot. I used a Raspberry Pi 5 for a different project.
- **Wiring.** With many jumper wires (long and short male-to-male, long male-to-female) and a T-Cobbler Plus, it was easy to mix up pins. A clear pin map became essential.
- **Setting up the IR remote and display.** The IR receiver needed LIRC to be configured, and the OLED animation had to be converted from Arduino byte arrays into images the Pi could display.
## What I Learned
 
- How to control DC motors from a Raspberry Pi, including using PWM to change speed.
- How to read digital sensors and why some (like the infrared sensors) report a detection as LOW rather than HIGH.
- How an ultrasonic sensor measures distance by timing an echo.
- How to capture camera frames in Python and process them with NumPy.
- How to show text and animations on an SSD1306 OLED display.
- How to read IR remote button presses through LIRC and use them to control the robot.
- Why level shifters are needed between 5V and 3.3V devices.
- That testing each component separately saves a lot of time during debugging.
## What I Would Do Differently
 
- Buy a spare level shifter, or choose a design that avoids needing one.
- Plan and label the wiring before building, instead of fixing it as I went.
- Add timeouts to the ultrasonic code so it cannot hang if no echo is received.
- Stop the robot immediately when the target disappears, rather than waiting for the timeout.
- Take photos and notes during the build so the documentation is easier to write.
## Future Improvements
 
- Combine both modes: let the remote switch between manual control and color-following.
- Use the ultrasonic and infrared object sensors so the robot stops or avoids obstacles while following or being driven.
- Use the speaker to make the robot bark when it locks onto a target or when a remote button is pressed.
- Use the line sensors to add a line-following mode.
- Improve color tracking with HSV color matching, or let the user re-pick the target color with a key press.
- Add more OLED animations and map them to other remote buttons.
- Revisit the Arduino idea with a working level shifter, or move to a newer camera library so the code can run on a Raspberry Pi 5.
## Final Thoughts
 
RoboDog did not end up the way I first planned, but I am pleased with the result. Losing the Arduino connection pushed me to simplify, and the final robot works with just the Raspberry Pi, a remote and an OLED face. The biggest takeaways were to test early, test small, and be ready to change the plan when a part fails.
 
