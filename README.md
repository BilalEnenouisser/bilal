# Dofus Resource Farming Bot

An automated resource farming bot for Dofus that uses computer vision to detect and collect resources from the game's grid-based map system.

## Project Overview

This bot consists of three main components:

1. **`dofus_cell_detector.py`** - Detects the Dofus map grid and identifies resources within specific cells using template matching
2. **`grid_calibration_tool.py`** - Interactive tool to calibrate the grid detection system for your specific setup
3. **`integrated_farming_bot.py`** - Main bot that automates resource collection using the detector

## Requirements

### Software Requirements
- **Python 3.8+** (Python 3.9 or higher recommended)
- **Dofus game** installed and running
- **Windows OS** (tested on Windows 10/11)

### Python Dependencies
All dependencies are listed in `requirements.txt`. Install them using:

```bash
pip install -r requirements.txt
```

### Required Packages:
- `opencv-python` - Computer vision for image processing and template matching
- `numpy` - Numerical operations
- `pyautogui` - Screen capture and mouse automation
- `keyboard` - Hotkey detection (F9 to pause, F10 to stop)
- `matplotlib` - Template preview visualization
- `Pillow` - Image processing support

## Setup Instructions

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Calibrate the Grid

Before using the bot, you need to calibrate it for your screen setup:

```bash
python grid_calibration_tool.py
```

**Calibration Process:**
1. Open Dofus and position your character on a map
2. The tool will guide you to:
   - Click on the **top cell** of the map grid (the very top diamond)
   - Optionally measure cell dimensions (default: 86x43 pixels)
   - Optionally specify game window region (if not full screen)
   - Capture resource templates (iron, wood, etc.)

3. Templates will be saved in a `templates/` folder
4. Calibration data will be saved to `grid_calibration.json`

### Step 3: Prepare Resource Templates

The bot needs template images to detect resources. During calibration, you'll capture these by clicking on resources in the game. Alternatively, you can manually:

1. Create a `templates/` folder
2. Take screenshots of resources (iron, wood, etc.) - about 60x60 pixels each
3. Save them as `templates/iron.png`, `templates/wood.png`, etc.

### Step 4: Update the Main Bot Code

The `integrated_farming_bot.py` file has commented imports. You need to:

1. Uncomment the import statements (lines 20-21):
```python
from cell_detector import DofusGridDetector, Resource
from grid_calibration import load_calibration
```

2. Note: The imports reference `cell_detector` and `grid_calibration`, but your files are named:
   - `dofus_cell_detector.py` (contains `DofusGridDetector`)
   - `grid_calibration_tool.py` (contains `load_calibration`)

**You have two options:**

**Option A: Rename files to match imports:**
- Rename `dofus_cell_detector.py` → `cell_detector.py`
- Rename `grid_calibration_tool.py` → `grid_calibration.py`

**Option B: Update imports in `integrated_farming_bot.py`:**
```python
from dofus_cell_detector import DofusGridDetector, Resource
from grid_calibration_tool import load_calibration
```

### Step 5: Run the Bot

After calibration, you can run the bot:

```bash
python integrated_farming_bot.py
```

Or create your own script using the bot:

```python
from dofus_cell_detector import DofusGridDetector
from grid_calibration_tool import load_calibration
from integrated_farming_bot import DofusFarmingBot
import json

# Load calibration
with open("grid_calibration.json", "r") as f:
    calibration = json.load(f)

# Initialize detector
detector = DofusGridDetector(
    game_region=calibration.get('game_region'),
    cell_width=calibration['cell_width'],
    cell_height=calibration['cell_height']
)

# Load resource templates
detector.load_resource_template("iron", "templates/iron.png")
detector.load_resource_template("wood", "templates/wood.png")

# Calibrate grid
top_cell_pos = tuple(calibration['top_cell_pos'])
detector.calibrate_grid(top_cell_pos)

# Create bot
bot = DofusFarmingBot(detector)

# Example: Farm single map for 5 minutes
bot.farm_single_map(duration=300, resource_types=["iron", "wood"])

# Example: Farm a route
farming_route = [
    ('right', 5),   # Go right, collect 5 resources
    ('bottom', 3),  # Go bottom, collect 3 resources
    ('left', 5),    # Go left, collect 5 resources
    ('top', 3),     # Go top, collect 3 resources
]
bot.farm_route(farming_route, resource_types=["iron"])
```

## Controls

- **F9** - Pause/Resume the bot
- **F10** - Stop the bot
- **Move mouse to corner** - PyAutoGUI failsafe (stops bot if mouse moved to corner)

## Important Notes

⚠️ **Warning**: This bot is for educational purposes (PFE project). Using automation bots in online games may violate terms of service.

### Tips:
- Run the bot in windowed mode for better detection
- Ensure good lighting/visibility of resources
- Adjust `threshold` parameter (0.7 default) if detection is too sensitive/not sensitive enough
- The bot logs all actions to `farming_bot.log`

## Troubleshooting

1. **"No calibration found"**: Run `grid_calibration_tool.py` first
2. **"Template not found"**: Make sure you've captured resource templates during calibration
3. **Poor detection**: Adjust cell dimensions or threshold values
4. **Wrong clicks**: Recalibrate the top cell position

## Project Structure

```
bilal/
├── dofus_cell_detector.py      # Grid and resource detection
├── grid_calibration_tool.py    # Calibration wizard
├── integrated_farming_bot.py   # Main bot logic
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── grid_calibration.json       # Generated after calibration
├── templates/                  # Resource template images
│   ├── iron.png
│   ├── wood.png
│   └── ...
└── farming_bot.log            # Bot activity log
```

## License

This project is for academic purposes (PFE).

