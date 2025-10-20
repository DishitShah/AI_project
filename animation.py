"""
Animation module for the Planetary Exploration Rover.
Creates animated GIF showing rover movement with rule triggers.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import ListedColormap
import numpy as np
from typing import List, Tuple, Dict
from environment import Environment, TerrainType


class RoverAnimator:
    """
    Creates animated visualization of rover navigation.
    """
    
    # Color scheme
    TERRAIN_COLORS = {
        TerrainType.FLAT: '#F5DEB3',
        TerrainType.SANDY: '#F4A460',
        TerrainType.RADIATION_SPOT: '#FF6347',
        TerrainType.ROCKY: '#2F4F4F',
        TerrainType.RECHARGE_STATION: '#32CD32'
    }
    
    def __init__(self, environment: Environment):
        """Initialize animator with environment."""
        self.env = environment
        
    def create_terrain_grid(self) -> np.ndarray:
        """Create numerical representation of terrain."""
        terrain_map = {
            TerrainType.FLAT: 0,
            TerrainType.SANDY: 1,
            TerrainType.RADIATION_SPOT: 2,
            TerrainType.ROCKY: 3,
            TerrainType.RECHARGE_STATION: 4
        }
        
        grid = np.zeros((self.env.height, self.env.width))
        for y in range(self.env.height):
            for x in range(self.env.width):
                terrain = self.env.grid[y, x]
                grid[y, x] = terrain_map[terrain]
        
        return grid
    
    def animate_rover_journey(self, path: List[Tuple[int, int]], 
                              battery_history: List[int],
                              events: List[Dict],
                              start: Tuple[int, int],
                              goal: Tuple[int, int],
                              heuristic_name: str,
                              save_path: str = "rover_animation.gif"):
        """
        Create animated GIF of rover's journey.
        
        Args:
            path: List of (x, y) positions rover visited
            battery_history: Battery level at each step
            events: List of special events (recharge, backtrack, etc.)
            start: Start position
            goal: Goal position
            heuristic_name: Name of heuristic used
            save_path: Path to save GIF
        """
        # Setup figure
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
        
        # Prepare terrain grid
        grid = self.create_terrain_grid()
        colors = [
            self.TERRAIN_COLORS[TerrainType.FLAT],
            self.TERRAIN_COLORS[TerrainType.SANDY],
            self.TERRAIN_COLORS[TerrainType.RADIATION_SPOT],
            self.TERRAIN_COLORS[TerrainType.ROCKY],
            self.TERRAIN_COLORS[TerrainType.RECHARGE_STATION]
        ]
        cmap = ListedColormap(colors)
        
        # Plot terrain on left axis
        ax1.imshow(grid, cmap=cmap, origin='lower', aspect='equal')
        ax1.set_xlim(-0.5, self.env.width - 0.5)
        ax1.set_ylim(-0.5, self.env.height - 0.5)
        ax1.set_xlabel('X Coordinate', fontsize=12)
        ax1.set_ylabel('Y Coordinate', fontsize=12)
        ax1.set_title(f'Rover Navigation - {heuristic_name.replace("_", " ").title()}', 
                     fontsize=14, fontweight='bold')
        
        # Mark start and goal
        ax1.plot(start[0], start[1], 'go', markersize=15, 
                label='Start', zorder=5, markeredgecolor='darkgreen', markeredgewidth=2)
        ax1.plot(goal[0], goal[1], 'r*', markersize=25, 
                label='Goal', zorder=5, markeredgecolor='darkred', markeredgewidth=2)
        
        # Initialize rover marker (blue circle)
        rover_marker, = ax1.plot([], [], 'o', color='#1E90FF', markersize=18, 
                                label='Rover', zorder=10, markeredgecolor='navy', markeredgewidth=2)
        
        # Initialize path trail (cyan line)
        path_trail, = ax1.plot([], [], '-', color='cyan', linewidth=3, 
                              alpha=0.6, zorder=4, label='Path Trail')
        
        # Legend for left plot
        legend_elements = [
            mpatches.Patch(color=self.TERRAIN_COLORS[TerrainType.FLAT], label='Flat (5)'),
            mpatches.Patch(color=self.TERRAIN_COLORS[TerrainType.SANDY], label='Sandy (10)'),
            mpatches.Patch(color=self.TERRAIN_COLORS[TerrainType.RADIATION_SPOT], label='Radiation (15)'),
            mpatches.Patch(color=self.TERRAIN_COLORS[TerrainType.ROCKY], label='Rocky (∞)'),
            mpatches.Patch(color=self.TERRAIN_COLORS[TerrainType.RECHARGE_STATION], label='Recharge'),
        ]
        ax1.legend(handles=legend_elements, loc='upper left', fontsize=9)
        
        # Setup battery plot on right axis
        ax2.set_xlim(0, len(battery_history))
        ax2.set_ylim(0, 105)
        ax2.axhline(y=20, color='red', linestyle='--', linewidth=2, label='Critical (20%)')
        ax2.axhline(y=25, color='orange', linestyle='--', linewidth=2, label='Low (25%)')
        ax2.fill_between([0, len(battery_history)], 0, 20, alpha=0.2, color='red')
        ax2.fill_between([0, len(battery_history)], 20, 25, alpha=0.2, color='orange')
        ax2.set_xlabel('Step', fontsize=12)
        ax2.set_ylabel('Battery Level (%)', fontsize=12)
        ax2.set_title('Battery Level Over Time', fontsize=14, fontweight='bold')
        ax2.grid(True, alpha=0.3)
        ax2.legend(loc='lower left', fontsize=10)
        
        # Initialize battery line
        battery_line, = ax2.plot([], [], 'b-', linewidth=3, label='Battery')
        battery_point, = ax2.plot([], [], 'bo', markersize=10)
        
        # Text annotations - positioned to avoid overlap with legends and axes
        # Step info: bottom left of map
        step_text = ax1.text(0.02, 0.02, '', transform=ax1.transAxes,
                           fontsize=10, verticalalignment='bottom',
                           bbox=dict(boxstyle='round', facecolor='white', alpha=0.9, edgecolor='black'))
        
        # Event info: bottom right of map
        event_text = ax1.text(0.98, 0.02, '', transform=ax1.transAxes,
                            fontsize=10, verticalalignment='bottom', horizontalalignment='right',
                            bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.9, edgecolor='orange', linewidth=2))
        
        # Battery info: top right of battery graph (away from legend)
        battery_text = ax2.text(0.98, 0.50, '', transform=ax2.transAxes,
                               fontsize=10, verticalalignment='center', horizontalalignment='right',
                               bbox=dict(boxstyle='round', facecolor='lightblue', alpha=0.9, edgecolor='blue'))
        
        # Animation function
        def init():
            """Initialize animation."""
            rover_marker.set_data([], [])
            path_trail.set_data([], [])
            battery_line.set_data([], [])
            battery_point.set_data([], [])
            step_text.set_text('')
            event_text.set_text('')
            battery_text.set_text('')
            return rover_marker, path_trail, battery_line, battery_point, step_text, event_text, battery_text
        
        def animate(frame):
            """Update animation for each frame."""
            if frame >= len(path):
                frame = len(path) - 1
            
            # Current position
            current_pos = path[frame]
            current_battery = battery_history[frame]
            
            # Update rover position
            rover_marker.set_data([current_pos[0]], [current_pos[1]])
            
            # Update path trail
            trail_x = [pos[0] for pos in path[:frame+1]]
            trail_y = [pos[1] for pos in path[:frame+1]]
            path_trail.set_data(trail_x, trail_y)
            
            # Update battery plot
            battery_line.set_data(range(frame+1), battery_history[:frame+1])
            battery_point.set_data([frame], [current_battery])
            
            # Get current terrain
            terrain = self.env.get_terrain(current_pos[0], current_pos[1])
            terrain_name = terrain.name.replace('_', ' ').title()
            
            # Update step text
            step_info = f"Step: {frame}\n"
            step_info += f"Position: {current_pos}\n"
            step_info += f"Terrain: {terrain_name}"
            step_text.set_text(step_info)
            
            # Update battery text
            battery_info = f"Battery: {current_battery}%"
            if current_battery < 20:
                battery_info += "\n⚠️ CRITICAL!"
            elif current_battery <= 25:
                battery_info += "\n⚡ LOW"
            battery_text.set_text(battery_info)
            
            # Check for events at this step
            event_info = ""
            for event in events:
                if event['step'] == frame:
                    event_type = event['type']
                    if event_type == 'recharge':
                        event_info = "🔋 RECHARGED!\nBattery: 100%"
                        # Flash effect for recharge
                        rover_marker.set_color('lime')
                        rover_marker.set_markersize(22)
                    elif event_type == 'backtrack':
                        event_info = "⚠️ BACKTRACK!\nHazard Detected"
                        rover_marker.set_color('red')
                        rover_marker.set_markersize(22)
                    elif event_type == 'critical_battery':
                        event_info = "🔋 OVERRIDE!\nSeeking Recharge"
                        rover_marker.set_color('orange')
                        rover_marker.set_markersize(22)
                    elif event_type == 'low_battery':
                        event_info = "⚡ LOW BATTERY!\nNearby Station"
                        rover_marker.set_color('yellow')
                        rover_marker.set_markersize(22)
                    break
            
            # Reset rover color if no event
            if not event_info:
                rover_marker.set_color('#1E90FF')
                rover_marker.set_markersize(18)
            
            event_text.set_text(event_info)
            
            return rover_marker, path_trail, battery_line, battery_point, step_text, event_text, battery_text
        
        # Create animation
        print(f"\n🎬 Creating animation with {len(path)} frames...")
        anim = FuncAnimation(fig, animate, init_func=init,
                           frames=len(path), interval=500,  # 500ms per frame
                           blit=True, repeat=True)
        
        # Save as GIF
        print(f"💾 Saving animation to {save_path}...")
        writer = PillowWriter(fps=2)  # 2 frames per second
        anim.save(save_path, writer=writer, dpi=100)
        
        plt.close()
        print(f"✅ Animation saved successfully!")
        
        return save_path


def create_animation_with_events(env: Environment, 
                                 rover_path: List[Tuple[int, int]],
                                 battery_history: List[int],
                                 start: Tuple[int, int],
                                 goal: Tuple[int, int],
                                 heuristic_name: str,
                                 save_path: str = "rover_animation.gif") -> str:
    """
    Helper function to create animation with automatic event detection.
    
    Args:
        env: Environment instance
        rover_path: Complete path rover took
        battery_history: Battery levels at each step
        start: Start position
        goal: Goal position
        heuristic_name: Heuristic used
        save_path: Output file path
        
    Returns:
        Path to saved animation
    """
    # Detect events from path and battery history
    events = []
    
    for i in range(len(rover_path)):
        pos = rover_path[i]
        battery = battery_history[i]
        
        # Check for recharge
        if i > 0 and battery_history[i] > battery_history[i-1] + 50:
            events.append({
                'step': i,
                'type': 'recharge',
                'position': pos
            })
        
        # Check for critical battery
        elif battery < 20 and i > 0:
            events.append({
                'step': i,
                'type': 'critical_battery',
                'position': pos
            })
        
        # Check for low battery
        elif 20 <= battery <= 25 and i > 0:
            # Check if near recharge station
            nearest_station = env.find_nearest_recharge_station(pos[0], pos[1])
            if nearest_station:
                dist = env.euclidean_distance(pos, nearest_station)
                if dist <= 2:
                    events.append({
                        'step': i,
                        'type': 'low_battery',
                        'position': pos
                    })
        
        # Check for backtrack (position repeats)
        if i > 1 and rover_path[i] == rover_path[i-2]:
            events.append({
                'step': i,
                'type': 'backtrack',
                'position': pos
            })
    
    # Create animator and generate GIF
    animator = RoverAnimator(env)
    return animator.animate_rover_journey(
        rover_path, battery_history, events,
        start, goal, heuristic_name, save_path
    )
