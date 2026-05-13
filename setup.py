import sys
from cx_Freeze import setup, Executable
import version

# Hide the console on Windows
base = None
if sys.platform == "win32":
    base = "Win32GUI"

# Include icon and installer
include_files = [
    "assets/",
    ("assets/ViGEmBus_Setup.exe", "ViGEmBus_Setup.exe")
]

# Exclude unnecessary modules that cause conflicts or WinError 5
excludes = [
    "unittest",
    "email",
    "http",
    "xml",
    "pydoc",
    "setuptools",
    "pkg_resources"
]

# Explicit required packages
packages = [
    "os",
    "sys",
    "json",
    "threading",
    "time",
    "tkinter",
    "customtkinter",
    "vgamepad",
    "pygame"
]

build_exe_options = {
    "packages": packages,
    "excludes": excludes,
    "include_files": include_files,
    "optimize": 1,
    "include_msvcr": False
}

executables = [
    Executable(
        script="src/main.py",
        base=base,  # This ensures it runs without a black console
        target_name=f"{version.get_app_name()}.exe",
        icon="assets/icon.ico"
    )
]

setup(
    name=version.get_app_name(),
    version=version.get_version(),
    description=version.get_description(),
    author=version.get_author(),
    options={"build_exe": build_exe_options},
    executables=executables
)