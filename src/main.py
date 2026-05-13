import os
import warnings
import sys
import traceback


# Configure the error shield BEFORE importing anything else
def early_silent_error_handler(exc_type, exc_value, exc_tb):
    """Escudo absoluto: Atrapa errores antes de que cx_Freeze reaccione"""
    if issubclass(exc_type, KeyboardInterrupt) or issubclass(exc_type, SystemExit):
        sys.__excepthook__(exc_type, exc_value, exc_tb)
        return

    error_name = exc_type.__name__
    error_message = str(exc_value)

    #  If it fails very early and the logger doesn't exist yet, write it to a base text file
    try:
        from src.utils.logger import logger
        logger.critical(f"Fatal error detected: [{error_name}] {error_message}")
    except:
        with open("fatal_crash.txt", "w") as f:
            f.write(f"CRASH: {error_name} - {error_message}")

    sys.exit(1)  # Force immediate and silent exit


# APPLY SHIELD IMMEDIATELY
sys.excepthook = early_silent_error_handler
# Block standard error output to prevent cx_Freeze from reading it
sys.stderr = open(os.devnull, 'w')

# Hide pygame welcome message and annoying warnings
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
warnings.filterwarnings("ignore", category=UserWarning)

# Now we can safely import our libraries
from src.gui.main_window import MainWindow
from src.utils.logger import logger
import version


def main():
    logger.info("========================================")
    logger.info(f"Starting {version.get_full_title()}")
    logger.info("========================================")

    try:
        app = MainWindow()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        app.mainloop()
    except Exception as e:
        logger.critical(f"Critical error in the application: {e}")
        sys.exit(1)
    finally:
        logger.info("========================================")
        logger.info(f"Execution finished")
        logger.info("========================================")


if __name__ == "__main__":
    main()