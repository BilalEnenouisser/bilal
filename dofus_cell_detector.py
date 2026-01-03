"""
Dofus Resource Detection System - Cell-Based Grid Detection
For PFE (Academic Project) - Resource Farming Bot

This module detects resources within Dofus map cells using grid-based detection.
"""

import cv2
import numpy as np
import pyautogui
from typing import List, Tuple, Optional, Dict
import logging
from dataclasses import dataclass
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class Cell:
    """Represents a single cell in the Dofus map grid"""
    cell_id: int  # Cell number (0-559 for standard Dofus maps)
    x: int  # Screen X coordinate of cell center
    y: int  # Screen Y coordinate of cell center
    row: int  # Grid row
    col: int  # Grid column


@dataclass
class Resource:
    """Represents a detected resource"""
    name: str
    cell: Cell
    confidence: float
    screen_x: int
    screen_y: int


class DofusGridDetector:
    """
    Detects the Dofus map grid and identifies resources within specific cells.
    
    Dofus uses an isometric grid with cells arranged in a diamond pattern.
    Standard maps have 14 rows and varying columns (up to 40 cells per row).
    """
    
    def __init__(self, 
                 game_region: Tuple[int, int, int, int] = None,
                 cell_width: int = 86,
                 cell_height: int = 43):
        """
        Initialize the grid detector.
        
        Args:
            game_region: (x, y, width, height) of game window, None for full screen
            cell_width: Width of a single cell in pixels (isometric)
            cell_height: Height of a single cell in pixels (isometric)
        """
        self.game_region = game_region
        self.cell_width = cell_width
        self.cell_height = cell_height
        self.grid_cells: List[Cell] = []
        self.resource_templates: Dict[str, np.ndarray] = {}
        
    def load_resource_template(self, resource_name: str, template_path: str):
        """
        Load a resource template image for detection.
        
        Args:
            resource_name: Name of the resource (e.g., "iron", "wood")
            template_path: Path to the template image
        """
        template = cv2.imread(template_path)
        if template is None:
            raise FileNotFoundError(f"Template not found: {template_path}")
        
        # Convert to grayscale for better matching
        template_gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
        self.resource_templates[resource_name] = template_gray
        logger.info(f"Loaded template for {resource_name}: {template.shape}")
    
    def calibrate_grid(self, top_cell_pos: Tuple[int, int]):
        """
        Calibrate the grid based on the topmost cell position.
        
        Dofus grid structure:
        - Row 0: 1 cell (top)
        - Row 1-13: Increasing/decreasing cells in diamond pattern
        - Total: ~560 cells for standard map
        
        Args:
            top_cell_pos: (x, y) screen coordinates of the topmost cell center
        """
        self.grid_cells.clear()
        cell_id = 0
        
        # Dofus uses a diamond grid pattern
        # Rows expand and contract based on the diamond shape
        rows_pattern = [
            1,   # Row 0
            7,   # Row 1
            9,   # Row 2
            11,  # Row 3
            13,  # Row 4
            15,  # Row 5
            17,  # Row 6
            19,  # Row 7 (widest)
            17,  # Row 8
            15,  # Row 9
            13,  # Row 10
            11,  # Row 11
            9,   # Row 12
            7,   # Row 13
        ]
        
        start_x, start_y = top_cell_pos
        
        for row_idx, num_cells in enumerate(rows_pattern):
            # Calculate row offset (diamond pattern)
            row_y = start_y + (row_idx * self.cell_height)
            
            # Center the row horizontally
            row_start_x = start_x - ((num_cells - 1) * self.cell_width // 2)
            
            for col_idx in range(num_cells):
                cell_x = row_start_x + (col_idx * self.cell_width)
                cell_y = row_y
                
                cell = Cell(
                    cell_id=cell_id,
                    x=cell_x,
                    y=cell_y,
                    row=row_idx,
                    col=col_idx
                )
                self.grid_cells.append(cell)
                cell_id += 1
        
        logger.info(f"Grid calibrated: {len(self.grid_cells)} cells")
    
    def get_cell_at_position(self, x: int, y: int) -> Optional[Cell]:
        """
        Find which cell contains the given screen coordinates.
        
        Args:
            x: Screen X coordinate
            y: Screen Y coordinate
            
        Returns:
            Cell object if found, None otherwise
        """
        min_distance = float('inf')
        closest_cell = None
        
        for cell in self.grid_cells:
            distance = np.sqrt((cell.x - x)**2 + (cell.y - y)**2)
            if distance < min_distance and distance < self.cell_width:
                min_distance = distance
                closest_cell = cell
        
        return closest_cell
    
    def capture_game_screen(self) -> np.ndarray:
        """
        Capture the current game screen.
        
        Returns:
            Screenshot as numpy array (BGR format)
        """
        if self.game_region:
            x, y, w, h = self.game_region
            screenshot = pyautogui.screenshot(region=(x, y, w, h))
        else:
            screenshot = pyautogui.screenshot()
        
        # Convert PIL to OpenCV format
        screenshot_np = np.array(screenshot)
        screenshot_bgr = cv2.cvtColor(screenshot_np, cv2.COLOR_RGB2BGR)
        return screenshot_bgr
    
    def detect_resources(self, 
                         threshold: float = 0.7,
                         resource_filter: List[str] = None) -> List[Resource]:
        """
        Detect all resources on the current screen.
        
        Args:
            threshold: Template matching threshold (0-1)
            resource_filter: List of resource names to search for (None = all)
            
        Returns:
            List of detected Resource objects
        """
        if not self.resource_templates:
            logger.warning("No resource templates loaded!")
            return []
        
        screenshot = self.capture_game_screen()
        screenshot_gray = cv2.cvtColor(screenshot, cv2.COLOR_BGR2GRAY)
        
        detected_resources = []
        
        # Search for each resource type
        resources_to_check = resource_filter or self.resource_templates.keys()
        
        for resource_name in resources_to_check:
            if resource_name not in self.resource_templates:
                continue
            
            template = self.resource_templates[resource_name]
            
            # Normalize template and screenshot to handle shadow variations
            # This makes matching more robust to lighting differences
            template_normalized = cv2.normalize(template, None, 0, 255, cv2.NORM_MINMAX)
            screenshot_normalized = cv2.normalize(screenshot_gray, None, 0, 255, cv2.NORM_MINMAX)
            
            # Also try histogram equalization for better shadow handling
            template_eq = cv2.equalizeHist(template)
            screenshot_eq = cv2.equalizeHist(screenshot_normalized)
            
            # Perform template matching with normalized images (primary method)
            result1 = cv2.matchTemplate(screenshot_normalized, template_normalized, cv2.TM_CCOEFF_NORMED)
            
            # Also try with histogram equalized images (secondary method for shadow variations)
            result2 = cv2.matchTemplate(screenshot_eq, template_eq, cv2.TM_CCOEFF_NORMED)
            
            # Combine results: take the maximum confidence at each location
            # This helps catch resources with different shadow conditions
            result = np.maximum(result1, result2)
            
            locations = np.where(result >= threshold)
            
            # Process each match
            for pt in zip(*locations[::-1]):
                x, y = pt
                # Get center of template
                center_x = x + template.shape[1] // 2
                center_y = y + template.shape[0] // 2
                
                # Adjust for game region offset
                if self.game_region:
                    center_x += self.game_region[0]
                    center_y += self.game_region[1]
                
                # Find which cell this resource is in
                cell = self.get_cell_at_position(center_x, center_y)
                
                if cell:
                    confidence = result[y, x]
                    resource = Resource(
                        name=resource_name,
                        cell=cell,
                        confidence=confidence,
                        screen_x=center_x,
                        screen_y=center_y
                    )
                    detected_resources.append(resource)
        
        # Remove duplicate detections (same cell or very close positions)
        # Keep the resource with highest confidence for each unique location
        unique_resources = []
        seen_locations = {}  # (cell_id, resource_name) -> best_resource
        
        for resource in detected_resources:
            key = (resource.cell.cell_id, resource.name)
            
            if key not in seen_locations:
                seen_locations[key] = resource
            else:
                # If same cell, keep the one with higher confidence
                if resource.confidence > seen_locations[key].confidence:
                    seen_locations[key] = resource
        
        # Also remove resources that are very close to each other (within 30 pixels)
        final_resources = []
        for resource in seen_locations.values():
            is_duplicate = False
            for existing in final_resources:
                # Check if resources are too close (same resource detected multiple times)
                distance = np.sqrt((resource.screen_x - existing.screen_x)**2 + 
                                 (resource.screen_y - existing.screen_y)**2)
                if distance < 30 and resource.name == existing.name:
                    # Keep the one with higher confidence
                    if resource.confidence > existing.confidence:
                        final_resources.remove(existing)
                        final_resources.append(resource)
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                final_resources.append(resource)
        
        # Log all detected resources
        for resource in final_resources:
            logger.info(
                f"Found {resource.name} in cell {resource.cell.cell_id} "
                f"(row {resource.cell.row}, col {resource.cell.col}) "
                f"at ({resource.screen_x}, {resource.screen_y}) "
                f"[confidence: {resource.confidence:.2f}]"
            )
        
        return final_resources
    
    def click_resource(self, resource: Resource):
        """
        Click on a detected resource.
        
        Args:
            resource: Resource object to click
        """
        logger.info(f"Clicking {resource.name} at ({resource.screen_x}, {resource.screen_y})")
        pyautogui.click(resource.screen_x, resource.screen_y)
    
    def visualize_grid(self, save_path: str = "grid_debug.png"):
        """
        Capture screen and overlay the detected grid for debugging.
        
        Args:
            save_path: Path to save the visualization
        """
        screenshot = self.capture_game_screen()
        
        # Draw cells
        for cell in self.grid_cells:
            x, y = cell.x, cell.y
            if self.game_region:
                x -= self.game_region[0]
                y -= self.game_region[1]
            
            # Draw cell center
            cv2.circle(screenshot, (x, y), 3, (0, 255, 0), -1)
            
            # Draw cell ID
            cv2.putText(
                screenshot,
                str(cell.cell_id),
                (x - 10, y - 10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.3,
                (255, 255, 0),
                1
            )
            
            # Draw cell boundary (diamond shape)
            half_w = self.cell_width // 2
            half_h = self.cell_height // 2
            points = np.array([
                [x, y - half_h],
                [x + half_w, y],
                [x, y + half_h],
                [x - half_w, y]
            ], np.int32)
            cv2.polylines(screenshot, [points], True, (0, 255, 255), 1)
        
        cv2.imwrite(save_path, screenshot)
        logger.info(f"Grid visualization saved to {save_path}")


# Example usage function
def example_usage():
    """
    Example of how to use the DofusGridDetector
    """
    # Initialize detector
    # For full screen detection
    detector = DofusGridDetector()
    
    # OR for specific game window region (x, y, width, height)
    # detector = DofusGridDetector(game_region=(100, 100, 1280, 720))
    
    # Load resource templates
    detector.load_resource_template("iron", "templates/iron.png")
    detector.load_resource_template("wood", "templates/wood.png")
    
    # Calibrate the grid (you need to find the top cell position first)
    # This is the screen coordinate of the topmost cell in the map
    top_cell_position = (960, 200)  # Replace with actual coordinates
    detector.calibrate_grid(top_cell_position)
    
    # Visualize grid for debugging
    detector.visualize_grid("grid_debug.png")
    
    # Detect resources
    resources = detector.detect_resources(threshold=0.7)
    
    # Click on each resource found
    for resource in resources:
        print(f"Resource: {resource.name}, Cell: {resource.cell.cell_id}, "
              f"Position: ({resource.screen_x}, {resource.screen_y})")
        
        # Click the resource
        detector.click_resource(resource)
        
        # Wait between clicks
        import time
        time.sleep(1)


if __name__ == "__main__":
    example_usage()
