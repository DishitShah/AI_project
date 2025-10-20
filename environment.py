"""
Environment module for the Planetary Exploration Rover.
Defines terrain types, grid world, and environment dynamics.
"""

import numpy as np
from enum import Enum
from typing import Tuple, List, Optional

class TerrainType(Enum):
    """Enumeration of terrain types with their associated battery costs."""
    FLAT = 5
    SANDY = 10
    RADIATION_SPOT = 15
    ROCKY = 1000  # Impassable
    RECHARGE_STATION = 0  # No cost, recharges battery


class Environment:
    """
    Represents the Mars environment as a 2D grid with different terrain types.
    """
    
    def __init__(self, width: int = 20, height: int = 20):
        """
        Initialize the environment.
        
        Args:
            width: Grid width
            height: Grid height
        """
        self.width = width
        self.height = height
        self.grid = np.full((height, width), TerrainType.FLAT, dtype=object)
        self.recharge_stations = []
        
    def set_terrain(self, x: int, y: int, terrain: TerrainType):
        """Set terrain type at a specific position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            self.grid[y, x] = terrain
            if terrain == TerrainType.RECHARGE_STATION:
                self.recharge_stations.append((x, y))
    
    def get_terrain(self, x: int, y: int) -> Optional[TerrainType]:
        """Get terrain type at a specific position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.grid[y, x]
        return None
    
    def is_passable(self, x: int, y: int) -> bool:
        """Check if a position is passable (not rocky or out of bounds)."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return False
        terrain = self.grid[y, x]
        return terrain != TerrainType.ROCKY
    
    def is_hazardous(self, x: int, y: int) -> bool:
        """
        Check if terrain at position is hazardous.
        
        HAZARDOUS (triggers RULE 3 backtrack):
        - RADIATION_SPOT only
        
        NOT hazardous (safe to traverse):
        - FLAT, SANDY, RECHARGE_STATION
        """
        terrain = self.get_terrain(x, y)
        return terrain == TerrainType.RADIATION_SPOT
    
    def get_movement_cost(self, x: int, y: int) -> int:
        """Get battery cost for moving to a position."""
        terrain = self.get_terrain(x, y)
        if terrain is None:
            return float('inf')
        return terrain.value
    
    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        """
        Get all valid neighbors (8-directional movement).
        Returns list of (x, y) tuples.
        """
        neighbors = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if self.is_passable(nx, ny):
                    neighbors.append((nx, ny))
        return neighbors
    
    def create_sample_environment(self):
        """Create a sample Mars environment with various terrain types."""
        # Set random rocky obstacles
        np.random.seed(42)
        for _ in range(30):
            x, y = np.random.randint(0, self.width), np.random.randint(0, self.height)
            self.set_terrain(x, y, TerrainType.ROCKY)
        
        # Set sandy areas
        for _ in range(25):
            x, y = np.random.randint(0, self.width), np.random.randint(0, self.height)
            self.set_terrain(x, y, TerrainType.SANDY)
        
        # Set radiation spots
        for _ in range(15):
            x, y = np.random.randint(0, self.width), np.random.randint(0, self.height)
            self.set_terrain(x, y, TerrainType.RADIATION_SPOT)
        
        # Place recharge stations strategically
        recharge_positions = [(5, 5), (15, 5), (10, 15), (5, 15)]
        for x, y in recharge_positions:
            self.set_terrain(x, y, TerrainType.RECHARGE_STATION)
        
        # Ensure start and goal are flat
        self.set_terrain(0, 0, TerrainType.FLAT)
        self.set_terrain(self.width - 1, self.height - 1, TerrainType.FLAT)
    
    def euclidean_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calculate Euclidean distance between two positions."""
        return np.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2)
    
    def find_nearest_recharge_station(self, x: int, y: int) -> Optional[Tuple[int, int]]:
        """Find the nearest recharge station to a given position."""
        if not self.recharge_stations:
            return None
        
        nearest = min(self.recharge_stations, 
                     key=lambda station: self.euclidean_distance((x, y), station))
        return nearest
