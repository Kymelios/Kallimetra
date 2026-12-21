import json
from types import SimpleNamespace
from src.persistence.data_manager import DataManager

RECT_DATA = {"left": 10, "top": 10, "right": 10, "bottom": 10,
        "center_x": 10, "center_y": 10, "width": 10, "height": 10}
POINT_DATA = {"center_x": 10, "center_y": 10}

def fake_settings(folder):
    """Stub that replaces SettingsManager for DataManager that only needs output_file_path."""
    return SimpleNamespace(output_file_path=str(folder))


def read_json_file(folder):
    return json.loads((folder / "coords.json").read_text(encoding="utf-8"))


def test_add_selected_data_to_json(tmp_path):
    data_manager = DataManager(fake_settings(tmp_path))

    data_manager.add_data("Rect", RECT_DATA)

    assert "Rect_1" in data_manager._records 
    assert read_json_file(tmp_path) == {"Rect_1": RECT_DATA}


def test_counting_continues_with_different_selection_types(tmp_path):
    data_manager = DataManager(fake_settings(tmp_path))

    data_manager.add_data("Rect", RECT_DATA)
    data_manager.add_data("Point", POINT_DATA)
    
    assert list(read_json_file(tmp_path)) == ["Rect_1", "Point_2"]


def test_change_output_path_to_start_clean_selection(tmp_path):
    folder_1 = tmp_path / "1"
    folder_2 = tmp_path / "2"

    settings_manager = fake_settings(folder_1)
    data_manager = DataManager(settings_manager)
    data_manager.add_data("Rect", RECT_DATA)

    settings_manager.output_file_path = str(folder_2)
    data_manager.add_data("Point", POINT_DATA)

    assert "Point_1" in data_manager._records 
    assert read_json_file(folder_2) == {"Point_1": POINT_DATA}
    assert read_json_file(folder_1) == {"Rect_1": RECT_DATA} 


def test_same_output_path_keeps_counting_data_without_clear(tmp_path):
    settings_manager = fake_settings(tmp_path)
    data_manager = DataManager(settings_manager)
    data_manager.add_data("Rect", RECT_DATA)

    settings_manager.output_file_path = str(tmp_path)
    data_manager.add_data("Point", POINT_DATA)

    assert list(read_json_file(tmp_path)) == ["Rect_1", "Point_2"]