# Complete Setup Guide - Dofus Farming Bot

Follow these steps **in order** to get your bot working from scratch.

---

## Prerequisites Checklist

Before starting, make sure you have:
- [ ] Python 3.8 or higher installed
- [ ] Dofus game installed and can run it
- [ ] Windows 10/11 operating system
- [ ] Terminal/Command Prompt access

**Check Python version:**
```bash
python --version
```
Should show Python 3.8 or higher.

---

## Step 1: Open Terminal in Project Folder

1. Navigate to your project folder: `C:\Users\eneou\Downloads\bilal\bilal`
2. Open PowerShell or Command Prompt in this folder
   - **Option A:** Right-click in the folder → "Open in Terminal" or "Open PowerShell window here"
   - **Option B:** Open terminal and type:
     ```bash
     cd C:\Users\eneou\Downloads\bilal\bilal
     ```

---

## Step 2: Install Python Dependencies

Run this command in your terminal:

```bash
pip install -r requirements.txt
```

**Expected output:** You should see packages being installed or "Requirement already satisfied" messages.

**If you get errors:**
- Try: `python -m pip install -r requirements.txt`
- Or: `pip3 install -r requirements.txt`

**Verify installation:**
```bash
python -c "import cv2, numpy, pyautogui, keyboard; print('All packages installed!')"
```

---

## Step 3: Prepare Dofus Game

1. **Launch Dofus** and log in to your character
2. **Position your character** on a map where resources are visible
3. **Make sure the map is fully visible** on your screen
4. **Keep the game window open** (don't minimize it)
5. **Note:** The bot will capture your screen, so make sure Dofus is visible

---

## Step 4: Run Grid Calibration Tool

This step teaches the bot where the game grid is located on your screen.

**Run this command:**
```bash
python grid_calibration_tool.py
```

### Calibration Process:

#### 4.1: Choose Calibration Method
- You'll see: `Find top cell: (1) Interactive click (2) Manual input? [1/2]:`
- **Type `1`** and press Enter (recommended)

#### 4.2: Find Top Cell
- The tool will count down: "5... 4... 3... 2... 1..."
- **When it says "Click the top cell NOW!"**
- **Click on the CENTER of the very top diamond cell** in the Dofus map
- This is the topmost cell of the grid (usually visible at the top of the map)

#### 4.3: Measure Cell Dimensions (Optional)
- You'll see: `Measure? (y/n):`
- **Type `n`** and press Enter (default dimensions usually work)
- Or type `y` if you want to measure manually

#### 4.4: Game Region (Optional)
- You'll see: `Specify region? (y/n):`
- **Type `n`** and press Enter (use full screen)
- Or type `y` if Dofus doesn't cover your full screen

#### 4.5: Capture Resource Templates
- You'll see: `Enter resource name to capture (or 'done'):`
- **For each resource you want to farm:**
  1. Type the resource name (e.g., `ble`, `iron`, `wood`) and press Enter
  2. Wait for the countdown
  3. **Click on the CENTER of a resource** when it says "Click the resource NOW!"
  4. The template will be saved automatically
- **When done capturing templates, type `done`** and press Enter

**Example:**
```
Enter resource name to capture (or 'done'): ble
[Countdown...]
Click the resource NOW!
✓ Template saved: templates/ble.png

Enter resource name to capture (or 'done'): done
```

#### 4.6: Calibration Complete
- You'll see: `✓ CALIBRATION SAVED`
- A file `grid_calibration.json` will be created
- Templates will be saved in `templates/` folder

**✅ Calibration is complete when you see:**
```
============================================================
CALIBRATION COMPLETE!
============================================================
```

---

## Step 5: Verify Calibration Files

Check that these files were created:

1. **`grid_calibration.json`** - Should exist in your project folder
2. **`templates/` folder** - Should contain your resource images (e.g., `ble.png`)

**Verify:**
```bash
dir grid_calibration.json
dir templates
```

---

## Step 6: Run the Farming Bot

Now you're ready to start farming!

**Run this command:**
```bash
python integrated_farming_bot.py
```

### Bot Startup:

You'll see:
```
✓ Loaded grid calibration
Loaded template for ble: (60, 60, 3)
Grid calibrated: 164 cells

============================================================
DOFUS FARMING BOT
============================================================

Select farming mode:
1. Farm single map (for specified duration)
2. Farm a route (move between maps)
3. Exit

Enter choice (1/2/3):
```

### Option 1: Farm Single Map

1. **Type `1`** and press Enter
2. **Enter duration:** Type number of seconds (e.g., `300` for 5 minutes) or press Enter for default (300)
3. **Enter resource types:** 
   - Type resource names separated by commas (e.g., `ble,iron`) 
   - Or press Enter to collect ALL resources
4. **The bot will start farming!**

**Example:**
```
Enter choice (1/2/3): 1
Enter farming duration in seconds (default 300): 600
Enter resource types (comma-separated, or press Enter for all): ble
```

### Option 2: Farm a Route

1. **Type `2`** and press Enter
2. **Enter route:** Format is `direction,max_resources` separated by spaces
   - Example: `right,5 bottom,3 left,5 top,3`
3. **Enter resource types:** Same as Option 1
4. **The bot will start farming!**

**Example:**
```
Enter choice (1/2/3): 2
Enter route (format: direction,max_resources)
Example: right,5 bottom,3 left,5 top,3
Route: right,5 bottom,3
Enter resource types (comma-separated, or press Enter for all): ble
```

---

## Step 7: Bot Controls While Running

While the bot is running, you can use these controls:

- **F9** - Pause/Resume the bot
- **F10** - Stop the bot completely
- **Ctrl+C** - Stop the bot gracefully (shows statistics)
- **Move mouse to screen corner** - Emergency stop (PyAutoGUI failsafe)

---

## Step 8: Monitor Bot Activity

The bot will:
- Log all actions to `farming_bot.log`
- Print messages to the terminal showing:
  - Resources found
  - Resources collected
  - Current status
  - Statistics when finished

**Watch the terminal** to see what the bot is doing!

---

## Troubleshooting

### Problem: "No calibration found!"
**Solution:** Run Step 4 (grid calibration) first

### Problem: "No resource templates loaded!"
**Solution:** Make sure you captured templates in Step 4.5. Check `templates/` folder exists and has `.png` files

### Problem: Bot clicks wrong places
**Solution:** Recalibrate (Step 4) - your top cell position might be wrong

### Problem: Bot doesn't detect resources
**Solution:** 
- Check that resources are visible on screen
- Try lowering the threshold (edit code, change `threshold=0.7` to `threshold=0.5`)
- Recapture resource templates (Step 4.5)

### Problem: "Module not found" errors
**Solution:** Make sure Step 2 completed successfully. Try:
```bash
pip install --upgrade -r requirements.txt
```

### Problem: Bot stops immediately
**Solution:** 
- Make sure Dofus is visible on screen
- Check that resources are actually on the map
- Verify templates match the resources on screen

---

## Quick Reference Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run calibration (do this first!)
python grid_calibration_tool.py

# Run the bot
python integrated_farming_bot.py

# Check if files exist
dir grid_calibration.json
dir templates
```

---

## Success Checklist

You know everything is working when:
- [x] Dependencies installed without errors
- [x] Calibration completed and `grid_calibration.json` exists
- [x] Templates folder has your resource images
- [x] Bot starts and shows "Grid calibrated: X cells"
- [x] Bot detects and clicks on resources
- [x] Statistics show resources collected

---

## Next Steps After Setup

Once everything works:
1. **Experiment with different farming modes**
2. **Add more resource templates** (run calibration again, capture more resources)
3. **Adjust timing** - Edit delays in the code if needed
4. **Create custom routes** - Plan efficient farming paths

---

**Good luck farming! 🎮**

