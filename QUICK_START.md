# Quick Start Guide - Planetary Rover

## 🚀 Getting Started in 3 Steps

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run Simulation
```bash
python main.py
```

### Step 3: View Results
Check the `output/` folder for all generated visualizations!

---

## 📁 Project Structure

```
AI_proj/
├── environment.py          # Mars terrain and grid world
├── rover.py               # Rover with battery management
├── reflex_agent.py        # Decision-making agent with rules
├── path_planner.py        # A* with 4 heuristics
├── visualization.py       # Plotting and visualization
├── main.py               # Main simulation script
├── requirements.txt      # Python dependencies
├── README.md            # Full documentation
├── ANALYSIS_REPORT.md   # Detailed results analysis
└── output/              # Generated visualizations
    ├── environment.png
    ├── heuristics_comparison.png
    ├── metrics_comparison.png
    └── simulation_*.png (x4)
```

---

## 🎮 Quick Customization

### Change Start/Goal Positions
In `main.py`, modify:
```python
start = (1, 1)    # Change to your start position
goal = (18, 18)   # Change to your goal position
```

### Adjust Environment Size
In `main.py`, modify:
```python
env = Environment(width=30, height=30)  # Change size
```

### Change Battery Capacity
In `rover.py` or `main.py`:
```python
rover = Rover(start_pos=start, battery_capacity=150)
```

### Test Single Heuristic
```python
from environment import Environment
from path_planner import AStarPlanner

env = Environment(20, 20)
env.create_sample_environment()

planner = AStarPlanner(env)
path = planner.plan_path((1,1), (18,18), 'euclidean')
print(f"Path: {path}")
```

---

## 🎯 Understanding the Rules

### Reflex Agent Rules (Priority Order)

1. **🚨 Hazard Detection**
   - If current position is hazardous → BACKTRACK
   - Returns to last safe position

2. **🔋 Critical Battery (< 20%)**
   - Navigate to nearest recharge station
   - Overrides all other goals

3. **⚡ Low Battery (20-25%) + Nearby Station (≤ 2 units)**
   - Override path to reach nearby station
   - Preventive recharging

4. **➡️ Normal Operation**
   - Follow A* planned path
   - Monitor battery continuously

---

## 📊 Understanding Outputs

### Terrain Colors
- 🟡 **Wheat**: Flat (cost: 5)
- 🟠 **Sandy Brown**: Sandy (cost: 10)
- 🔴 **Red**: Radiation (cost: 15)
- ⚫ **Dark Gray**: Rocky (impassable)
- 🟢 **Green**: Recharge Station

### Path Markers
- 🟢 **Green Circle**: Start
- 🔴 **Red Star**: Goal
- 🔵 **Blue Line**: Rover's path

### Battery Chart
- 🔴 **Red Zone**: < 20% (critical)
- 🟠 **Orange Zone**: 20-25% (low)
- ⚪ **White Zone**: > 25% (safe)

---

## 🔍 Key Metrics Explained

### Path Length
- Number of steps from start to goal
- Lower is better (more direct path)

### Path Cost
- Total battery consumed
- Lower is better (more efficient)

### Nodes Expanded
- Number of positions A* evaluated
- Lower is better (faster search)

### Distance Traveled
- Actual distance in units
- Usually close to path length

### Recharge Count
- Times battery was recharged
- Depends on path and stations

---

## 🏆 Heuristic Cheat Sheet

| Heuristic | Best For | Speed | Optimality |
|-----------|----------|-------|------------|
| Euclidean | General use | Medium | ✅ Optimal |
| Manhattan | Grid-based | Fast | ✅ Optimal |
| Diagonal | 8-directional | Medium | ✅ Optimal |
| Weighted Euclidean | Speed priority | ⚡ Fastest | ⚠️ Near-optimal |

---

## 🐛 Troubleshooting

### No Path Found
**Problem:** A* returns None
**Solution:**
- Check start/goal aren't on rocky terrain
- Ensure path exists (not blocked by obstacles)
- Increase grid size or reduce obstacles

### Battery Depletes Too Fast
**Problem:** Rover can't reach goal
**Solution:**
- Increase battery capacity
- Add more recharge stations
- Choose path through flat terrain

### Visualizations Not Generated
**Problem:** No images in output folder
**Solution:**
- Check matplotlib is installed
- Ensure output directory exists
- Check for errors in terminal

---

## 💡 Tips & Tricks

1. **Test with smaller grids first** (10×10) for faster debugging

2. **Place recharge stations strategically** near difficult terrain

3. **Use Weighted Euclidean for fast prototyping**, then Euclidean for final

4. **Monitor node expansion** - if too high, your heuristic may be weak

5. **Adjust terrain ratios** for different difficulty levels

---

## 📚 Code Examples

### Example 1: Custom Environment
```python
from environment import Environment, TerrainType

env = Environment(15, 15)

# Create obstacle wall
for y in range(5, 10):
    env.set_terrain(7, y, TerrainType.ROCKY)

# Add recharge station
env.set_terrain(3, 3, TerrainType.RECHARGE_STATION)

# Add hazards
env.set_terrain(10, 10, TerrainType.SANDY)
```

### Example 2: Test Specific Heuristic
```python
from main import simulate_rover
from environment import Environment

env = Environment(20, 20)
env.create_sample_environment()

result = simulate_rover(env, (1,1), (18,18), 'manhattan', verbose=True)
print(f"Success: {result['success']}")
```

### Example 3: Compare Two Heuristics
```python
from path_planner import AStarPlanner

planner = AStarPlanner(env)

# Test both
path1 = planner.plan_path((1,1), (18,18), 'euclidean')
nodes1 = planner.nodes_expanded

path2 = planner.plan_path((1,1), (18,18), 'manhattan')
nodes2 = planner.nodes_expanded

print(f"Euclidean: {nodes1} nodes")
print(f"Manhattan: {nodes2} nodes")
```

---

## ⚙️ Advanced Configuration

### Modify Heuristic Weights
In `path_planner.py`, change the weight in `weighted_euclidean_heuristic`:
```python
return 2.0 * math.sqrt(...)  # More aggressive (was 1.5)
```

### Add New Heuristic
```python
def custom_heuristic(self, pos, goal):
    # Your heuristic logic here
    return your_distance_estimate

# Add to get_heuristic_function dictionary
```

### Change Reflex Rules
In `reflex_agent.py`, modify thresholds:
```python
def needs_immediate_recharge(self):
    return self.get_battery_percentage() < 15  # Changed from 20
```

---

## 🎓 Educational Use

### For Students
1. Run default simulation first
2. Read the ANALYSIS_REPORT.md
3. Experiment with one parameter at a time
4. Compare results and understand trade-offs

### For Teachers
- Use as intro to AI planning and agents
- Demonstrate heuristic search concepts
- Show real-world constraint handling
- Discuss optimality vs. speed trade-offs

---

## 📞 Common Questions

**Q: Which heuristic should I use?**
A: Euclidean is a safe default. Use Weighted Euclidean if speed is critical.

**Q: Why did my rover fail to reach the goal?**
A: Check battery capacity, recharge station placement, and obstacle blocking.

**Q: Can I use this for actual robotics?**
A: This is a simplified model, but principles apply to real systems.

**Q: How do I make it harder?**
A: Increase obstacles, reduce recharge stations, add more hazards.

---

## 🔗 Key Files to Edit

| Want to... | Edit this file... |
|------------|------------------|
| Change rules | `reflex_agent.py` |
| Add heuristic | `path_planner.py` |
| Modify terrain | `environment.py` |
| Adjust battery | `rover.py` |
| Change simulation | `main.py` |
| Update visuals | `visualization.py` |

---

**Happy Exploring! 🚀🔴**

Need help? Check README.md for full documentation!
