import json
from pathlib import Path
from src.persistence.settings_manager import SettingsManager

class DataManager:
    def __init__(self, settings: SettingsManager, file_name: str = "coords.json"):
        self._settings_manager = settings
        self._file_name = file_name
        self._records: dict[str, dict] = {}
        self._records_dir: Path = self._output_dir_from_settings()

    def add_data(self, selection_type_name: str, selection_data: dict) -> None:
        """Add a captured selection to data and save it to the configured JSON file.

        1. selection_type_name: Selection mode identifier.
        2. selection_data: Captured coordinate values from the draw pad.
        """
        
        self._clear_old_data_if_output_dir_changed()

        data_counter = len(self._records) + 1
        
        key = f"{selection_type_name}_{data_counter}"
        self._records[key] = selection_data.copy()
        self._write_data()
        
    def _output_dir_from_settings(self) -> Path:
        """Return output directory Path from settings"""

        return Path(self._settings_manager.output_file_path)

    def _clear_old_data_if_output_dir_changed(self) -> None:
        """Clear old data if user changed output path in settings window"""

        current = self._output_dir_from_settings()
        if current != self._records_dir:
            self._records.clear()
            self._records_dir = current

    def _write_data(self) -> None:
        """Write collected data to the JSON file"""

        self._records_dir.mkdir(parents=True, exist_ok=True)
        with open(self._records_dir / self._file_name, "w", encoding="utf-8") as file:
            json.dump(self._records, file, indent=3)