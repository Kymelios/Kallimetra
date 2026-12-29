from PySide6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
    QFileDialog,
    QLineEdit
)
from src.persistence.settings_manager import SettingsManager

class SettingsWindow(QWidget):
    def __init__(self, settings_manager: SettingsManager):
        super().__init__()
        self.setWindowTitle("Settings")
        self.setMinimumWidth(320)
        self.setMinimumHeight(200)
        self.setMaximumHeight(250)
        self.setMaximumWidth(400)

        self.settings_manager = settings_manager

        main_layout = QVBoxLayout(self)

        # --- START Settings Section ---
        section_title = QLabel("Pad Settings")
        section_title.setStyleSheet("font-weight: bold;")

        settings_form = QFormLayout()

        self.cbx_screen_origin = QComboBox()
        self.cbx_screen_origin.addItems([
            "topLeft (0,0)",
            "topLeft (1,1)",
            "bottomLeft (0,0)",
            "bottomLeft (1,1)",
            "topRight (0,0)",
            "topRight (1,1)",
            "bottomRight (0,0)",
            "bottomRight (1,1)"
        ])

        self.output_path_edit = QLineEdit(self.settings_manager.output_file_path)
        self.btn_browse = QPushButton("...")
        self.btn_browse.setFixedSize(30, 26)
        self.btn_browse.setToolTip("Choose output JSON file")
        self.btn_browse.clicked.connect(self._browse_output_folder)

        settings_form.addRow("Screen Origin Point", self.cbx_screen_origin)
        self._add_row_extended(settings_form, "Output File Path", self.output_path_edit, self.btn_browse)
        # --- END Settings Section ---

        # --- START Bottom Save/Cancel Button ---
        button_row = QHBoxLayout()
        button_row.addStretch()

        self.btn_save = QPushButton("Save")
        self.btn_close = QPushButton("Cancel")

        self.btn_save.setEnabled(False) 

        self.btn_save.clicked.connect(self._save_settings)
        self.btn_close.clicked.connect(lambda: self.close())

        button_row.addWidget(self.btn_save)
        button_row.addWidget(self.btn_close)

        main_layout.addWidget(section_title)
        main_layout.addLayout(settings_form)
        main_layout.addStretch()
        main_layout.addLayout(button_row)

        self._load_ui_from_saved()

        # Connected signal after _load_ui_from_saved, so initial setup doesn't trigger a false change
        self.cbx_screen_origin.currentTextChanged.connect(self._check_for_changes)
        self.output_path_edit.textChanged.connect(self._check_for_changes)
        # --- END Bottom Save Button ---

    def _get_saved_state(self) -> dict:
        """Values currently stored in settings.json"""
        return {
            "screen_origin": self.settings_manager.screen_origin,
            "output_file_path": self.settings_manager.output_file_path
        }

    def _get_ui_state(self) -> dict:
        """Values currently selected in the UI widgets"""
        return {
            "screen_origin": self.cbx_screen_origin.currentText(),
            "output_file_path": self.output_path_edit.text()
        }

    def _load_ui_from_saved(self) -> None:
        saved = self._get_saved_state()
        self.cbx_screen_origin.setCurrentText(saved["screen_origin"])
        self.output_path_edit.setText(saved["output_file_path"])

    def _check_for_changes(self) -> None:
        has_changes = self._get_ui_state() != self._get_saved_state()
        self.btn_save.setEnabled(has_changes)

    def _save_settings(self) -> None:
        self.settings_manager.save(self._get_ui_state())
        # Check for changes so button save is disabled again
        self._check_for_changes()

    def _browse_output_folder(self) -> None:
            default_path = self.settings_manager.output_file_path
            folder_path = QFileDialog.getExistingDirectory(
                parent=self,
                caption="Select Output Folder",
                dir=default_path,
            )

            if folder_path:
                self.output_path_edit.setText(folder_path)
            

    def _add_row_extended(self, form: QFormLayout, label: str, field: QWidget, action: QWidget) -> None:
        """Extension to AddRow (QFormLayout), it adds one more QWidget slot"""
        items_row = QHBoxLayout()

        items_row.addWidget(field)
        items_row.addWidget(action)

        form.addRow(label, items_row)
