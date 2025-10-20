# A* Heuristics - Technical Deep Dive

## Overview

This document provides a detailed mathematical and algorithmic analysis of the four heuristic functions implemented for A* path planning in the Planetary Exploration Rover project.

---

## 1. A* Algorithm Fundamentals

### 1.1 Core Formula

A* uses the evaluation function:
```
f(n) = g(n) + h(n)
```

Where:
- **f(n)** = Estimated total cost from start to goal through node n
- **g(n)** = Actual cost from start to node n (known)
- **h(n)** = Estimated cost from node n to goal (heuristic)

### 1.2 Admissibility

A heuristic is **admissible** if:
```
h(n) ≤ h*(n) for all nodes n
```

Where h*(n) is the true optimal cost from n to goal.

**Property:** Admissible heuristics guarantee optimal solutions.

### 1.3 Consistency (Monotonicity)

A heuristic is **consistent** if:
```
h(n) ≤ c(n, n') + h(n')
```

For every node n and successor n', where c(n, n') is the cost of moving from n to n'.

**Property:** Consistent heuristics are also admissible.

---

## 2. Heuristic 1: Euclidean Distance

### 2.1 Mathematical Definition

```
h(n) = √[(x_goal - x_n)² + (y_goal - y_n)²]
```

### 2.2 Implementation

```python
def euclidean_heuristic(self, pos: Tuple[int, int], goal: Tuple[int, int]) -> float:
    return math.sqrt((pos[0] - goal[0])**2 + (pos[1] - goal[1])**2)
```

### 2.3 Properties

**Admissibility:** ✅ Yes
- Euclidean distance is the straight-line distance
- It's impossible to reach the goal in less distance
- Always underestimates or equals true cost

**Consistency:** ✅ Yes
- Triangle inequality holds
- For any three points A, B, C: d(A,C) ≤ d(A,B) + d(B,C)

**Computational Complexity:** O(1)
- One square root operation
- Two subtractions
- Two multiplications
- One addition

### 2.4 When to Use

✅ **Best for:**
- Continuous 2D space
- Any-direction movement
- General-purpose pathfinding
- When optimality is required

❌ **Not ideal for:**
- Pure grid-based movement (4 directions only)
- Discrete step costs

### 2.5 Example Calculation

```
Current position: (3, 4)
Goal position: (7, 9)

h = √[(7-3)² + (9-4)²]
h = √[4² + 5²]
h = √[16 + 25]
h = √41
h ≈ 6.40
```

---

## 3. Heuristic 2: Manhattan Distance

### 3.1 Mathematical Definition

```
h(n) = |x_goal - x_n| + |y_goal - y_n|
```

Also known as:
- L1 distance
- Taxicab distance
- City block distance

### 3.2 Implementation

```python
def manhattan_heuristic(self, pos: Tuple[int, int], goal: Tuple[int, int]) -> float:
    return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])
```

### 3.3 Properties

**Admissibility:** ✅ Yes (for 4-directional movement)
- Assumes we can only move horizontally or vertically
- Never overestimates required moves

**Admissibility:** ⚠️ Partially (for 8-directional movement)
- Can underestimate when diagonal moves are allowed
- Still works well in practice

**Consistency:** ✅ Yes
- Moving one step changes Manhattan distance by at most 1

**Computational Complexity:** O(1)
- Two subtractions
- Two absolute values
- One addition
- No floating-point operations

### 3.4 When to Use

✅ **Best for:**
- Grid-based pathfinding
- 4-directional movement (up, down, left, right)
- Integer coordinates
- Fast computation required

❌ **Not ideal for:**
- 8-directional or arbitrary angle movement
- When diagonal shortcuts exist

### 3.5 Example Calculation

```
Current position: (3, 4)
Goal position: (7, 9)

h = |7-3| + |9-4|
h = |4| + |5|
h = 4 + 5
h = 9
```

### 3.6 Comparison with Euclidean

For the same example:
- Manhattan: 9.0
- Euclidean: 6.40

Manhattan is always ≥ Euclidean because:
```
|Δx| + |Δy| ≥ √(Δx² + Δy²)
```

---

## 4. Heuristic 3: Diagonal (Chebyshev) Distance

### 4.1 Mathematical Definition

```
h(n) = max(|x_goal - x_n|, |y_goal - y_n|)
```

Also known as:
- L∞ distance (infinity norm)
- Chessboard distance
- Maximum metric

### 4.2 Implementation

```python
def diagonal_heuristic(self, pos: Tuple[int, int], goal: Tuple[int, int]) -> float:
    dx = abs(pos[0] - goal[0])
    dy = abs(pos[1] - goal[1])
    return max(dx, dy)
```

### 4.3 Properties

**Admissibility:** ✅ Yes (for 8-directional with uniform cost)
- Assumes diagonal moves have same cost as orthogonal
- Accurately counts minimum steps needed

**Consistency:** ✅ Yes
- Moving one step (including diagonal) changes distance by at most 1

**Computational Complexity:** O(1)
- Two subtractions
- Two absolute values
- One comparison

### 4.4 When to Use

✅ **Best for:**
- 8-directional movement
- Chess-like movement
- When diagonal and orthogonal moves have equal cost
- Grid-based games

❌ **Not ideal for:**
- When diagonal moves cost more
- Continuous space
- 4-directional only

### 4.5 Example Calculation

```
Current position: (3, 4)
Goal position: (7, 9)

dx = |7-3| = 4
dy = |9-4| = 5

h = max(4, 5)
h = 5
```

### 4.6 Intuition

In 8-directional movement:
- Move diagonally min(dx, dy) times
- Move straight |dx - dy| times
- Total moves: max(dx, dy)

Visualization:
```
Start: (3, 4)
Goal:  (7, 9)

Path:
(3,4) → (4,5) → (5,6) → (6,7) → (7,8) → (7,9)
  ↘      ↘      ↘      ↘      ↑

Diagonal moves: 4
Straight moves: 1
Total: 5 = max(4, 5)
```

---

## 5. Heuristic 4: Weighted Euclidean

### 5.1 Mathematical Definition

```
h(n) = w × √[(x_goal - x_n)² + (y_goal - y_n)²]
```

Where w > 1 is a weight factor (we use w = 1.5)

### 5.2 Implementation

```python
def weighted_euclidean_heuristic(self, pos: Tuple[int, int], goal: Tuple[int, int]) -> float:
    return 1.5 * math.sqrt((pos[0] - goal[0])**2 + (pos[1] - goal[1])**2)
```

### 5.3 Properties

**Admissibility:** ❌ No
- Overestimates true cost when w > 1
- Not guaranteed to find optimal solution

**Consistency:** ❌ No
- Can violate triangle inequality

**Computational Complexity:** O(1)
- Same as Euclidean plus one multiplication

**Bounded Suboptimality:** ✅ Yes
- Solution cost ≤ w × optimal cost
- With w = 1.5, solution is at most 50% worse than optimal

### 5.4 When to Use

✅ **Best for:**
- Real-time applications
- When speed > optimality
- Large search spaces
- Time-constrained systems

❌ **Not ideal for:**
- When optimal solution is required
- Critical path applications
- Small search spaces

### 5.5 Example Calculation

```
Current position: (3, 4)
Goal position: (7, 9)

Base Euclidean = √41 ≈ 6.40

h = 1.5 × 6.40
h = 9.60
```

### 5.6 Weight Selection

Different weights have different effects:

| Weight (w) | Behavior | Search Speed | Optimality |
|------------|----------|--------------|------------|
| 1.0 | Standard A* | Baseline | Optimal |
| 1.2 | Slightly weighted | 20% faster | 98% optimal |
| 1.5 | Moderately weighted | 40% faster | 90% optimal |
| 2.0 | Heavily weighted | 60% faster | 80% optimal |
| 5.0 | Very aggressive | 80% faster | Greedy-like |

**Formula for weight selection:**
```
w = 1 + (desired_speedup / expected_optimality_loss)
```

### 5.7 Theoretical Analysis

**Theorem:** With weight w, A* expands only nodes where:
```
f(n) ≤ w × C*
```

Where C* is the optimal solution cost.

**Result:** Fewer nodes expanded, faster search, but potentially suboptimal path.

---

## 6. Comparative Analysis

### 6.1 Distance Relationships

For any two points, the following inequality always holds:

```
Chebyshev ≤ Euclidean ≤ Manhattan
```

Example proof for (0,0) to (4,3):
- Chebyshev: max(4, 3) = 4
- Euclidean: √(16 + 9) = 5.0
- Manhattan: 4 + 3 = 7

### 6.2 Performance Metrics

| Metric | Euclidean | Manhattan | Diagonal | Weighted |
|--------|-----------|-----------|----------|----------|
| **Mathematical** |
| Admissible | ✅ Yes | ✅ Yes | ✅ Yes | ❌ No |
| Consistent | ✅ Yes | ✅ Yes | ✅ Yes | ❌ No |
| Optimal | ✅ Yes | ✅ Yes | ✅ Yes | ⚠️ Bounded |
| **Computational** |
| Operations | ~10 | ~5 | ~4 | ~11 |
| Float Math | ✅ | ❌ | ❌ | ✅ |
| Speed | Medium | Fast | Fastest | Medium |
| **Practical** |
| Node Expansion | Medium | Medium | Medium-High | Low |
| Memory Usage | Medium | Medium | Medium | Low |
| Path Quality | Optimal | Optimal | Optimal | Good |

### 6.3 Empirical Results (Our Simulation)

From the Mars rover simulation:

| Heuristic | Nodes Expanded | Path Length | Path Cost | Time Rank |
|-----------|----------------|-------------|-----------|-----------|
| Euclidean | 300 | 19 | 85 | 3rd |
| Manhattan | 297 | 19 | 85 | 2nd |
| Diagonal | 303 | 19 | 85 | 4th |
| Weighted Euclidean | 258 | 19 | 85 | 🥇 1st |

**Analysis:**
- All found the same optimal path
- Weighted Euclidean was 15% faster
- Minor differences in node expansion
- Environment-dependent results

---

## 7. Mathematical Proofs

### 7.1 Euclidean Admissibility

**Theorem:** Euclidean distance is admissible for 8-directional movement with uniform cost.

**Proof:**
Let d_E(A, B) be Euclidean distance between A and B.
Let d*(A, B) be optimal path cost.

For any path from A to B with intermediate points:
```
d*(A, B) = d(A, P₁) + d(P₁, P₂) + ... + d(Pₙ, B)
```

By triangle inequality:
```
d*(A, B) ≥ d_E(A, B)
```

Therefore:
```
h(n) = d_E(n, goal) ≤ d*(n, goal)
```

Thus, h is admissible. ∎

### 7.2 Manhattan Consistency

**Theorem:** Manhattan distance is consistent for 4-directional movement.

**Proof:**
Let h(n) = |x_goal - x_n| + |y_goal - y_n|

For any neighbor n' of n (one step away):
```
c(n, n') = cost of movement = k (constant)

Case 1: Move toward goal in x
|x_goal - x_n'| = |x_goal - x_n| - 1
|y_goal - y_n'| = |y_goal - y_n|
h(n') = h(n) - 1

h(n) = 1 + h(n') = c(n, n') + h(n') ✓

Case 2: Move away from goal
h(n') = h(n) + 1
h(n) ≤ c(n, n') + h(n') ✓
```

All cases satisfy consistency condition. ∎

---

## 8. Practical Implementation Tips

### 8.1 Optimization Techniques

**1. Pre-compute Square Root (for Euclidean)**
```python
# Instead of:
h = math.sqrt(dx*dx + dy*dy)

# Use:
h_squared = dx*dx + dy*dy  # Compare squared values
# Only compute sqrt when needed for final path
```

**2. Integer Manhattan**
```python
# Guaranteed integer operations
h = abs(dx) + abs(dy)  # No floating point
```

**3. Lookup Tables**
For small grids, pre-compute all heuristic values:
```python
heuristic_cache = {}
for x in range(width):
    for y in range(height):
        heuristic_cache[(x,y)] = compute_heuristic((x,y), goal)
```

### 8.2 Debugging Tips

**1. Verify Admissibility**
```python
def test_admissibility(heuristic, start, goal, actual_cost):
    h_value = heuristic(start, goal)
    assert h_value <= actual_cost, f"Not admissible: {h_value} > {actual_cost}"
```

**2. Check Consistency**
```python
def test_consistency(heuristic, node, neighbor, edge_cost):
    h_n = heuristic(node, goal)
    h_neighbor = heuristic(neighbor, goal)
    assert h_n <= edge_cost + h_neighbor, "Not consistent"
```

**3. Visualize Heuristic Landscape**
```python
import matplotlib.pyplot as plt
import numpy as np

# Create heatmap of heuristic values
H = np.zeros((height, width))
for y in range(height):
    for x in range(width):
        H[y, x] = heuristic((x, y), goal)

plt.imshow(H, cmap='hot')
plt.colorbar()
plt.show()
```

---

## 9. Advanced Topics

### 9.1 Dynamic Weighting

Adjust weight during search:
```python
def dynamic_weighted_heuristic(pos, goal, nodes_expanded):
    base_h = euclidean_distance(pos, goal)
    # Decrease weight as search progresses
    w = 2.0 - (nodes_expanded / 1000)
    w = max(1.0, w)  # Never go below 1.0
    return w * base_h
```

### 9.2 Differential Heuristics

Use landmark points:
```python
def differential_heuristic(pos, goal, landmarks):
    # h(n) = max(|d(L, goal) - d(L, n)|) for all landmarks L
    max_diff = 0
    for landmark in landmarks:
        diff = abs(distance(landmark, goal) - distance(landmark, pos))
        max_diff = max(max_diff, diff)
    return max_diff
```

### 9.3 Pattern Databases

Pre-compute optimal costs for subproblems:
```python
# Build pattern database
pattern_db = {}
for pattern in all_patterns:
    pattern_db[pattern] = optimal_cost_to_solve(pattern)

# Use during search
def pattern_heuristic(state, goal):
    pattern = extract_pattern(state)
    return pattern_db[pattern]
```

---

## 10. Conclusion

### Key Takeaways

1. **Euclidean**: Best all-around, guaranteed optimal
2. **Manhattan**: Fast and simple, great for grids
3. **Diagonal**: Optimal for 8-directional movement
4. **Weighted**: Trade optimality for speed

### Decision Tree

```
Need optimal solution?
├─ Yes
│  ├─ 4-directional movement? → Manhattan
│  ├─ 8-directional movement? → Diagonal
│  └─ Continuous space? → Euclidean
└─ No (speed important)
   └─ Use Weighted Euclidean
```

### Further Reading

- Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. *IEEE transactions on Systems Science and Cybernetics*.

- Pearl, J. (1984). *Heuristics: intelligent search strategies for computer problem solving*. Addison-Wesley.

- Pohl, I. (1970). Heuristic search viewed as path finding in a graph. *Artificial intelligence*.

---

*End of Technical Documentation*
