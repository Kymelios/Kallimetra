
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs\logo_kallimetra_dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs\logo_kallimetra_light.svg">
    <img alt="Project Logo" src="docs\logo_kallimetra_light.svg" width="250">
  </picture>
</p>

Kallimetra is a cross-platform desktop application for capturing screen coordinates based on display resolution. All coordinates are saved in JSON format for further processing or integration into scripts, automation, or other needs.

## How to use

### Palette

When you open the application, you have two options for capturing the coordinates you need on your screen:
1. The Point Selection tool is used for placing a single dot, giving you the X and Y position based on where you click.
2. The Rectangle Selection tool is used to overlay a specific area. When you extract the data, you will get
all border coordinates along with its center, width, and height.

<br>
<p align="center">
  <picture>
    <img alt="Palette Menu" src="docs\palette_menu.png" width="275">
  </picture>
</p>
<br>

### Settings
Currently, there are two options you can change:
1. **Screen Origin Point** is responsible for setting which corner or side of the screen your measurements start from.
2. **Output File Path** is responsible for setting the path where your selected coordinates will be saved.

> [!NOTE]
> By default, the **Output File Path** is the root directory of the application.

<br>
<p align="center">
  <picture>
    <img alt="Settings Menu" src="docs\settings_menu.png" width="275">
  </picture>
</p>
<br>

### Examples

1. Select a measurement tool from the main palette window.
2. Mouse Keys:
   * **`Left Mouse Button`:** Click or hold and drag on the screen overlay to capture your measurement.
   * **`Right Mouse Button`:** Click to undo last captured measurement.
3. Keyboard Keys:
   * **`Enter`:** Confirm and save the measurement to `coords.json`.
   * **`Esc`:** Cancel and close the overlay without saving.

Example of using the **Rectangle Selection** tool on the About Google web page :

<br>
<p align="center">
  <picture>
    <img alt="Rectangle Selection Example on Windows 11" src="docs/win_11_rectangle_selection_example.png" width="900">
  </picture>
</p>
<br>

### Output in JSON file:

```json
{
   "Rect_1": {
      "left": 311,
      "top": 223,
      "right": 949,
      "bottom": 665,
      "center_x": 630,
      "center_y": 444,
      "width": 639,
      "height": 443
   }
}
```

Example of using the **Point Selection** tool on the Google Search button:

<br>
<p align="center">
  <picture>
    <img alt="Point Selection Example on Windows 11" src="docs\win_11_point_selection_example.png" width="900">
  </picture>
</p>
<br>

As shown in the output below, after making another selection, a new dictionary Point_2 is added alongside Rect_1:

```json
{
   "Rect_1": {
      "left": 311,
      "top": 223,
      "right": 949,
      "bottom": 665,
      "center_x": 630,
      "center_y": 444,
      "width": 639,
      "height": 443
   },
   "Point_2": {
      "center_x": 630,
      "center_y": 617
   }
}
```

> [!CAUTION]
> When you close the application and open it again, starting a new selection and confirming it will overwrite previously saved data.

<br>

Example of using the **Rectangle Selection** tool on Ubuntu Linux (Using Virtual Machine).
Ubuntu Information:
```
Description: Ubuntu 26.04.1 LTS
Release: 26.04
```

<br>
<p align="center">
  <picture>
    <img alt="Rectangle Selection Example (Ubuntu Linux)" src="docs\linux_ubuntu_rect_selection_example.png" width="900">
  </picture>
</p>
<br>

Example of using the **Rectangle Selection** with multiple selection.

<br>
<p align="center">
  <picture>
    <img alt="Rectangle Selection Example (Ubuntu Linux)" src="docs\win_11_rect_multiple_selection.png" width="900">
  </picture>
</p>
<br>


## Prerequisites

* **Python 3.14+**
* **Windows** or **Linux**

## Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/Kymelios/Kallimetra.git
   cd Kallimetra
   ```

2. **Create and activate a virtual environment:**

   * **Windows:**

     ```powershell
     python -m venv venv
     # or 
     py -m venv venv

     .\venv\Scripts\Activate.ps1
     ```

   * **Linux:**

     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

   * **Using UV**

     ```bash
     # Windows
     uv sync
     .\.venv\Scripts\activate.ps1 

     # Linux
     uv sync
     source .venv/bin/activate
     ```

3. **Install dependencies from `pyproject.toml`:**

   ```bash
   pip install .
   ```

   *(For development with editable installs, use `pip install -e .` instead.)*

4. **Additional Ubuntu/Debian OS libs:**

```bash
# Install the system level X11/XCB runtime libraries that 
# PySide6 requires to load its xcb display plugin

sudo apt update && sudo apt install -y \
  libxcb-cursor0 \
  libxcb-xinerama0 \
  libxcb-icccm4 \
  libxcb-image0 \
  libxcb-keysyms1 \
  libxcb-randr0 \
  libxcb-render-util0 \
  libxcb-shape0 \
  libxcb-xkb1 \
  libxkbcommon-x11-0
```

5. **To Build Application's binary:**

```bash
# Windows
pyinstaller --noconfirm --onedir --windowed --name Kallimetra --icon "src/icons/logo.ico" --paths src --add-data "src/icons;src/icons" src/main.py

# Linux
pyinstaller --noconfirm --onedir --windowed --name Kallimetra --paths src --add-data "src/icons:src/icons" src/main.py
```


## Running the Application

Run the application as a module from the project root directory so `src` imports resolve without errors:

```bash
# Windows
python -m src.main
# or
py -m src.main

# Linux
python3 -m src.main

# To run over UV
uv run python -m src.main
```

> [!NOTE]
> The `config/` and `saved_coords/` directories are generated automatically when you start a selection or open the settings menu, 
> so they are excluded from the repository.

## Running Tests

Currently, tests are run manually using a CLI command from the root directory:

```bash
pytest

# In verbose mode:
pytest -v
```

## License

GNU GPLv3