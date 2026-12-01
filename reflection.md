# RoboDog: Project Reflection

## Overview

For this project I built RoboDog, a small robot that follows a colored object using a camera. It runs on a Raspberry Pi 3 Model B with DC motors, an Arducam, and a set of sensors (ultrasonic, infrared line and infrared object). The main program, `RoboDog.py`, samples the color of an object held in front of the camera, then steers toward it and stops when it is close enough.

Along the way I wrote a separate test script for each part of the robot (motors, range sensor, infrared sensors, camera, speaker and level shifter) so I could confirm every component worked before combining them.

## What Went Well

- **Testing one part at a time.** Writing small test files for the motors, sensors, camera and speaker made problems much easier to find. When something failed, I already knew which part to look at.
- **The color tracking works with simple code.** I expected that following an object would need something complicated, but comparing pixel colors against a sampled color and finding the center of the matches was enough to steer the robot.
- **Tuning values in one place.** Keeping settings like speed, turn gain, deadzone and color tolerance at the top of `RoboDog.py` made it quick to adjust how the robot behaved without rewriting the logic.
- **Safe shutdown.** The program stops the motors and cleans up the GPIO pins when it exits, so the robot does not keep driving after the program ends.

## What Went Wrong: The Arduino and Level Shifter

My original plan was to use an Arduino alongside the Raspberry Pi. The Arduino runs on 5V logic and the Raspberry Pi's GPIO pins only tolerate 3.3V, so the two needed a level shifter between them. The level shifter stopped working, so the Arduino and the Pi could no longer communicate safely. Connecting them directly could have damaged the Pi, so I decided not to risk it.

I wrote `level_shifter_test.py` to check the signals reaching the Pi, but I could not get the setup working again. Instead of waiting on a replacement, I changed the design so the Raspberry Pi controls everything directly through its own GPIO pins.

This forced me to rethink the project, but the result was a simpler robot with fewer parts that could fail. It also taught me that logic voltage levels matter and are easy to overlook.

## Challenges

- **Voltage differences between boards.** Mixing 5V and 3.3V devices needs careful planning, and a single failed component can stop the whole design.
- **Lighting and color matching.** Tracking by color depends heavily on the lighting in the room. A color that matches well in one spot may not match in another, which is why the program samples the color fresh each time and has a tolerance setting.
- **Camera library limits.** The `picamera` library only works with the older camera stack, which is one reason I used the Raspberry Pi 3 Model B for this robot. I used a Raspberry Pi 5 for a different project.
- **Wiring.** With many jumper wires (long and short male-to-male, long male-to-female) and a T-Cobbler Plus, it was easy to mix up pins. A clear pin map became essential.

## What I Learned

- How to control DC motors from a Raspberry Pi, including using PWM to change speed.
- How to read digital sensors and why some (like the infrared sensors) report a detection as LOW rather than HIGH.
- How an ultrasonic sensor measures distance by timing an echo.
- How to capture camera frames in Python and process them with NumPy.
- Why level shifters are needed between 5V and 3.3V devices.
- That testing each component separately saves a lot of time during debugging.

## What I Would Do Differently

- Buy a spare level shifter, or choose a design that avoids needing one.
- Plan and label the wiring before building, instead of fixing it as I went.
- Add timeouts to the ultrasonic code so it cannot hang if no echo is received.
- Stop the robot immediately when the target disappears, rather than waiting for the timeout.
- Take photos and notes during the build so the documentation is easier to write.

## Future Improvements

- Use the ultrasonic and infrared object sensors so the robot stops or avoids obstacles while following.
- Use the speaker to make the robot bark when it locks onto a target.
- Use the line sensors to add a line-following mode.
- Improve color tracking with HSV color matching, or let the user re-pick the target color with a key press.
- Revisit the Arduino idea with a working level shifter, or move to a newer camera library so the code can run on a Raspberry Pi 5.

## Final Thoughts

RoboDog did not end up the way I first planned, but I am pleased with the result. Losing the Arduino connection pushed me to simplify, and the final robot works with just the Raspberry Pi. The biggest takeaways were to test early, test small, and be ready to change the plan when a part fails.

## Links

- [RoboDog showcase video](https://youtube.com/shorts/jUHPRVybgXw?feature=share)
- [Camera, range sensor and other component tests](https://youtube.com/shorts/4bJH1lzZak0?feature=share)
- [Google Drive folder](https://drive.google.com/drive/folders/1XY7ihgBFY6VmEdAXgBFSOR2ReUOOfze9?usp=drive_link)
