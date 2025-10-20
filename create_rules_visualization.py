"""
Create a clear, annotated grid visualization showing where each of the 4 rules
would be triggered during a rover mission.
"""

from environment import Environment, TerrainType
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch
import numpy as np


def create_annotated_rules_grid():
    """
    Create a grid with clear annotations showing all 4 rules.
    """
    
    env = Environment(width=15, height=15)
    
    # Fill with flat terrain
    for y in range(15):
        for x in range(15):
            env.set_terrain(x, y, TerrainType.FLAT)
    
    print("\n" + "="*70)
    print("CREATING 4 RULES DEMONSTRATION GRID")
    print("="*70)
    
    # RULE 2: Rocky obstacles
    print("\n🪨 RULE 2: Avoid Impassable Obstacles")
    for y in range(5, 11):
        env.set_terrain(7, y, TerrainType.ROCKY)
    for x in range(4, 7):
        env.set_terrain(x, 8, TerrainType.ROCKY)
    env.set_terrain(11, 10, TerrainType.ROCKY)
    env.set_terrain(11, 11, TerrainType.ROCKY)
    rocky_count = 10
    print(f"   Placed {rocky_count} rocky obstacles that must be avoided")
    
    # RULE 3: Hazardous terrain
    print("\n⚠️  RULE 3: Backtrack from Hazardous Terrain")
    env.set_terrain(5, 4, TerrainType.SANDY)
    env.set_terrain(5, 5, TerrainType.SANDY)
    env.set_terrain(9, 6, TerrainType.RADIATION_SPOT)
    env.set_terrain(10, 6, TerrainType.RADIATION_SPOT)
    print(f"   Placed hazardous zones (sandy + radiation)")
    print(f"   If rover enters, it will backtrack to last safe position")
    
    # RULE 4: Nearby recharge station
    print("\n⚡ RULE 4: Low Battery + Nearby Station")
    env.set_terrain(3, 2, TerrainType.RECHARGE_STATION)
    print(f"   Station at (3,2) - Close to start")
    print(f"   When battery is 20-25% and station within 2 units")
    print(f"   → Triggers proactive recharge")
    
    # RULE 1: Distant recharge station
    print("\n🚨 RULE 1: Critical Battery")
    env.set_terrain(12, 12, TerrainType.RECHARGE_STATION)
    print(f"   Station at (12,12) - Far from mid-journey")
    print(f"   When battery < 20% → Must seek nearest station")
    
    print(f"\n✅ Grid created with all rule trigger zones!")
    print("="*70)
    
    return env


def visualize_all_rules():
    """
    Create comprehensive visualization with annotations for all 4 rules.
    """
    
    env = create_annotated_rules_grid()
    
    # Create figure
    fig = plt.figure(figsize=(18, 10))
    
    # Main grid
    ax = plt.subplot(1, 2, 1)
    
    # Plot terrain
    grid = np.zeros((env.height, env.width, 3))
    terrain_colors = {
        TerrainType.FLAT: np.array([144, 238, 144]) / 255,  # lightgreen
        TerrainType.SANDY: np.array([245, 222, 179]) / 255,  # wheat
        TerrainType.RADIATION_SPOT: np.array([128, 0, 128]) / 255,  # purple
        TerrainType.ROCKY: np.array([105, 105, 105]) / 255,  # dimgray
        TerrainType.RECHARGE_STATION: np.array([0, 255, 255]) / 255  # cyan
    }
    
    for y in range(env.height):
        for x in range(env.width):
            terrain = env.get_terrain(x, y)
            grid[env.height - 1 - y, x] = terrain_colors[terrain]
    
    ax.imshow(grid, origin='upper', extent=[0, env.width, 0, env.height])
    ax.set_xlim(0, env.width)
    ax.set_ylim(0, env.height)
    ax.set_xticks(range(env.width + 1))
    ax.set_yticks(range(env.height + 1))
    ax.grid(True, alpha=0.3)
    ax.set_xlabel('X Coordinate', fontsize=12, fontweight='bold')
    ax.set_ylabel('Y Coordinate', fontsize=12, fontweight='bold')
    ax.set_title('4 REFLEX AGENT RULES - DEMONSTRATION GRID', 
                 fontsize=14, fontweight='bold', pad=20)
    
    # Mark start and goal
    start = (1, 1)
    goal = (13, 13)
    
    ax.plot(start[0] + 0.5, start[1] + 0.5, 'o', color='red', markersize=20, 
            markeredgewidth=3, markeredgecolor='darkred', label='START', zorder=10)
    ax.plot(goal[0] + 0.5, goal[1] + 0.5, '*', color='gold', markersize=30, 
            markeredgewidth=2, markeredgecolor='orange', label='GOAL', zorder=10)
    
    # RULE 4 annotation (Proactive recharge)
    ax.add_patch(FancyBboxPatch((2.1, 1.1), 1.8, 1.8, boxstyle="round,pad=0.1",
                                edgecolor='yellow', facecolor='yellow', alpha=0.3, linewidth=3))
    ax.text(3, 0.5, 'RULE 4', fontsize=13, fontweight='bold', color='orange',
            ha='center', bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))
    ax.text(3, 0.2, 'Low Battery\n+ Nearby', fontsize=8, ha='center', fontstyle='italic')
    
    # RULE 3 annotations (Hazards)
    ax.add_patch(FancyBboxPatch((4.6, 3.6), 1.8, 2.3, boxstyle="round,pad=0.1",
                                edgecolor='red', facecolor='red', alpha=0.2, linewidth=3))
    ax.text(5.5, 3.2, 'RULE 3', fontsize=13, fontweight='bold', color='darkred',
            ha='center', bbox=dict(boxstyle='round', facecolor='red', alpha=0.7))
    ax.text(5.5, 2.9, 'Hazard\nBacktrack', fontsize=8, ha='center', color='white', fontstyle='italic')
    
    ax.add_patch(FancyBboxPatch((8.6, 5.6), 2.3, 1.3, boxstyle="round,pad=0.1",
                                edgecolor='red', facecolor='red', alpha=0.2, linewidth=3))
    ax.text(9.8, 5.3, 'RULE 3', fontsize=12, fontweight='bold', color='darkred',
            ha='center', bbox=dict(boxstyle='round', facecolor='red', alpha=0.7))
    
    # RULE 2 annotation (Obstacles)
    ax.add_patch(FancyBboxPatch((3.6, 7.6), 3.8, 1.3, boxstyle="round,pad=0.1",
                                edgecolor='cyan', facecolor='cyan', alpha=0.2, linewidth=3))
    ax.text(5.5, 9.2, 'RULE 2: Avoid Obstacles', fontsize=12, fontweight='bold', color='darkblue',
            ha='center', bbox=dict(boxstyle='round', facecolor='cyan', alpha=0.7))
    
    ax.add_patch(FancyBboxPatch((6.6, 4.6), 1.3, 6.8, boxstyle="round,pad=0.1",
                                edgecolor='cyan', facecolor='cyan', alpha=0.2, linewidth=3))
    ax.text(7.2, 4.2, 'RULE 2', fontsize=11, fontweight='bold', color='darkblue',
            ha='center', bbox=dict(boxstyle='round', facecolor='cyan', alpha=0.7))
    
    # RULE 1 annotation (Critical battery)
    ax.add_patch(FancyBboxPatch((11.1, 11.1), 1.8, 1.8, boxstyle="round,pad=0.1",
                                edgecolor='orange', facecolor='orange', alpha=0.3, linewidth=3))
    ax.text(12, 13.5, 'RULE 1', fontsize=13, fontweight='bold', color='darkorange',
            ha='center', bbox=dict(boxstyle='round', facecolor='orange', alpha=0.7))
    ax.text(12, 13.2, 'Critical\nBattery', fontsize=8, ha='center', fontstyle='italic')
    
    # Legend
    legend_elements = [
        mpatches.Patch(color='lightgreen', label='Flat Terrain (Cost: 5)'),
        mpatches.Patch(color='wheat', label='Sandy - Hazard (Cost: 10)'),
        mpatches.Patch(color='purple', label='Radiation - Hazard (Cost: 15)'),
        mpatches.Patch(color='dimgray', label='Rocky - Impassable'),
        mpatches.Patch(color='cyan', label='Recharge Station'),
    ]
    ax.legend(handles=legend_elements, loc='upper left', fontsize=9, framealpha=0.9)
    
    # RIGHT PANEL: Rule descriptions
    ax2 = plt.subplot(1, 2, 2)
    ax2.axis('off')
    
    ax2.text(0.5, 0.97, 'REFLEX AGENT RULES', ha='center', fontsize=16, 
             fontweight='bold', transform=ax2.transAxes)
    ax2.text(0.5, 0.94, 'Complete Implementation Guide', ha='center', fontsize=12, 
             fontstyle='italic', transform=ax2.transAxes, color='gray')
    
    # Rule boxes with detailed explanations
    rules = [
        {
            'num': '1',
            'title': 'CRITICAL BATTERY (<20%)',
            'color': '#FFB366',
            'trigger': 'Battery level drops below 20%',
            'action': 'Override current goal → Seek nearest recharge station immediately',
            'priority': 'HIGHEST',
            'example': 'At position (8,9) with 15% battery → Navigate to station at (12,12)',
            'y_start': 0.84
        },
        {
            'num': '2',
            'title': 'AVOID IMPASSABLE OBSTACLES',
            'color': '#66D9FF',
            'trigger': 'Rocky terrain blocks path',
            'action': 'A* planner automatically routes around obstacles during path planning',
            'priority': 'Built into planning',
            'example': 'Path from (1,1) to (13,13) navigates around 10 rocky obstacles',
            'y_start': 0.67
        },
        {
            'num': '3',
            'title': 'BACKTRACK FROM HAZARDS',
            'color': '#FF6B6B',
            'trigger': 'Rover enters sandy or radiation terrain',
            'action': 'Return to last safe position + Replan path avoiding hazard',
            'priority': 'HIGH (after critical battery)',
            'example': 'Enter sandy terrain at (5,4) → Backtrack to (4,4) → Replan',
            'y_start': 0.50
        },
        {
            'num': '4',
            'title': 'PROACTIVE RECHARGE',
            'color': '#90EE90',
            'trigger': 'Battery 20-25% AND station within distance ≤ 2 units',
            'action': 'Preventive recharge before battery becomes critical',
            'priority': 'MEDIUM (preventive)',
            'example': 'At (2,3) with 23% battery, station at (3,2) distance=1.41 → Recharge',
            'y_start': 0.33
        }
    ]
    
    for rule in rules:
        y = rule['y_start']
        
        # Rule box
        box = FancyBboxPatch((0.03, y - 0.14), 0.94, 0.14, transform=ax2.transAxes,
                             boxstyle="round,pad=0.008", edgecolor=rule['color'],
                             facecolor=rule['color'], alpha=0.2, linewidth=2)
        ax2.add_patch(box)
        
        # Rule number circle
        circle = Circle((0.06, y - 0.07), 0.025, transform=ax2.transAxes,
                       color=rule['color'], zorder=10)
        ax2.add_patch(circle)
        ax2.text(0.06, y - 0.07, rule['num'], ha='center', va='center',
                fontsize=14, fontweight='bold', color='white', transform=ax2.transAxes)
        
        # Title
        ax2.text(0.10, y - 0.02, rule['title'], fontsize=11, fontweight='bold',
                transform=ax2.transAxes, color='black')
        
        # Trigger
        ax2.text(0.10, y - 0.05, f"Trigger: {rule['trigger']}", fontsize=8,
                transform=ax2.transAxes, family='monospace')
        
        # Action
        ax2.text(0.10, y - 0.08, f"Action: {rule['action']}", fontsize=8,
                transform=ax2.transAxes, family='monospace', style='italic')
        
        # Priority
        ax2.text(0.10, y - 0.11, f"Priority: {rule['priority']}", fontsize=8,
                transform=ax2.transAxes, fontweight='bold', color=rule['color'])
        
        # Example
        ax2.text(0.10, y - 0.135, f"Example: {rule['example']}", fontsize=7,
                transform=ax2.transAxes, family='monospace', color='gray', style='italic')
    
    # Footer
    ax2.text(0.5, 0.15, 'GRID DEMONSTRATES ALL 4 RULES', ha='center', fontsize=13,
             fontweight='bold', transform=ax2.transAxes, 
             bbox=dict(boxstyle='round', facecolor='lightgreen', alpha=0.5))
    
    ax2.text(0.5, 0.10, 'Mission: Navigate from (1,1) to (13,13)', ha='center', fontsize=10,
             transform=ax2.transAxes, family='monospace')
    
    ax2.text(0.5, 0.06, '• Avoid 10 rocky obstacles (Rule 2)', ha='center', fontsize=9,
             transform=ax2.transAxes)
    ax2.text(0.5, 0.03, '• Backtrack from 4 hazard zones (Rule 3)', ha='center', fontsize=9,
             transform=ax2.transAxes)
    ax2.text(0.5, 0.00, '• Use 2 recharge stations strategically (Rules 1 & 4)', ha='center', fontsize=9,
             transform=ax2.transAxes)
    
    plt.tight_layout()
    
    # Save
    output_file = 'output/ALL_RULES_ANNOTATED_GRID.png'
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    print(f"\n💾 Visualization saved: {output_file}")
    plt.close()
    
    print(f"\n✅ Complete! This grid shows:")
    print(f"   🚨 RULE 1: Critical battery station at (12,12)")
    print(f"   🪨 RULE 2: 10 rocky obstacles to navigate around")
    print(f"   ⚠️  RULE 3: 4 hazardous zones requiring backtracking")
    print(f"   ⚡ RULE 4: Nearby station at (3,2) for proactive recharge")
    print(f"\n📁 Check: {output_file}")


if __name__ == "__main__":
    import os
    os.makedirs('output', exist_ok=True)
    
    visualize_all_rules()
    
    print(f"\n" + "="*70)
    print(f"✅ ALL 4 RULES GRID CREATED!")
    print(f"="*70)
    print(f"\nThis visualization clearly shows:")
    print(f"  1. Where each rule would be triggered")
    print(f"  2. How the rules work together")
    print(f"  3. The priority system")
    print(f"  4. Real examples for each rule")
    print(f"\n🌟 Perfect for demonstrating complete implementation!")
