"""
Forced Radiation Encounter Demo
Creates a scenario where the rover MUST step on radiation to reach the goal,
demonstrating the backtracking behavior after stepping on hazardous terrain.
"""

import os
from environment import Environment, TerrainType
from rover import Rover
from reflex_agent import ReflexAgent
from path_planner import AStarPlanner
from animation import RoverAnimator
from visualization import RoverVisualizer


def create_forced_radiation_environment(width=12, height=12):
    """
    Create environment where radiation spots block all optimal paths.
    Rover MUST step on radiation to reach goal, triggering backtracking.
    """
    env = Environment(width, height)
    
    print("🌍 Creating forced radiation encounter scenario...\n")
    
    # Create a complete box around the goal with only radiation passages
    print("🪨 Creating complete barrier box...")
    
    # Build a wall box from (5,5) to (9,9) with gaps
    # Bottom wall (y=5)
    for x in range(5, 10):
        env.set_terrain(x, 5, TerrainType.ROCKY)
    
    # Top wall (y=9)
    for x in range(5, 10):
        env.set_terrain(x, 9, TerrainType.ROCKY)
    
    # Left wall (x=5)
    for y in range(5, 10):
        env.set_terrain(5, y, TerrainType.ROCKY)
    
    # Right wall (x=9)
    for y in range(5, 10):
        env.set_terrain(9, y, TerrainType.ROCKY)
    
    # Create ONE passage in bottom wall - replace rock with RADIATION
    print("☢️ Creating radiation passage - the ONLY way in...")
    env.set_terrain(7, 5, TerrainType.RADIATION_SPOT)  # Replace rock with radiation!
    
    # Make entrance path narrow with more rocks
    env.set_terrain(6, 4, TerrainType.ROCKY)
    env.set_terrain(8, 4, TerrainType.ROCKY)
    env.set_terrain(6, 3, TerrainType.ROCKY)
    env.set_terrain(8, 3, TerrainType.ROCKY)
    
    # Add sandy areas
    print("🏜️ Adding sandy terrain...")
    env.set_terrain(1, 1, TerrainType.SANDY)
    env.set_terrain(2, 1, TerrainType.SANDY)
    
    # Add recharge station
    print("🔋 Adding recharge station...")
    env.set_terrain(3, 3, TerrainType.RECHARGE_STATION)
    
    return env


def run_forced_encounter_simulation(env, start, goal):
    """Run simulation where rover WILL encounter radiation."""
    print(f"\n{'='*70}")
    print(f"  🚀 FORCED RADIATION ENCOUNTER DEMONSTRATION")
    print(f"{'='*70}")
    print(f"  Start: {start}")
    print(f"  Goal:  {goal}")
    print(f"  Objective: Rover must navigate through radiation zone")
    print(f"{'='*70}\n")
    
    rover = Rover(start_pos=start, battery_capacity=100)
    planner = AStarPlanner(env)
    reflex_agent = ReflexAgent(rover, env)
    events = []
    
    print("📍 Planning path (rover will plan through radiation)...\n")
    planned_path = planner.plan_path(start, goal, 'euclidean')
    
    if not planned_path:
        print("❌ No path found!")
        return None
    
    print(f"✅ Path planned: {len(planned_path)} steps")
    print(f"   ⚠️  Path includes radiation zones!\n")
    print("🎯 Beginning navigation...\n")
    print("-" * 70)
    
    current_idx = 1
    step = 0
    max_steps = 50
    radiation_encounters = 0
    backtrack_count = 0
    
    # Track if we've tried to avoid radiation spots
    attempted_radiation_spots = set()
    
    while rover.position != goal and step < max_steps:
        step += 1
        
        if current_idx >= len(planned_path):
            print(f"\n🔄 Replanning from {rover.position}...")
            planned_path = planner.plan_path(rover.position, goal, 'euclidean')
            if not planned_path:
                print("❌ No path to goal!")
                break
            current_idx = 1
            events.append({'step': len(rover.path_history), 'type': 'replan', 'position': rover.position})
            continue
        
        next_move = planned_path[current_idx]
        
        # Check if next move is radiation
        next_terrain = env.get_terrain(next_move[0], next_move[1])
        if next_terrain == TerrainType.RADIATION_SPOT:
            print(f"⚠️  Next position {next_move} is RADIATION_SPOT")
            print(f"   Rover will attempt to move there...")
            attempted_radiation_spots.add(next_move)
        
        action, override_target = reflex_agent.decide_action(next_move)
        
        if action == 'move':
            success = reflex_agent.execute_action(action, next_move)
            
            if success:
                current_idx += 1
                terrain = env.get_terrain(rover.position[0], rover.position[1])
                battery = rover.get_battery_percentage()
                
                icons = {
                    TerrainType.FLAT: '🟤 FLAT',
                    TerrainType.SANDY: '🟡 SANDY',
                    TerrainType.RADIATION_SPOT: '☢️  RADIATION',
                    TerrainType.RECHARGE_STATION: '🔋 RECHARGE',
                    TerrainType.ROCKY: '🪨 ROCKY'
                }
                
                terrain_str = icons.get(terrain, '❓ UNKNOWN')
                
                if terrain == TerrainType.RADIATION_SPOT:
                    radiation_encounters += 1
                    print(f"💥 Step {step:2d}: {str(rover.position):10} | {terrain_str:20} | Battery: {battery:5.1f}% ⚠️  HAZARD!")
                else:
                    print(f"   Step {step:2d}: {str(rover.position):10} | {terrain_str:20} | Battery: {battery:5.1f}%")
            else:
                print(f"\n⚠️  Move to {next_move} failed!")
                # Try alternate path
                planned_path = planner.plan_path(rover.position, goal, 'euclidean')
                if not planned_path:
                    break
                current_idx = 1
                continue
        
        elif action == 'recharge_override':
            print(f"\n🔋 Battery critical! Routing to recharge at {override_target}...")
            events.append({'step': len(rover.path_history), 'type': 'recharge_seek', 'position': rover.position})
            
            recharge_path = planner.plan_path(rover.position, override_target, 'euclidean')
            if recharge_path:
                for i in range(1, len(recharge_path)):
                    rover.move_to(recharge_path[i], env)
                    step += 1
                
                events.append({'step': len(rover.path_history), 'type': 'recharged', 'position': rover.position})
                print(f"✅ Battery recharged to 100%!\n")
                
                planned_path = planner.plan_path(rover.position, goal, 'euclidean')
                current_idx = 1
        
        elif action == 'backtrack':
            backtrack_count += 1
            print(f"\n{'🔴'*35}")
            print(f"  ☢️  RADIATION HAZARD DETECTED AT {rover.position}!")
            print(f"  🔙 BACKTRACKING to safe position: {rover.last_safe_position}")
            print(f"{'🔴'*35}")
            
            events.append({'step': len(rover.path_history), 'type': 'backtrack', 'position': rover.position})
            
            old_pos = rover.position
            reflex_agent.execute_action(action, None)
            
            print(f"\n✅ Backtracked from {old_pos} → {rover.position}")
            print(f"   Marking {old_pos} as hazardous...")
            print(f"   Searching for alternate path...\n")
            
            # Replan avoiding this radiation spot
            planned_path = planner.plan_path(rover.position, goal, 'euclidean')
            if not planned_path:
                print("❌ No safe path to goal!")
                break
            current_idx = 1
            
        else:
            print("\n🛑 Rover stopped!")
            break
    
    success = rover.position == goal
    
    print("-" * 70)
    print(f"\n{'='*70}")
    if success:
        print(f"  ✅ MISSION COMPLETE!")
    else:
        print(f"  ⚠️  MISSION INCOMPLETE")
    print(f"{'='*70}")
    print(f"  Final Position:         {rover.position}")
    print(f"  Goal Position:          {goal}")
    print(f"  Total Steps:            {len(rover.path_history)}")
    print(f"  Battery Remaining:      {rover.get_battery_percentage():.1f}%")
    print(f"  Recharges:              {rover.recharge_count}")
    print(f"  Radiation Encounters:   {radiation_encounters}")
    print(f"  Backtrack Events:       {backtrack_count}")
    print(f"{'='*70}\n")
    
    return {
        'success': success,
        'rover': rover,
        'events': events,
        'heuristic': 'euclidean',
        'steps': len(rover.path_history),
        'backtracks': backtrack_count,
        'radiation_encounters': radiation_encounters
    }


def main():
    """Main execution."""
    print("\n" + "="*70)
    print("  ☢️  FORCED RADIATION ENCOUNTER - BACKTRACKING DEMO")
    print("="*70 + "\n")
    
    os.makedirs('output', exist_ok=True)
    
    # Create environment where radiation is unavoidable
    env = create_forced_radiation_environment(12, 12)
    
    start = (1, 1)
    goal = (7, 7)  # Inside the box!
    
    # Run simulation
    result = run_forced_encounter_simulation(env, start, goal)
    
    if result:
        print("📊 Generating visualizations...\n")
        
        stats = {
            'path_length': result['steps'],
            'distance_traveled': result['rover'].total_distance_traveled,
            'final_battery': result['rover'].get_battery_percentage(),
            'recharge_count': result['rover'].recharge_count,
            'nodes_expanded': f"Backtracks: {result['backtracks']}, Radiation hits: {result['radiation_encounters']}"
        }
        
        # Static visualization
        visualizer = RoverVisualizer(env)
        visualizer.visualize_single_run(
            path=result['rover'].path_history,
            battery_history=result['rover'].battery_history,
            heuristic_name='euclidean',
            stats=stats,
            save_path='output/forced_radiation_encounter.png'
        )
        print("✅ Static image: output/forced_radiation_encounter.png")
        
        # Animated GIF
        print("\n🎬 Creating animated GIF showing radiation encounters and backtracking...\n")
        animator = RoverAnimator(env)
        animator.animate_rover_journey(
            path=result['rover'].path_history,
            battery_history=result['rover'].battery_history,
            events=result['events'],
            start=start,
            goal=goal,
            heuristic_name='euclidean',
            save_path='output/forced_radiation_encounter.gif'
        )
        print("✅ Animation: output/forced_radiation_encounter.gif")
        
        print("\n" + "="*70)
        print("  🎉 BACKTRACKING DEMONSTRATION COMPLETE!")
        print("  📁 Check 'output' folder:")
        print("     - forced_radiation_encounter.png")
        print("     - forced_radiation_encounter.gif")
        print("\n  This demo shows the rover:")
        print("     1. Planning through radiation zones")
        print("     2. Stepping ON radiation spots")
        print("     3. Detecting the hazard AFTER stepping on it")
        print("     4. Backtracking to last safe position")
        print("     5. Replanning alternate route")
        print("="*70 + "\n")
    else:
        print("\n❌ Simulation failed.\n")


if __name__ == "__main__":
    main()
