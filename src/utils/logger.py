import logging
import logging.handlers
import threading
import queue
import os
import atexit
import sys
from datetime import datetime, timedelta


# Examples of how to use logs in the code
# logger.debug("This is a debug message")
# logger.info("The program has started correctly")
# logger.warning("This is a warning message")
# logger.error("An error occurred while loading the file")
# logger.critical("Critical error: the system cannot continue")

# Paths
def get_base_path() -> str:
    """
    Returns the root folder of the application:
    • If running as .exe (cx_Freeze) -> The folder where the .exe is located
    • If running in PyCharm -> The root of the project (ACR-Handbrake)
    """
    if getattr(sys, "frozen", False):  # Executable mode (.exe)
        return os.path.dirname(sys.executable)

    # Development mode: Go up 2 levels from src/utils/logger.py -> ACR-Handbrake/
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


base_path = get_base_path()
log_directory = os.path.join(base_path, "logs")  # Logs folder in the root
os.makedirs(log_directory, exist_ok=True)
log_file = os.path.join(log_directory, "app.log")

# Log cleanup
MAX_DAYS = 3  # keep only the last 3 days


def clean_old_logs(path: str, days: int = MAX_DAYS) -> None:
    """
    Keeps in *path* only entries whose timestamp is
    more recent than now - *days*. Tolerates mixed lines
    in UTF-8 and Windows-1252/Latin-1
    """
    if not os.path.exists(path):
        return

    cutoff = datetime.now() - timedelta(days=days)
    keep: list[bytes] = []

    # Read in binary
    with open(path, "rb") as f:
        for raw in f:
            try:
                # Decode: first utf-8, then latin-1
                try:
                    txt = raw.decode("utf-8")
                except UnicodeDecodeError:
                    txt = raw.decode("latin-1")

                ts_txt = txt.split(" - ")[0]  # 2025-08-28 00:39:15,123
                ts = datetime.strptime(ts_txt, "%Y-%m-%d %H:%M:%S,%f")
                if ts >= cutoff:
                    keep.append(raw)
            except Exception:
                # line without timestamp or weird format -> keep it
                keep.append(raw)

    # Overwrite in binary
    with open(path, "wb") as f:
        f.writelines(keep)


# Logger configuration
log_queue: queue.Queue[str] = queue.Queue()


class QueueHandler(logging.Handler):
    def __init__(self, q: queue.Queue[str]) -> None:
        super().__init__()
        self.q = q

    def emit(self, record: logging.LogRecord) -> None:
        try:
            self.q.put_nowait(self.format(record))
        except Exception as exc:
            print(f"Error queueing log: {exc}")


logger = logging.getLogger("AppLogger")
logger.setLevel(logging.DEBUG)

queue_handler = QueueHandler(log_queue)
queue_handler.setFormatter(logging.Formatter("%(asctime)s - %(levelname)s - %(message)s"))
logger.addHandler(queue_handler)


# Log writer thread
def _log_writer() -> None:
    clean_old_logs(log_file, days=MAX_DAYS)

    with open(log_file, "a", encoding="utf-8") as f:
        while True:
            msg = log_queue.get()
            if msg == "STOP":
                break
            f.write(msg + "\n")
            f.flush()


_log_thread = threading.Thread(target=_log_writer, daemon=True)
_log_thread.start()


# Graceful shutdown when exiting
@atexit.register
def _shutdown_logging() -> None:
    log_queue.put("STOP")
    _log_thread.join()