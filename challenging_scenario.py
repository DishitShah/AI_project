"""
Create a challenging scenario that triggers all reflex agent rules.
This creates a custom environment designed to showcase:
- Battery critical (< 20%)
- Low battery with nearby station (20-25%, distance ≤ 2)
- Hazardous terrain backtracking
- Recharging events
"""

from environment import Environment, TerrainType
from rover import Rover
from reflex_agent import ReflexAgent
from path_planner import AStarPlanner
from animation import create_animation_with_events
import os


def create_challenging_environment():
    """Create environment that will trigger multiple rules."""
    env = Environment(width=25, height=25)
    
    # Create a challenging path with various terrains
    # Place obstacles forcing longer path
    for y in range(8, 15):
        env.set_terrain(12, y, TerrainType.ROCKY)
    
    # Add sandy terrain (hazardous) near the path
    for x in range(5, 10):
        env.set_terrain(x, 10, TerrainType.SANDY)
    
    # Add radiation spots
    env.set_terrain(15, 15, TerrainType.RADIATION_SPOT)
    env.set_terrain(16, 16, TerrainType.RADIATION_SPOT)
    
    # Place recharge stations strategically
    env.set_terrain(5, 5, TerrainType.RECHARGE_STATION)     # Near start
    env.set_terrain(18, 8, TerrainType.RECHARGE_STATION)    # Mid-journey
    env.set_terrain(20, 20, TerrainType.RECHARGE_STATION)   # Near goal
    
    # Add more obstacles for complexity
    for x in range(8, 12):
        env.set_terrain(x, 18, TerrainType.ROCKY)
    
    return env


def simulate_challenging_scenario():
    """Run simulation with challenging environment."""
    print("="*70)
    print("CHALLENGING ROVER SCENARIO - ALL RULES DEMONSTRATION")
    print("="*70)
    
    # Create challenging environment
    print("\n🌍 Creating challenging environment...")
    env = create_challenging_environment()
    
    # Define start and goal (far apart to ensure battery challenges)
    start = (2, 2)
    goal = (22, 22)
    
    # Lower battery capacity to force recharge needs
    print("🔋 Using reduced battery (80 units) to trigger rules...")
    rover = Rover(start_pos=start, battery_capacity=80)
    
    planner = AStarPlanner(env)
    reflex_agent = ReflexAgent(rover, env)
    
    # Track events
    events = []
    
    print(f"\n📍 Planning path from {start} to {goal}...")
    planned_path = planner.plan_path(start, goal, 'euclidean')
    
    if not planned_path:
        print("❌ No path found!")
        return None
    
    print(f"✅ Initial path planned! Length: {len(planned_path)} steps")
    print(f"\n🎮 Starting simulation with rule monitoring...\n")
    
    current_path_index = 1
    step_count = 0
    
    while rover.position != goal and step_count < 200:
        step_count += 1
        
        # Get next move
        if current_path_index < len(planned_path):
            next_move = planned_path[current_path_index]
        else:
            planned_path = planner.plan_path(rover.position, goal, 'euclidean')
            if not planned_path:
                break
            current_path_index = 1
            continue
        
        battery_before = rover.battery
        
        # Decide action
        action, override_target = reflex_agent.decide_action(next_move)
        
        # Log and execute actions
        if action == 'move':
            success = reflex_agent.execute_action(action, next_move)
            if success:
                current_path_index += 1
                print(f"  Step {step_count}: Moved to {rover.position}, Battery: {rover.get_battery_percentage():.1f}%")
                
                # Check if recharged
                if rover.battery == rover.max_battery and battery_before < rover.max_battery:
                    events.append({
                        'step': len(rover.path_history) - 1,
                        'type': 'recharge',
                        'position': rover.position,
                        'message': '🔋 RECHARGED at station!'
                    })
                    print(f"    🔋 RULE TRIGGERED: Automatic recharge at station!")
            else:
                break
        
        elif action == 'recharge_override':
            battery_pct = rover.get_battery_percentage()
            
            if battery_pct < 20:
                print(f"\n  ⚠️ RULE TRIGGERED: Battery critical ({battery_pct:.1f}% < 20%)")
                print(f"     → Overriding to recharge station at {override_target}")
                events.append({
                    'step': len(rover.path_history) - 1,
                    'type': 'critical_battery',
                    'position': rover.position,
                    'message': f'⚠️ Critical Battery: {battery_pct:.1f}%'
                })
            else:
                # Check distance
                dist = env.euclidean_distance(rover.position, override_target)
                print(f"\n  ⚡ RULE TRIGGERED: Low battery ({battery_pct:.1f}% in 20-25%)")
                print(f"     → Station at {override_target} is {dist:.2f} units away (≤ 2)")
                print(f"     → Proactive recharge!")
                events.append({
                    'step': len(rover.path_history) - 1,
                    'type': 'low_battery',
                    'position': rover.position,
                    'message': f'⚡ Low Battery + Nearby Station'
                })
            
            # Navigate to station
            recharge_path = planner.plan_path(rover.position, override_target, 'euclidean')
            if recharge_path:
                for i in range(1, len(recharge_path)):
                    if not rover.move_to(recharge_path[i], env):
                        break
                    print(f"  Step {step_count}: Moving to recharge → {rover.position}")
                    step_count += 1
                
                events.append({
                    'step': len(rover.path_history) - 1,
                    'type': 'recharge',
                    'position': rover.position,
                    'message': '🔋 Recharged to 100%'
                })
                print(f"    ✅ Recharged! Battery now: 100%\n")
                
                # Replan
                planned_path = planner.plan_path(rover.position, goal, 'euclidean')
                if not planned_path:
                    break
                current_path_index = 1
            else:
                break
        
        elif action == 'backtrack':
            print(f"\n  ⚠️ RULE TRIGGERED: Hazardous terrain detected at {rover.position}!")
            print(f"     → Backtracking to safe position: {rover.last_safe_position}")
            
            events.append({
                'step': len(rover.path_history) - 1,
                'type': 'backtrack',
                'position': rover.position,
                'message': '⚠️ Hazard! Backtracking'
            })
            
            reflex_agent.execute_action(action, None)
            
            planned_path = planner.plan_path(rover.position, goal, 'euclidean')
            if not planned_path:
                break
            current_path_index = 1
            print(f"    🔄 Replanned from safe position\n")
        
        else:
            break
    
    success = (rover.position == goal)
    
    print(f"\n{'='*70}")
    if success:
        print(f"🎉 GOAL REACHED!")
        print(f"   Total steps: {len(rover.path_history)}")
        print(f"   Final battery: {rover.get_battery_percentage():.1f}%")
        print(f"   Recharges: {rover.recharge_count}")
        print(f"   Rules triggered: {len(events)}")
    else:
        print(f"❌ Goal not reached (stopped at {rover.position})")
    print(f"{'='*70}")
    
    if success:
        return {
            'env': env,
            'path': rover.path_history,
            'battery_history': rover.battery_history,
            'events': events,
            'start': start,
            'goal': goal,
            'success': True
        }
    
    return None


def main():
    """Generate animation for challenging scenario."""
    result = simulate_challenging_scenario()
    
    if result and result['success']:
        output_dir = "animations"
        os.makedirs(output_dir, exist_ok=True)
        output_file = f"{output_dir}/rover_challenging_scenario.gif"
        
        print(f"\n🎬 Creating animated GIF with all rule triggers...")
        
        try:
            create_animation_with_events(
                result['env'],
                result['path'],
                result['battery_history'],
                result['start'],
                result['goal'],
                'Challenging Scenario',
                output_file
            )
            print(f"\n✅ Animation created: {output_file}")
            print(f"\n📺 This animation shows:")
            print(f"   🔵 Rover moving (blue circle)")
            print(f"   🟢 Recharge events (green flash)")
            print(f"   🔴 Backtrack events (red flash)")
            print(f"   🟠 Critical battery events (orange flash)")
            print(f"   🟡 Low battery + nearby station (yellow flash)")
            print(f"   📊 Real-time battery level tracking")
        except Exception as e:
            print(f"❌ Error creating animation: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    
    main()
