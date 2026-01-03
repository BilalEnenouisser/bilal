"""
Complete Dofus Resource Farming Bot with Cell Detection
For PFE (Academic Project)

This bot:
1. Detects the map grid structure
2. Identifies resources in specific cells
3. Navigates and collects resources automatically
"""

import time
import logging
from typing import List, Tuple, Optional
import pyautogui
import keyboard
from pathlib import Path
import json

# Import our custom modules
from dofus_cell_detector import DofusGridDetector, Resource
from grid_calibration_tool import load_calibration

# Setup
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('farming_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.1


class DofusFarmingBot:
    """
    Complete farming bot with cell-based resource detection.
    """
    
    def __init__(self, 
                 detector,
                 scan_interval: float = 2.0,
                 collection_delay: float = 3.0):
        """
        Initialize the farming bot.
        
        Args:
            detector: DofusGridDetector instance
            scan_interval: Seconds between resource scans
            collection_delay: Seconds to wait after clicking resource
        """
        self.detector = detector
        self.scan_interval = scan_interval
        self.collection_delay = collection_delay
        self.running = False
        self.paused = False
        
        # Statistics
        self.resources_collected = {}
        self.total_collected = 0
        self.maps_visited = 0
        
        # Setup hotkeys
        keyboard.add_hotkey('f9', self.toggle_pause)
        keyboard.add_hotkey('f10', self.stop)
    
    def toggle_pause(self):
        """Toggle pause state (F9)"""
        self.paused = not self.paused
        state = "PAUSED" if self.paused else "RESUMED"
        logger.info(f"Bot {state}")
    
    def stop(self):
        """Stop the bot (F10)"""
        self.running = False
        logger.info("Bot STOPPED by user")
    
    def scan_and_collect_resources(self, 
                                   resource_types: List[str] = None,
                                   max_resources: int = None) -> int:
        """
        Scan the current map and collect all visible resources.
        
        Args:
            resource_types: List of resource types to collect (None = all)
            max_resources: Maximum resources to collect (None = all)
            
        Returns:
            Number of resources collected
        """
        collected = 0
        
        while self.running and not self.paused:
            # Detect resources (lower threshold to catch more resources)
            resources = self.detector.detect_resources(
                threshold=0.65,  # Lowered from 0.7 to catch more resources
                resource_filter=resource_types
            )
            
            logger.info(f"Detected {len(resources)} unique resources")
            
            if not resources:
                logger.info("No resources found on current map")
                # Don't break - return collected count so outer loop can continue
                return collected
            
            # Sort by distance from character (optional: implement distance calculation)
            # For now, just collect in detection order
            
            for resource in resources:
                if self.paused:
                    while self.paused and self.running:
                        try:
                            time.sleep(0.5)
                        except KeyboardInterrupt:
                            raise  # Re-raise to be caught by outer handler
                
                if not self.running:
                    break
                
                if max_resources and collected >= max_resources:
                    break
                
                # Click resource
                logger.info(
                    f"Collecting {resource.name} from cell {resource.cell.cell_id} "
                    f"(row {resource.cell.row}, col {resource.cell.col})"
                )
                self.detector.click_resource(resource)
                
                # Wait for collection animation
                try:
                    time.sleep(self.collection_delay)
                except KeyboardInterrupt:
                    raise  # Re-raise to be caught by outer handler
                
                # Update statistics
                self.resources_collected[resource.name] = \
                    self.resources_collected.get(resource.name, 0) + 1
                collected += 1
                self.total_collected += 1
                
                logger.info(f"Collected {collected} resources so far")
            
            if max_resources and collected >= max_resources:
                break
            
            # Wait before next scan
            try:
                time.sleep(self.scan_interval)
            except KeyboardInterrupt:
                raise  # Re-raise to be caught by outer handler
        
        return collected
    
    def change_map(self, direction: str):
        """
        Change to adjacent map.
        
        Args:
            direction: 'top', 'bottom', 'left', 'right'
        """
        # Map edges (approximate screen positions)
        edges = {
            'top': (960, 100),
            'bottom': (960, 900),
            'left': (100, 500),
            'right': (1820, 500)
        }
        
        if direction not in edges:
            logger.error(f"Invalid direction: {direction}")
            return False
        
        logger.info(f"Changing map: {direction}")
        x, y = edges[direction]
        pyautogui.click(x, y)
        
        # Wait for map transition
        try:
            time.sleep(3)
        except KeyboardInterrupt:
            raise  # Re-raise to be caught by outer handler
        self.maps_visited += 1
        return True
    
    def farm_route(self, 
                   route: List[Tuple[str, int]], 
                   resource_types: List[str] = None):
        """
        Farm resources following a specific route between maps.
        
        Args:
            route: List of (direction, max_resources) tuples
                   e.g., [('right', 5), ('bottom', 3), ('left', 5)]
            resource_types: Types of resources to collect
        """
        self.running = True
        logger.info("=" * 60)
        logger.info("STARTING FARMING ROUTE")
        logger.info("=" * 60)
        logger.info(f"Route length: {len(route)} maps")
        logger.info(f"Target resources: {resource_types or 'ALL'}")
        
        try:
            for i, (direction, max_resources) in enumerate(route):
                if not self.running:
                    break
                
                logger.info(f"\n--- Map {i+1}/{len(route)} ---")
                
                # Collect resources on current map
                collected = self.scan_and_collect_resources(
                    resource_types=resource_types,
                    max_resources=max_resources
                )
                
                logger.info(f"Collected {collected} resources on this map")
                
                # Move to next map (if not last)
                if i < len(route) - 1:
                    self.change_map(direction)
            
            logger.info("\n" + "=" * 60)
            logger.info("FARMING ROUTE COMPLETED")
            logger.info("=" * 60)
            self.print_statistics()
            
        except KeyboardInterrupt:
            logger.info("\n" + "=" * 60)
            logger.info("FARMING INTERRUPTED BY USER (Ctrl+C)")
            logger.info("=" * 60)
            self.print_statistics()
        except Exception as e:
            logger.error(f"Error during farming: {e}", exc_info=True)
        finally:
            self.running = False
    
    def farm_single_map(self, 
                        duration: int = 300,
                        resource_types: List[str] = None):
        """
        Farm resources on a single map for a specified duration.
        
        Args:
            duration: Farming duration in seconds
            resource_types: Types of resources to collect
        """
        self.running = True
        start_time = time.time()
        
        logger.info("=" * 60)
        logger.info("FARMING SINGLE MAP")
        logger.info("=" * 60)
        logger.info(f"Duration: {duration} seconds")
        logger.info(f"Target resources: {resource_types or 'ALL'}")
        
        try:
            while self.running and (time.time() - start_time) < duration:
                if self.paused:
                    while self.paused and self.running:
                        try:
                            time.sleep(0.5)
                        except KeyboardInterrupt:
                            raise  # Re-raise to be caught by outer handler
                    continue
                
                # Scan and collect
                collected = self.scan_and_collect_resources(
                    resource_types=resource_types,
                    max_resources=None  # Collect all found
                )
                
                if collected == 0:
                    logger.info("No resources found. Waiting before next scan...")
                    try:
                        time.sleep(5)  # Shorter wait before rescanning
                    except KeyboardInterrupt:
                        raise  # Re-raise to be caught by outer handler
                else:
                    # If we collected resources, wait a bit before next scan
                    logger.info(f"Collected {collected} resources. Rescanning...")
                    try:
                        time.sleep(2)  # Short delay before rescanning
                    except KeyboardInterrupt:
                        raise  # Re-raise to be caught by outer handler
                
                # Check remaining time
                elapsed = time.time() - start_time
                remaining = duration - elapsed
                logger.info(f"Time remaining: {remaining:.0f} seconds")
            
            logger.info("\n" + "=" * 60)
            logger.info("FARMING SESSION COMPLETED")
            logger.info("=" * 60)
            self.print_statistics()
            
        except KeyboardInterrupt:
            logger.info("\n" + "=" * 60)
            logger.info("FARMING INTERRUPTED BY USER (Ctrl+C)")
            logger.info("=" * 60)
            self.print_statistics()
        except Exception as e:
            logger.error(f"Error during farming: {e}", exc_info=True)
        finally:
            self.running = False
    
    def print_statistics(self):
        """Print farming statistics"""
        logger.info("\nFarming Statistics:")
        logger.info(f"  Total resources collected: {self.total_collected}")
        logger.info(f"  Maps visited: {self.maps_visited}")
        logger.info("\n  Resources by type:")
        for resource_name, count in self.resources_collected.items():
            logger.info(f"    {resource_name}: {count}")


def main():
    """Main entry point for the farming bot"""
    
    # Load calibration
    try:
        with open("grid_calibration.json", "r") as f:
            calibration = json.load(f)
        logger.info("✓ Loaded grid calibration")
    except FileNotFoundError:
        logger.error("No calibration found! Run grid_calibration_tool.py first.")
        return
    
    # Initialize detector with calibration data
    detector = DofusGridDetector(
        game_region=calibration.get('game_region'),
        cell_width=calibration['cell_width'],
        cell_height=calibration['cell_height']
    )
    
    # Load resource templates (check if templates directory exists)
    templates_dir = Path("templates")
    if templates_dir.exists():
        template_files = list(templates_dir.glob("*.png"))
        for template_file in template_files:
            resource_name = template_file.stem
            # Skip preview files (files ending with _preview or named "preview")
            if not resource_name.endswith("_preview") and resource_name != "preview":
                try:
                    detector.load_resource_template(resource_name, str(template_file))
                except Exception as e:
                    logger.warning(f"Could not load template {template_file}: {e}")
    else:
        logger.warning("No templates directory found. Create templates/ folder and add resource images.")
        logger.info("Example: templates/iron.png, templates/wood.png")
        return
    
    if not detector.resource_templates:
        logger.error("No resource templates loaded! Capture templates using grid_calibration_tool.py")
        return
    
    # Calibrate grid
    top_cell_pos = tuple(calibration['top_cell_pos'])
    detector.calibrate_grid(top_cell_pos)
    
    # Create bot
    bot = DofusFarmingBot(detector)
    
    # Ask user for farming mode
    print("\n" + "=" * 60)
    print("DOFUS FARMING BOT")
    print("=" * 60)
    print("\nSelect farming mode:")
    print("1. Farm single map (for specified duration)")
    print("2. Farm a route (move between maps)")
    print("3. Exit")
    
    choice = input("\nEnter choice (1/2/3): ").strip()
    
    if choice == "1":
        duration = input("Enter farming duration in seconds (default 300): ").strip()
        duration = int(duration) if duration else 300
        
        resource_types_input = input("Enter resource types (comma-separated, or press Enter for all): ").strip()
        resource_types = [r.strip() for r in resource_types_input.split(",")] if resource_types_input else None
        
        logger.info(f"\nStarting single map farming for {duration} seconds...")
        logger.info("Press F9 to pause/resume, F10 to stop")
        bot.farm_single_map(duration=duration, resource_types=resource_types)
        
    elif choice == "2":
        print("\nEnter route (format: direction,max_resources)")
        print("Example: right,5 bottom,3 left,5 top,3")
        route_input = input("Route: ").strip()
        
        route = []
        for step in route_input.split():
            if ',' in step:
                direction, max_res = step.split(',')
                route.append((direction.strip(), int(max_res.strip())))
        
        resource_types_input = input("Enter resource types (comma-separated, or press Enter for all): ").strip()
        resource_types = [r.strip() for r in resource_types_input.split(",")] if resource_types_input else None
        
        logger.info(f"\nStarting route farming...")
        logger.info("Press F9 to pause/resume, F10 to stop")
        bot.farm_route(route, resource_types=resource_types)
        
    else:
        logger.info("Exiting...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nBot stopped by user (Ctrl+C). Goodbye!")
        exit(0)
