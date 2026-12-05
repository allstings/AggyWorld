"""Aggy's World - Level data management."""

import json
from typing import List, Dict, Any


class Level:
    """Manages a single game level."""
    
    def __init__(self, level_number: int):
        """Initialize the level with its number and load data."""
        self.level_number = level_number
        self.name = f"Level {level_number}"
        
        # Load level data from JSON file
        self.data = self._load_level_data()
    
    def _load_level_data(self) -> Dict[str, Any]:
        """Load level definition from JSON file."""
        filepath = f"levels/level_{self.level_number:02d}.json"
        
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            # Return empty structure if file not found
            return {
                "name": self.name,
                "platforms": [],
                "hazards": [],
                "pickups": [],
                "powerups": []
            }
    
    def get_platforms(self) -> List[Dict[str, int]]:
        """Return list of platform dictionaries."""
        return self.data.get("platforms", [])
    
    def get_hazards(self) -> List[Dict[str, Any]]:
        """Return list of hazard dictionaries."""
        return self.data.get("hazards", [])
    
    def get_pickups(self) -> List[Dict[str, Any]]:
        """Return list of pickup item positions."""
        return self.data.get("pickups", [])
    
    def get_powerups(self) -> List[Dict[str, Any]]:
        """Return list of powerup positions."""
        return self.data.get("powerups", [])
    
    @staticmethod
    def load_level_data(level_number: int) -> Dict[str, Any]:
        """Load level data for a given level number. Static method for convenience."""
        filepath = f"levels/level_{level_number:02d}.json"
        
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return {
                "name": f"Level {level_number}",
                "platforms": [],
                "hazards": [],
                "pickups": [],
                "powerups": []
            }
    
    @staticmethod
    def save_level_data(level_number: int, data: Dict[str, Any]):
        """Save level data to JSON file."""
        filepath = f"levels/level_{level_number:02d}.json"
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=4)
