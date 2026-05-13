import customtkinter as ctk
import sys
import os
from src.core.joystick_reader import JoystickReader
from src.core.gamepad_emu import HandbrakeEmulator
from src.utils.config_manager import load_config, save_config
from src.utils.logger import logger
import version

# --- LANGUAGE DICTIONARY ---
LANGUAGES = {
    "ES": {
        "title": "ACR Handbrake Emulator",
        "lbl_port": "Selecciona tu Freno (Dispositivo USB):",
        "no_devices": "No se encontraron dispositivos",
        "btn_connect": "Conectar",
        "btn_disconnect": "Desconectar",
        "btn_calibrate": "Calibrar y Guardar",
        "lbl_pressure": "Presión del Freno:",
        "status_disconnected": "Desconectado",
        "status_invalid": "Selecciona un dispositivo válido",
        "status_connected": "Conectado a",
        "status_error": "Error al conectar",
        "status_pull": "¡Tira al máximo y suelta!",
        "status_saved": "Calibración Guardada",
        "created_by": "Creado por"
    },
    "EN": {
        "title": "ACR Handbrake Emulator",
        "lbl_port": "Select your Handbrake (USB Device):",
        "no_devices": "No devices found",
        "btn_connect": "Connect",
        "btn_disconnect": "Disconnect",
        "btn_calibrate": "Calibrate & Save",
        "lbl_pressure": "Brake Pressure:",
        "status_disconnected": "Disconnected",
        "status_invalid": "Select a valid device",
        "status_connected": "Connected to",
        "status_error": "Connection error",
        "status_pull": "Pull to max and release!",
        "status_saved": "Calibration Saved",
        "created_by": "Created by"
    }
}


def get_resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base_path, relative_path)


class MainWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(version.get_full_title())
        self.geometry("440x360")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        icon_path = get_resource_path(os.path.join("assets", "icon.ico"))
        if os.path.exists(icon_path):
            self.after(200, lambda: self.iconbitmap(icon_path))

        self.emulator = HandbrakeEmulator()
        self.device_reader = JoystickReader(update_callback=self.on_sensor_update)
        self.config = load_config()

        # Load default language (English if none is saved)
        self.lang = self.config.get("language", "EN")

        self._build_ui()
        self.update_texts()  # Apply initial language

    def _build_ui(self):
        # Language selector in the top right corner
        self.lang_switch = ctk.CTkComboBox(self, values=["EN", "ES"], width=60, height=28,
                                           command=self.change_language, state="readonly",
                                           fg_color="#D92121", border_color="#8B0000",
                                           button_color="#8B0000", button_hover_color="#550000",
                                           dropdown_hover_color="#8B0000", font=("Arial", 12, "bold"))
        self.lang_switch.set(self.lang)
        self.lang_switch.place(relx=0.95, y=25, anchor="ne")

        self.lbl_title = ctk.CTkLabel(self, text="", font=("Arial", 20, "bold"))
        self.lbl_title.pack(pady=(25, 10))

        self.lbl_port = ctk.CTkLabel(self, text="")
        self.lbl_port.pack(pady=(5, 0))

        self.port_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.port_frame.pack(pady=5)

        devices = self.device_reader.get_available_devices()

        self.combo_ports = ctk.CTkComboBox(self.port_frame, values=devices if devices else [""], width=200,
                                           state="readonly")
        self.combo_ports.pack(side="left", padx=(0, 10))

        self.btn_refresh = ctk.CTkButton(self.port_frame, text="↻", width=30,
                                         command=self.refresh_ports,
                                         fg_color="#D92121", hover_color="#8B0000",
                                         text_color_disabled="#555555",
                                         font=("Arial", 20, "bold"))
        self.btn_refresh.pack(side="left")

        last_port = self.config.get("last_com_port", "")
        if last_port in self.combo_ports.cget("values"):
            self.combo_ports.set(last_port)

        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.pack(pady=15)

        self.btn_connect = ctk.CTkButton(self.btn_frame, text="", width=120,
                                         command=self.toggle_connection,
                                         fg_color="#D92121", hover_color="#8B0000",
                                         font=("Arial", 12, "bold"))
        self.btn_connect.pack(side="left", padx=10)

        self.btn_calibrate = ctk.CTkButton(self.btn_frame, text="", width=120,
                                           command=self.calibrate, state="disabled",
                                           fg_color="#333333", text_color_disabled="#555555",
                                           font=("Arial", 12, "bold"))
        self.btn_calibrate.pack(side="left", padx=10)

        self.lbl_pressure = ctk.CTkLabel(self, text="")
        self.lbl_pressure.pack(pady=(5, 0))

        self.progress_bar = ctk.CTkProgressBar(self, width=250, fg_color="#333333", progress_color="#D92121")
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=5)

        self.lbl_percent = ctk.CTkLabel(self, text="0%", font=("Arial", 12))
        self.lbl_percent.pack(pady=(0, 5))

        self.lbl_status = ctk.CTkLabel(self, text="", text_color="gray")
        self.lbl_status.pack(pady=(5, 0))

        self.lbl_footer = ctk.CTkLabel(self, text="", text_color="gray", font=("Arial", 10))
        self.lbl_footer.pack(pady=(10, 0))

    def change_language(self, new_lang):
        """Executes when toggling the EN/ES switch"""
        self.lang = new_lang
        self.config["language"] = self.lang
        save_config(self.config)
        self.update_texts()

        # If connected, update the status label dynamically
        if self.device_reader.is_running:
            t = LANGUAGES[self.lang]
            device = self.combo_ports.get()
            clean_device = device.split(':')[1].strip() if ':' in device else device
            self.lbl_status.configure(text=f"{t['status_connected']} {clean_device}")

    def update_texts(self):
        """Updates all interface texts according to the current language"""
        t = LANGUAGES[self.lang]

        self.lbl_title.configure(text=t["title"])
        self.lbl_port.configure(text=t["lbl_port"])
        self.btn_calibrate.configure(text=t["btn_calibrate"])
        self.lbl_pressure.configure(text=t["lbl_pressure"])
        self.lbl_footer.configure(text=f"{t['created_by']} {version.get_author()} | {version.get_full_title()}")

        # Dynamic texts
        if not self.device_reader.is_running:
            self.btn_connect.configure(text=t["btn_connect"])
            self.lbl_status.configure(text=t["status_disconnected"])
        else:
            self.btn_connect.configure(text=t["btn_disconnect"])

        # Update combobox if it says "No devices found"
        current_val = self.combo_ports.get()
        if current_val in [LANGUAGES["ES"]["no_devices"], LANGUAGES["EN"]["no_devices"], ""]:
            self.combo_ports.set(t["no_devices"])
            self.combo_ports.configure(values=[t["no_devices"]])

    def refresh_ports(self):
        t = LANGUAGES[self.lang]
        devices = self.device_reader.get_available_devices()
        if not devices:
            self.combo_ports.configure(values=[t["no_devices"]])
            self.combo_ports.set(t["no_devices"])
        else:
            self.combo_ports.configure(values=devices)
            self.combo_ports.set(devices[0])

    def toggle_connection(self):
        t = LANGUAGES[self.lang]
        if not self.device_reader.is_running:
            device = self.combo_ports.get()
            if not device or device == t["no_devices"]:
                self.lbl_status.configure(text=t["status_invalid"], text_color="red")
                return

            saved_cal = self.config.get("calibration", {})
            success, msg = self.device_reader.connect(device, saved_cal)

            if success:
                self.combo_ports.configure(state="disabled")
                self.btn_refresh.configure(state="disabled", fg_color="#333333")

                self.btn_connect.configure(text=t["btn_disconnect"], fg_color="#333333", hover_color="#1A1A1A")
                self.btn_calibrate.configure(state="normal", fg_color="#D92121", hover_color="#8B0000")

                clean_device = device.split(':')[1].strip() if ':' in device else device
                self.lbl_status.configure(text=f"{t['status_connected']} {clean_device}", text_color="green")

                self.config["last_com_port"] = device
                save_config(self.config)
            else:
                self.lbl_status.configure(text=t["status_error"], text_color="red")
        else:
            self.device_reader.disconnect()
            self.emulator.release()
            self.progress_bar.set(0)
            self.lbl_percent.configure(text="0%")

            # RETURN TO READONLY UPON DISCONNECTING
            self.combo_ports.configure(state="readonly")
            self.btn_refresh.configure(state="normal", fg_color="#D92121", hover_color="#8B0000")

            self.btn_connect.configure(text=t["btn_connect"], fg_color="#D92121", hover_color="#8B0000")
            self.btn_calibrate.configure(state="disabled", fg_color="#333333")
            self.lbl_status.configure(text=t["status_disconnected"], text_color="gray")

    def calibrate(self):
        t = LANGUAGES[self.lang]
        if self.device_reader.calibrate():
            self.lbl_status.configure(text=t["status_pull"], text_color="orange")
            self.after(3000, self.save_calibration)

    def save_calibration(self):
        t = LANGUAGES[self.lang]
        cal_data = self.device_reader.get_calibration_data()
        self.config["calibration"] = cal_data
        save_config(self.config)
        self.lbl_status.configure(text=t["status_saved"], text_color="green")

    def on_sensor_update(self, float_value):
        self.emulator.set_handbrake_value(float_value)
        percent_int = int(float_value * 100)
        self.after(0, lambda: self.progress_bar.set(float_value))
        self.after(0, lambda: self.lbl_percent.configure(text=f"{percent_int}%"))

    def on_closing(self):
        logger.info("Closing application safely...")
        self.device_reader.disconnect()
        self.quit()
        self.destroy()