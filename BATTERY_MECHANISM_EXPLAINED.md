# Battery Discharging Mechanism - Detailed Explanation

## Overview

The battery discharging mechanism is a critical component of the Planetary Exploration Rover that simulates realistic energy consumption based on terrain difficulty. Here's how it works in detail:

---

## 🔋 Core Components

### 1. Battery Storage (rover.py)

```python
class Rover:
    def __init__(self, start_pos: Tuple[int, int], battery_capacity: int = 100):
        self.battery = battery_capacity        # Current battery level
        self.max_battery = battery_capacity    # Maximum capacity (for recharging)
        self.battery_history = [battery_capacity]  # Track changes over time
```

**Key Points:**
- Battery starts at 100% (or custom capacity)
- `self.battery` tracks current charge (can decrease)
- `self.max_battery` stores original capacity (constant)
- `battery_history` logs battery level after each move

---

## ⚙️ Terrain-Based Cost System (environment.py)

### Terrain Types and Their Battery Costs

```python
class TerrainType(Enum):
    """Each terrain type has an associated battery cost"""
    FLAT = 5                    # Easy terrain - low cost
    SANDY = 10                  # Moderate difficulty - medium cost
    RADIATION_SPOT = 15         # Dangerous area - high cost
    ROCKY = 1000                # Impassable - effectively infinite cost
    RECHARGE_STATION = 0        # Free to enter, recharges battery
```

**Cost Structure:**
- **Flat Terrain (5 units):** Normal Mars surface, easiest to traverse
- **Sandy Terrain (10 units):** 2× cost of flat, represents loose ground
- **Radiation Spot (15 units):** 3× cost of flat, dangerous hazard
- **Rocky Terrain (1000 units):** Effectively impassable, blocks path
- **Recharge Station (0 units):** No cost to enter, triggers recharge

---

## 🔄 Battery Discharge Process

### Step-by-Step Flow

#### Step 1: Calculate Movement Cost

```python
def get_movement_cost(self, x: int, y: int) -> int:
    """Get battery cost for moving to a position."""
    terrain = self.get_terrain(x, y)
    if terrain is None:
        return float('inf')  # Out of bounds
    return terrain.value     # Return terrain's battery cost
```

**What happens:**
- Looks up the destination cell's terrain type
- Returns the energy cost associated with that terrain
- Returns infinity if position is invalid (out of bounds)

#### Step 2: Check if Move is Possible

```python
def can_reach(self, target: Tuple[int, int], cost: int) -> bool:
    """Check if rover has enough battery to reach a target."""
    return self.battery >= cost
```

**What happens:**
- Compares current battery level with required cost
- Returns `True` only if rover has enough energy
- Prevents moves that would drain battery below 0

#### Step 3: Execute Move and Deduct Battery

```python
def move_to(self, new_pos: Tuple[int, int], env: Environment) -> bool:
    # Get the cost to move to new position
    cost = env.get_movement_cost(new_pos[0], new_pos[1])
    
    # Check if move is valid
    if cost == float('inf') or not self.can_reach(new_pos, cost):
        return False  # Cannot move - insufficient battery or invalid position
    
    # Update position
    self.position = new_pos
    
    # ⚡ BATTERY DISCHARGE HAPPENS HERE ⚡
    self.battery -= cost  # Subtract terrain cost from current battery
    
    # Check if at recharge station (automatic recharge)
    if env.get_terrain(new_pos[0], new_pos[1]) == TerrainType.RECHARGE_STATION:
        self.recharge()  # Restore battery to 100%
    
    # Log the new battery level
    self.battery_history.append(self.battery)
    
    return True
```

**What happens:**
1. Calculate cost of destination terrain
2. Verify rover has enough battery
3. Move to new position
4. **Deduct battery:** `self.battery -= cost`
5. Check for automatic recharge
6. Record new battery level in history

---

## 📊 Example Battery Discharge Scenarios

### Scenario 1: Moving Across Flat Terrain

```
Initial Battery: 100%
Move to Flat terrain (cost: 5)

Battery after move: 100 - 5 = 95%
```

### Scenario 2: Crossing Sandy Terrain

```
Initial Battery: 95%
Move to Sandy terrain (cost: 10)

Battery after move: 95 - 10 = 85%
```

### Scenario 3: Entering Radiation Zone

```
Initial Battery: 85%
Move to Radiation Spot (cost: 15)

Battery after move: 85 - 15 = 70%
```

### Scenario 4: Multiple Moves

```
Start: 100%

Move 1: Flat (5)    → 100 - 5  = 95%
Move 2: Flat (5)    → 95  - 5  = 90%
Move 3: Sandy (10)  → 90  - 10 = 80%
Move 4: Flat (5)    → 80  - 5  = 75%
Move 5: Radiation (15) → 75 - 15 = 60%

Final: 60%
```

### Scenario 5: Recharge Station Visit

```
Battery: 25% (low)
Move to Recharge Station (cost: 0)

Battery after move: 25 - 0 = 25%
Automatic recharge triggered!
Battery after recharge: 100%
```

---

## 🎯 Battery Management Rules

### Critical Battery Thresholds

```python
def get_battery_percentage(self) -> float:
    """Convert absolute battery to percentage"""
    return (self.battery / self.max_battery) * 100

def needs_immediate_recharge(self) -> bool:
    """Critical level: < 20%"""
    return self.get_battery_percentage() < 20

def should_seek_nearby_recharge(self) -> bool:
    """Low level: 20-25%"""
    battery_pct = self.get_battery_percentage()
    return 20 <= battery_pct <= 25
```

**Threshold Zones:**
- **> 25%:** Safe zone - continue normal operation
- **20-25%:** Warning zone - seek nearby recharge if available
- **< 20%:** Critical zone - must navigate to nearest recharge station

---

## 🔌 Recharging Mechanism

```python
def recharge(self):
    """Recharge the battery to full capacity."""
    self.battery = self.max_battery  # Restore to 100%
    self.recharge_count += 1         # Track number of recharges
    print(f"  🔋 Rover recharged! Battery: {self.battery}%")
```

**Recharge Triggers:**
1. **Automatic:** When rover enters a recharge station cell
2. **Reflex Agent:** Navigates to station when battery critical

**Effect:**
- Battery instantly restored to 100%
- Recharge counter incremented
- Rover can continue mission

---

## 📈 Battery History Tracking

Every move updates the battery history:

```python
# After each move
self.battery_history.append(self.battery)
```

**Example History:**
```python
battery_history = [
    100,  # Start
    95,   # After move 1 (flat)
    90,   # After move 2 (flat)
    80,   # After move 3 (sandy)
    100,  # After recharge
    95,   # After move 4 (flat)
    # ...
]
```

**Uses:**
- Visualize battery consumption over time
- Analyze energy efficiency
- Debug battery management issues
- Generate battery graphs

---

## 🧮 Mathematical Model

### Battery Discharge Formula

```
Battery_new = Battery_old - Cost(Terrain_destination)

where:
  Cost(FLAT) = 5
  Cost(SANDY) = 10
  Cost(RADIATION_SPOT) = 15
  Cost(ROCKY) = 1000 (impassable)
  Cost(RECHARGE_STATION) = 0
```

### Path Cost Calculation

For a path with N moves through terrains T₁, T₂, ..., Tₙ:

```
Total_Battery_Cost = Σ(Cost(Tᵢ)) for i = 1 to N
                   = Cost(T₁) + Cost(T₂) + ... + Cost(Tₙ)
```

### Example Calculation

```
Path: Start → Flat → Flat → Sandy → Recharge → Flat → Goal

Total Cost = 5 + 5 + 10 + 0 + 5
           = 25 battery units

Final Battery = Initial - Total Cost + Recharges
              = 100 - 25 + 100
              = 175 (capped at max_battery = 100)
```

---

## 🚨 Safety Mechanisms

### 1. Prevent Over-Discharge

```python
if not self.can_reach(new_pos, cost):
    return False  # Reject move if insufficient battery
```

**Protection:** Rover cannot move if battery would go negative

### 2. Out of Bounds Check

```python
if cost == float('inf'):
    return False  # Cannot move outside grid
```

**Protection:** Invalid positions are rejected

### 3. Impassable Terrain

```python
# Rocky terrain has cost of 1000
# Rover rarely has 1000 battery, so effectively blocked
```

**Protection:** Path planner avoids these obstacles

---

## 🔍 Integration with Reflex Agent

The reflex agent monitors battery and takes action:

```python
# From reflex_agent.py
def decide_action(self, planned_next_move):
    percepts = self.perceive()
    
    # Rule 1: Critical battery
    if self.rover.needs_immediate_recharge():  # < 20%
        return ('recharge_override', nearest_station)
    
    # Rule 4: Low battery with nearby station
    if self.should_override_for_recharge(percepts):  # 20-25% and station ≤ 2 away
        return ('recharge_override', nearest_station)
    
    # Normal operation
    return ('move', planned_next_move)
```

**Decision Flow:**
1. Check battery percentage after each move
2. If critical → immediately seek recharge
3. If low + station nearby → proactively recharge
4. Otherwise → continue planned path

---

## 📊 Real Example from Simulation

From the actual simulation output:

```
Step 1: Moved to (2, 2), Battery: 95.0%    [Flat: -5]
Step 2: Moved to (3, 3), Battery: 90.0%    [Flat: -5]
Step 3: Moved to (4, 4), Battery: 85.0%    [Flat: -5]
🔋 Rover recharged! Battery: 100%           [Station: 0 + recharge]
Step 4: Moved to (5, 5), Battery: 100.0%   [Flat: -5]
Step 5: Moved to (6, 6), Battery: 95.0%    [Flat: -5]
...
Step 18: Moved to (18, 18), Battery: 30.0% [Flat: -5]
```

**Analysis:**
- Started at 100%
- Each flat terrain move: -5%
- Passed through recharge station at (5,5)
- Finished with 30% (safe level)
- Total recharges: 1

---

## 🎨 Visualization

Battery discharge is visualized in the output charts:

```python
# From visualization.py
def plot_battery_history(self, battery_history):
    # Shows battery level over time
    # Red zone: < 20% (critical)
    # Orange zone: 20-25% (low)
    # White zone: > 25% (safe)
```

**Chart Features:**
- X-axis: Step number
- Y-axis: Battery level (0-100%)
- Red line at 20% (critical threshold)
- Orange line at 25% (warning threshold)
- Shows all recharge events (jumps to 100%)

---

## 💡 Key Insights

### Design Rationale

1. **Terrain-Based Costs:** Simulates real-world energy consumption
2. **Fixed Costs:** Predictable, allows for planning
3. **Simple Math:** Easy to understand and debug
4. **Recharge Stations:** Strategic resource management
5. **Safety Margins:** Prevents battery depletion failures

### Performance Characteristics

- **Average cost per move:** ~5-10 units (mostly flat terrain)
- **Typical path length:** 15-20 moves
- **Expected consumption:** 75-200 units
- **Recharges needed:** 0-2 per mission
- **Safety margin:** 20-30% at goal

---

## 🔧 Customization Options

### Adjust Terrain Costs

```python
# In environment.py
class TerrainType(Enum):
    FLAT = 3              # Easier terrain (was 5)
    SANDY = 15            # Harder terrain (was 10)
    RADIATION_SPOT = 25   # More dangerous (was 15)
```

### Change Battery Capacity

```python
# In main.py or rover.py
rover = Rover(start_pos=(1,1), battery_capacity=150)  # More battery
# or
rover = Rover(start_pos=(1,1), battery_capacity=50)   # Challenge mode
```

### Modify Critical Thresholds

```python
# In rover.py
def needs_immediate_recharge(self) -> bool:
    return self.get_battery_percentage() < 15  # Was 20
```

---

## 🎓 Summary

### How Battery Discharge Works:

1. **Rover attempts to move** to new position
2. **System checks** destination terrain type
3. **Cost calculated** based on terrain (5/10/15/1000/0)
4. **Validity checked** - enough battery? passable?
5. **Battery deducted** - `battery -= cost`
6. **Recharge check** - at station? restore to 100%
7. **History updated** - log new battery level
8. **Monitoring** - reflex agent checks thresholds

### Key Formula:
```
Battery_new = Battery_old - Terrain_Cost + Recharge_Bonus
```

### Critical Thresholds:
- **< 20%:** Critical - must recharge
- **20-25%:** Low - seek nearby recharge
- **> 25%:** Safe - continue mission

---

This mechanism creates realistic resource management challenges and requires the rover to balance:
- **Speed** (direct path) vs. **Efficiency** (avoid costly terrain)
- **Progress** (reach goal) vs. **Safety** (maintain battery)
- **Exploration** vs. **Recharging**

The battery system is the core constraint that makes path planning and decision-making challenging and interesting! 🚀🔋
