"""
Dofus Grid Calibration Tool
Interactive tool to help calibrate the grid detection system.
"""

import cv2
import numpy as np
import pyautogui
import time
from pathlib import Path
import json

class GridCalibrationTool:
    """Interactive tool for calibrating the Dofus grid"""
    
    def __init__(self):
        self.top_cell_pos = None
        self.cell_width = 86
        self.cell_height = 43
        self.game_region = None
        
    def find_top_cell_interactive(self):
        """
        Interactive method to find the top cell position.
        User clicks on the top cell in the game.
        """
        print("=" * 60)
        print("GRID CALIBRATION TOOL - Find Top Cell")
        print("=" * 60)
        print()
        print("Instructions:")
        print("1. Open Dofus and position your character on a map")
        print("2. Make sure the map is fully visible")
        print("3. In 5 seconds, click on the CENTER of the TOP CELL")
        print("   (The very top diamond of the map grid)")
        print()
        print("Starting in 5 seconds...")
        
        for i in range(5, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        print("\nClick the top cell NOW!")
        
        # Wait for click
        initial_pos = pyautogui.position()
        time.sleep(0.5)
        
        while True:
            current_pos = pyautogui.position()
            if current_pos != initial_pos:
                self.top_cell_pos = (current_pos.x, current_pos.y)
                print(f"\n✓ Top cell position captured: {self.top_cell_pos}")
                break
            time.sleep(0.1)
    
    def find_top_cell_manual(self):
        """Manual input of top cell coordinates"""
        print("=" * 60)
        print("MANUAL TOP CELL POSITION")
        print("=" * 60)
        print("\nMethod 1: Use Python to get coordinates")
        print("Run this in another terminal:")
        print('python -c "import pyautogui; import time; time.sleep(5); print(pyautogui.position())"')
        print("Then move mouse to top cell and wait.")
        print()
        
        x = int(input("Enter X coordinate of top cell: "))
        y = int(input("Enter Y coordinate of top cell: "))
        self.top_cell_pos = (x, y)
        print(f"✓ Top cell position set: {self.top_cell_pos}")
    
    def measure_cell_dimensions(self):
        """
        Interactive measurement of cell dimensions.
        Helps adjust cell_width and cell_height if needed.
        """
        print("\n" + "=" * 60)
        print("MEASURE CELL DIMENSIONS (Optional)")
        print("=" * 60)
        print()
        print("Do you want to measure cell dimensions?")
        print("(Only needed if default 86x43 doesn't work)")
        response = input("Measure? (y/n): ").lower()
        
        if response != 'y':
            print(f"Using default dimensions: {self.cell_width}x{self.cell_height}")
            return
        
        print("\nMethod 1: Click two horizontally adjacent cells")
        print("In 5 seconds, click the CENTER of two cells side by side")
        
        for i in range(5, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        print("Click first cell...")
        time.sleep(0.5)
        pos1 = pyautogui.position()
        
        print("Click second cell (to the right)...")
        time.sleep(2)
        pos2 = pyautogui.position()
        
        measured_width = abs(pos2.x - pos1.x)
        measured_height = abs(pos2.y - pos1.y)
        
        print(f"\nMeasured dimensions:")
        print(f"  Width: {measured_width}px")
        print(f"  Height: {measured_height}px")
        
        use_measured = input("Use these dimensions? (y/n): ").lower()
        if use_measured == 'y':
            self.cell_width = measured_width
            self.cell_height = measured_height if measured_height > 0 else self.cell_height
            print(f"✓ Cell dimensions updated: {self.cell_width}x{self.cell_height}")
    
    def capture_resource_template(self, resource_name: str):
        """
        Capture a template image of a resource from the screen.
        
        Args:
            resource_name: Name of the resource (e.g., "iron", "wood")
        """
        print(f"\n" + "=" * 60)
        print(f"CAPTURE TEMPLATE: {resource_name.upper()}")
        print("=" * 60)
        print()
        print("Instructions:")
        print("1. Position a resource in view (centered in a cell)")
        print("2. Make sure it's clearly visible")
        print("3. In 5 seconds, click on the CENTER of the resource")
        print()
        
        for i in range(5, 0, -1):
            print(f"{i}...")
            time.sleep(1)
        
        print("Click the resource NOW!")
        time.sleep(0.5)
        
        # Get click position
        pos = pyautogui.position()
        
        # Capture region around click (60x60 pixels)
        template_size = 60
        x = pos.x - template_size // 2
        y = pos.y - template_size // 2
        
        screenshot = pyautogui.screenshot(region=(x, y, template_size, template_size))
        
        # Save template
        template_dir = Path("templates")
        template_dir.mkdir(exist_ok=True)
        
        template_path = template_dir / f"{resource_name}.png"
        screenshot.save(template_path)
        
        print(f"✓ Template saved: {template_path}")
        
        # Show preview
        import matplotlib.pyplot as plt
        plt.figure(figsize=(4, 4))
        plt.imshow(screenshot)
        plt.title(f"Template: {resource_name}")
        plt.axis('off')
        preview_path = template_dir / f"{resource_name}_preview.png"
        plt.savefig(preview_path)
        print(f"✓ Preview saved: {preview_path}")
    
    def detect_game_region(self):
        """
        Auto-detect the game window region (if possible).
        Falls back to full screen if not detected.
        """
        print("\n" + "=" * 60)
        print("DETECT GAME REGION (Optional)")
        print("=" * 60)
        print()
        print("Do you want to specify a game window region?")
        print("(Recommended if Dofus window doesn't cover full screen)")
        response = input("Specify region? (y/n): ").lower()
        
        if response != 'y':
            print("Using full screen")
            return
        
        print("\nClick top-left corner of game window...")
        time.sleep(3)
        pos1 = pyautogui.position()
        
        print("Click bottom-right corner of game window...")
        time.sleep(3)
        pos2 = pyautogui.position()
        
        x = min(pos1.x, pos2.x)
        y = min(pos1.y, pos2.y)
        width = abs(pos2.x - pos1.x)
        height = abs(pos2.y - pos1.y)
        
        self.game_region = (x, y, width, height)
        print(f"✓ Game region set: {self.game_region}")
    
    def save_calibration(self):
        """Save calibration data to a JSON file"""
        calibration_data = {
            "top_cell_pos": self.top_cell_pos,
            "cell_width": self.cell_width,
            "cell_height": self.cell_height,
            "game_region": self.game_region
        }
        
        with open("grid_calibration.json", "w") as f:
            json.dump(calibration_data, f, indent=4)
        
        print("\n" + "=" * 60)
        print("✓ CALIBRATION SAVED")
        print("=" * 60)
        print(f"\nCalibration saved to: grid_calibration.json")
        print("\nYour settings:")
        print(f"  Top cell position: {self.top_cell_pos}")
        print(f"  Cell dimensions: {self.cell_width}x{self.cell_height}")
        print(f"  Game region: {self.game_region or 'Full screen'}")
    
    def run_full_calibration(self):
        """Run complete calibration workflow"""
        print("\n" + "=" * 60)
        print("DOFUS GRID CALIBRATION WIZARD")
        print("=" * 60)
        print("\nThis tool will help you calibrate the grid detection.")
        print()
        
        # Step 1: Find top cell
        method = input("Find top cell: (1) Interactive click (2) Manual input? [1/2]: ")
        if method == "2":
            self.find_top_cell_manual()
        else:
            self.find_top_cell_interactive()
        
        # Step 2: Measure dimensions (optional)
        self.measure_cell_dimensions()
        
        # Step 3: Game region (optional)
        self.detect_game_region()
        
        # Step 4: Capture templates
        print("\n" + "=" * 60)
        print("CAPTURE RESOURCE TEMPLATES")
        print("=" * 60)
        while True:
            resource = input("\nEnter resource name to capture (or 'done'): ").strip().lower()
            if resource == 'done':
                break
            if resource:
                self.capture_resource_template(resource)
        
        # Step 5: Save
        self.save_calibration()
        
        print("\n" + "=" * 60)
        print("CALIBRATION COMPLETE!")
        print("=" * 60)
        print("\nYou can now use these values in your bot:")
        print()
        print("from cell_detector import DofusGridDetector")
        print(f"detector = DofusGridDetector(")
        if self.game_region:
            print(f"    game_region={self.game_region},")
        print(f"    cell_width={self.cell_width},")
        print(f"    cell_height={self.cell_height}")
        print(")")
        print(f"detector.calibrate_grid({self.top_cell_pos})")
        print()


def load_calibration():
    """Load calibration from saved file"""
    try:
        with open("grid_calibration.json", "r") as f:
            data = json.load(f)
        print("✓ Loaded calibration from grid_calibration.json")
        return data
    except FileNotFoundError:
        print("No calibration file found. Run calibration first.")
        return None


if __name__ == "__main__":
    tool = GridCalibrationTool()
    tool.run_full_calibration()
