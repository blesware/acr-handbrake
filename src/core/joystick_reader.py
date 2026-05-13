import pygame
import threading
import time
from src.utils.logger import logger


class JoystickReader:
    def __init__(self, update_callback):
        self.is_running = False
        self.read_thread = None
        self.update_callback = update_callback
        self.joystick = None

        self.baselines = []
        self.max_ranges = []
        self.best_axis = 0

        pygame.init()
        pygame.joystick.init()

    @staticmethod
    def get_available_devices():
        # Clear the cache and scan to force USB scanning
        pygame.joystick.quit()
        pygame.joystick.init()

        count = pygame.joystick.get_count()
        devices = []
        for i in range(count):
            try:
                joy = pygame.joystick.Joystick(i)
                name = joy.get_name().lower()
                if "xbox" not in name and "xinput" not in name and "virtual" not in name:
                    devices.append(f"{i}: {joy.get_name()}")
            except Exception:
                pass
        return devices

    def connect(self, device_string, saved_calibration=None):
        """Connects to the joystick and initializes the calibration values"""
        try:
            joy_id = int(device_string.split(":")[0])
            self.joystick = pygame.joystick.Joystick(joy_id)
            self.joystick.init()

            for _ in range(5):
                pygame.event.pump()
                time.sleep(0.01)

            self.num_axes = self.joystick.get_numaxes()

            if saved_calibration and len(saved_calibration.get("baselines", [])) == self.num_axes:
                self.baselines = saved_calibration["baselines"]
                self.max_ranges = saved_calibration["max_ranges"]
                self.best_axis = saved_calibration.get("best_axis", 0)
                logger.info("Calibration loaded from configuration")
            else:
                # Automatic initial calibration
                self.baselines = [self.joystick.get_axis(i) for i in range(self.num_axes)]
                self.max_ranges = [0.01] * self.num_axes

            self.is_running = True
            self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
            self.read_thread.start()

            return True, "Connected successfully"
        except Exception as e:
            return False, f"Error connecting: {str(e)}"

    def calibrate(self):
        """Resets the base calibration to the current position"""
        if self.joystick:
            pygame.event.pump()
            self.baselines = [self.joystick.get_axis(i) for i in range(self.num_axes)]
            self.max_ranges = [0.01] * self.num_axes
            logger.info("Calibration reset to current position")
            return True
        return False

    def get_calibration_data(self):
        """Returns the calibration data for saving"""
        return {
            "baselines": self.baselines,
            "max_ranges": self.max_ranges,
            "best_axis": self.best_axis
        }

    def disconnect(self):
        self.is_running = False
        if self.read_thread:
            self.read_thread.join(timeout=1.0)
        if self.joystick:
            self.joystick.quit()

    def _read_loop(self):
        while self.is_running and self.joystick:
            pygame.event.pump()
            try:
                max_deviation = 0.0
                current_best_axis = self.best_axis

                for i in range(self.num_axes):
                    current_val = self.joystick.get_axis(i)
                    deviation = abs(current_val - self.baselines[i])

                    if deviation > self.max_ranges[i]:
                        self.max_ranges[i] = deviation

                    if deviation > max_deviation:
                        max_deviation = deviation
                        current_best_axis = i

                self.best_axis = current_best_axis

                if max_deviation > 0.02:
                    float_val = max_deviation / self.max_ranges[self.best_axis]
                else:
                    float_val = 0.0

                self.update_callback(min(1.0, float_val))

            except Exception as e:
                self.is_running = False
                break

            time.sleep(0.01)