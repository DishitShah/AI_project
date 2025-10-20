# Planetary Exploration Rover

A comprehensive implementation of an intelligent Mars rover with A* path planning and reflex-based decision making.

## 🎯 Project Overview

This project implements a toy Planetary Exploration Rover that navigates a 2D grid environment representing Mars terrain. The rover uses A* path planning with multiple heuristics and a reflex agent to make intelligent decisions based on battery level, terrain type, and environmental hazards.

## 🌟 Features

### Core Components

1. **Environment Module** (`environment.py`)
   - 2D grid world with multiple terrain types
   - Terrain costs: Flat (5), Sandy (10), Radiation Spot (15), Rocky (impassable)
   - Recharge stations for battery management
   - 8-directional movement

2. **Rover Module** (`rover.py`)
   - Battery management system (0-100%)
   - Position tracking and path history
   - Movement with terrain-based energy consumption
   - Automatic recharging at stations

3. **Reflex Agent** (`reflex_agent.py`)
   - Rule-based decision making
   - **Rules implemented:**
     - Initiate recharge when battery < 20%
     - Avoid impassable obstacles (rocky terrain)
     - Stop and backtrack from hazardous terrain
     - Override exploration when battery 20-25% and recharge station within 2 moves

4. **A* Path Planner** (`path_planner.py`)
   - Four different heuristics for comparison:
     - **Euclidean**: Straight-line distance (optimal for any direction)
     - **Manhattan**: Sum of absolute differences (grid-based)
     - **Diagonal (Chebyshev)**: Maximum coordinate difference (8-directional)
     - **Weighted Euclidean**: Aggressive search with 1.5x weight

5. **Visualization** (`visualization.py`)
   - Environment terrain visualization
   - Path trajectory plotting
   - Battery level tracking over time
   - Heuristic comparison charts
   - Performance metrics comparison

## 📋 Requirements

- Python 3.7+
- NumPy
- Matplotlib

Install dependencies:
```bash
pip install -r requirements.txt
```

## 🚀 Usage

Run the complete simulation:
```bash
python main.py
```

This will:
1. Create a sample Mars environment with varied terrain
2. Compare all 4 A* heuristics (path planning only)
3. Run full simulations with reflex agent for each heuristic
4. Generate comprehensive visualizations in the `output/` directory

### Output Files

The program generates the following visualizations:

- `environment.png` - Mars terrain map with start/goal positions
- `heuristics_comparison.png` - Side-by-side path comparison for all heuristics
- `metrics_comparison.png` - Bar charts comparing performance metrics
- `simulation_euclidean.png` - Full simulation results (Euclidean)
- `simulation_manhattan.png` - Full simulation results (Manhattan)
- `simulation_diagonal.png` - Full simulation results (Diagonal)
- `simulation_weighted_euclidean.png` - Full simulation results (Weighted Euclidean)

## 🧪 Simulation Details

### Terrain Types

| Terrain | Cost | Description |
|---------|------|-------------|
| Flat | 5 | Normal terrain, easy traversal |
| Sandy | 10 | Hazardous, higher energy cost |
| Radiation Spot | 15 | Hazardous, dangerous area |
| Rocky | 1000 | Impassable obstacle |
| Recharge Station | 0 | Battery recharge point |

### Reflex Agent Decision Flow

1. **Check current position for hazards** → Backtrack if hazardous
2. **Check battery level** → If < 20%, navigate to nearest recharge station
3. **Check for nearby recharge** → If battery 20-25% and station within 2 units, override path
4. **Follow planned path** → Execute next move from A* planner

### A* Heuristics Comparison

#### 1. Euclidean Distance
- **Formula**: `√((x₁-x₂)² + (y₁-y₂)²)`
- **Best for**: Direct line-of-sight paths
- **Pros**: Admissible, optimal solutions
- **Cons**: May explore more nodes

#### 2. Manhattan Distance
- **Formula**: `|x₁-x₂| + |y₁-y₂|`
- **Best for**: Grid-based movement (4 directions)
- **Pros**: Fast computation, good for gridworlds
- **Cons**: Can underestimate for diagonal movement

#### 3. Diagonal (Chebyshev) Distance
- **Formula**: `max(|x₁-x₂|, |y₁-y₂|)`
- **Best for**: 8-directional movement
- **Pros**: Accurate for this rover's movement model
- **Cons**: May explore more nodes than needed

#### 4. Weighted Euclidean Distance
- **Formula**: `1.5 × √((x₁-x₂)² + (y₁-y₂)²)`
- **Best for**: When speed is more important than optimality
- **Pros**: Faster search, fewer nodes expanded
- **Cons**: Not guaranteed optimal, may find suboptimal paths

## 📊 Performance Metrics

Each simulation tracks:
- **Path Length**: Number of steps taken
- **Path Cost**: Total battery consumed
- **Nodes Expanded**: Computational efficiency
- **Distance Traveled**: Actual distance covered
- **Recharge Count**: Number of battery recharges
- **Replan Count**: Times path was recalculated

## 🎓 Educational Value

This project demonstrates:
- **AI Planning**: A* algorithm with multiple heuristics
- **Agent Architecture**: Reflex-based decision making
- **Search Algorithms**: Comparison of heuristic functions
- **Practical Constraints**: Battery management, terrain costs
- **Visualization**: Clear presentation of AI behavior

## 🔧 Customization

### Modify Environment
```python
env = Environment(width=30, height=30)
env.create_sample_environment()
# Or manually set terrain
env.set_terrain(x, y, TerrainType.ROCKY)
```

### Adjust Battery Capacity
```python
rover = Rover(start_pos=(0,0), battery_capacity=150)
```

### Change Start/Goal Positions
```python
start = (0, 0)
goal = (19, 19)
simulate_rover(env, start, goal, 'euclidean')
```

## 📈 Expected Results

Typical behavior:
- **Euclidean** tends to find good paths with balanced exploration
- **Manhattan** may take slightly longer paths but is efficient
- **Diagonal** optimized for 8-directional movement, often best
- **Weighted Euclidean** finds paths quickly but may miss optimal routes

## 🐛 Troubleshooting

**No path found**: Check that start and goal are on passable terrain

**Battery depletes before goal**: Increase battery capacity or add more recharge stations

**Infinite loops**: Check hazardous terrain placement - rover may get stuck

## 📝 Implementation Notes

- Uses 8-directional movement (includes diagonals)
- Battery consumption is based on destination terrain type
- Recharge stations instantly refill battery to 100%
- Rover backtracks to last safe position when encountering hazards
- Path replanning occurs when battery is low or hazards are encountered

## 🎯 Future Enhancements

Possible extensions:
- Dynamic obstacles that move
- Uncertainty in terrain perception
- Multi-rover coordination
- Sample collection objectives
- Energy-efficient path optimization
- Real-time replanning with moving hazards

## 📄 License

This is an educational project for learning AI planning and agent-based systems.

## 👥 Authors

Toy Planetary Exploration Rover Project

---

**Happy Exploring! 🚀🔴**
