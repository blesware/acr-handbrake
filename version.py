"""
Version configuration file for ACR-Handbrake
Contains the centralized information of the application
"""

__version__ = "1.0.0"
__app_name__ = "ACR-Handbrake"
__description__ = "ARC Handbrake Emulator"
__author__ = "Blesware"

def get_version():
    """Returns the current version of the application"""
    return __version__

def get_app_name():
    """Returns the name of the application"""
    return __app_name__

def get_full_title():
    """Returns the full title of the application with version"""
    return f"{__app_name__} v{__version__}"

def get_author():
    """Returns the author of the application"""
    return __author__

def get_description():
    """Returns the description of the application"""
    return __description__