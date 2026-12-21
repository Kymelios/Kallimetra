import json
import sys
from pathlib import Path

# Bacause PyInstaller automatically injects sys.frozen to TRUE into the Python runtime when 
# building an executable, so it means when the app is running as a .exe, sets BASE_DIR to the folder where .exe lies.
# Otherwise running a normal Python script, sets BASE_DIR by stepping two folders up from the current .py file to reach project root.

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parents[2]

DEFAULT_CONFIG_PATH = BASE_DIR / "config" / "settings.json"
DEFAULT_OUTPUT_SAVE_PATH = BASE_DIR / "saved_coords"

DEFAULT_SETTINGS = {
    "screen_origin": "topLeft (0,0)",
    "output_file_path": f"{DEFAULT_OUTPUT_SAVE_PATH}",
}

class SettingsManager:
    def __init__(self):
        self._config_path = DEFAULT_CONFIG_PATH
        self._config_data: dict = DEFAULT_SETTINGS.copy()
        self._load_json_settings()

    @property
    def screen_origin(self) -> str:
        return self._config_data["screen_origin"]

    @property
    def output_file_path(self) -> str:
        return self._config_data["output_file_path"]

    def _load_json_settings(self) -> None:
        """ Loads JSON settings from exsiting file.

            If the config file or output directory does not exist, the program generates 
            file and folder with default settings.
        """
        try:
            with open(self._config_path, "r", encoding="utf-8") as f:
                self._config_data = json.load(f)

        except FileNotFoundError:
            self._config_path.parent.mkdir(parents=True, exist_ok=True)
            DEFAULT_OUTPUT_SAVE_PATH.mkdir(parents=True, exist_ok=True)
            with open(self._config_path, "w", encoding="utf-8") as file:
                json.dump(DEFAULT_SETTINGS, file, indent=3)

    def save(self, incoming_change) -> None:
        """Compare incoming settings changes against defaults and write them to JSON."""
        for key, value in incoming_change.items():
            if key in DEFAULT_SETTINGS:
                self._config_data[key] = value

        with open(self._config_path, "w", encoding="utf-8") as file:
            json.dump(self._config_data, file, indent=3)
