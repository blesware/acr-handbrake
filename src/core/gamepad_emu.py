import vgamepad as vg
from src.utils.logger import logger


class HandbrakeEmulator:
    def __init__(self):
        """Initializes the virtual Xbox 360 controller."""
        self.gamepad = None
        self.driver_installed = False
        try:
            self.gamepad = vg.VX360Gamepad()
            self.gamepad.reset()
            self.gamepad.update()
            self.driver_installed = True
            logger.info("Virtual Xbox 360 controller initialized successfully.")
        except Exception as e:
            # If it throws the VIGEM_ERROR_BUS_NOT_FOUND error, we catch it here
            self.driver_installed = False
            logger.error(f"Error initializing vgamepad (ViGEmBus driver likely missing): {e}")

    def set_handbrake_value(self, value_float):
        if not self.driver_installed or not self.gamepad:
            return  # Do nothing if the driver is missing

        safe_value = max(0.0, min(1.0, value_float))
        self.gamepad.left_trigger_float(value_float=safe_value)
        self.gamepad.update()

    def release(self):
        if not self.driver_installed or not self.gamepad:
            return

        self.gamepad.reset()
        self.gamepad.update()
        logger.info("Virtual controller turned off/reset.")