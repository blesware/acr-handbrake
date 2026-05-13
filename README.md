# ACR-Handbrake Emulator

A lightweight, open-source emulator designed to solve compatibility issues with generic handbrakes (USB/Arduino) in **Assetto Corsa Rally** (*Assetto Corsa Rally is a registered trademark of Kunos Simulazioni*).

Assetto Corsa Rally often ignores generic analog axes (such as the *Rudder* axis). This program reads your physical handbrake and instantly translates it into a **virtual Xbox 360 controller trigger**, which the game detects natively.

## Key Features
- **No Arduino flashing required!** Works with your handbrake's original factory code.
- **Smart Dynamic Calibration:** Eliminates deadzones and reads the true 0% to 100% of your hardware.
- **Auto-Save:** Remembers your device and calibration so you don't have to configure it every time.
- **Low resource usage:** Optimized background execution to avoid affecting your simulator's FPS.

## Installation and Usage (For Players)

Just follow these steps:

1. Go to the **[Releases]** section in this repository and download the `ACR-Handbrake.zip` file.
2. *(First time only)*: This program requires the standard **Nefarius ViGEmBus** driver to simulate the Xbox controller. You will find the driver installer (`ViGEmBus_Setup.exe`) included inside the application folder. Please run it and complete the installation before using the emulator.
3. Extract the contents into any folder on your PC and run `ACR-Handbrake.exe`.
4. Plug in your USB handbrake and press the **↻** button in the program.
5. Select your handbrake from the list and click **Connect**.
6. **To calibrate:** Click "Calibrate & Save", pull your handbrake to the maximum once and release.

### Configuration in Assetto Corsa Rally
1. With the program saying "Connected", launch the game.
2. Go to the controls settings and make sure you are on the **Controller** tab (Even if you are using a steering wheel, the handbrake must be mapped in the Controller tab to be detected).
3. Click to assign the Handbrake.
4. Pull your physical handbrake. The game will detect it as a `Z-Axis` or `Trigger` axis. Time to drift!

## For Developers

If you want to modify the code, the project is structured using `customtkinter`, `pygame`, and `vgamepad`.

**Requirements:**
- Python 3.12+
- Virtual environment (recommended)

**Installation:**
```bash
  git clone https://github.com/blesware/acr-handbrake.git
  cd ACR-Handbrake
  pip install -r requirements.txt
```

**Execution:**
```bash
  python src/main.py
```

**Compile to .exe: (Run as administrator required)**
```bash
  python setup.py build
```

## License
This project is licensed under the MIT License. See the `LICENSE` file for more details.

## Acknowledgments
Created by the community for the simracing community. If you found it useful, don't forget to give this repository a ⭐!