import json
from pathlib import Path
from src.persistence.settings_manager import SettingsManager

# This needs to be improved
def add_selected_data_to_json(data, type_selection_name, selection_data):
    """Add a captured selection to data and save it to the configured JSON file.

    1. data: Existing coordinate records loaded from storage
    2. type_selection_name: Selection mode identifier
    3. selection_data: Captured coordinates/bounding box values from the draw pad
    """
    
    file_output_path = Path(SettingsManager().get_output_file_path)
    file_name = "coords.json"

    count = len(data) + 1

    data[f"{type_selection_name}_{count}"] = selection_data.copy()
    
    with open(file_output_path / file_name, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=3)
