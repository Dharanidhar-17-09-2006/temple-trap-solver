# 🏛 Temple Trap Solver — BFS & A* Web Application

An interactive full-stack web app that solves the **Temple Trap** puzzle using **BFS** and **A\* (Manhattan distance heuristic)**, with a step-by-step animated simulator and algorithm comparison.

---

## Project Structure

```
temple-trap/
├── backend/
│   ├── main.py          ← FastAPI application & API endpoints
│   ├── solver.py        ← BFS + A* solver logic
│   └── requirements.txt
├── frontend/
│   └── index.html       ← Single-page UI (HTML + CSS + JS)
└── README.md
```

---

## Setup & Run

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open `http://localhost:8000`

---

## API Reference

### `POST /solve`

```json
{
  "board": "GEBDHFA_C",
  "pawn_pos": 1,
  "pawn_layer": "ground",
  "tiles_rotated": { "G": 180, "E": 90, "B": 270, "H": 270, "C": 90 },
  "algorithm": "bfs"
}
```

Set `"algorithm"` to `"bfs"` or `"astar"`.

**Response:**
```json
{
  "success": true,
  "steps": 11,
  "states_explored": 412,
  "algorithm": "bfs",
  "symbolic_solution": "🟢↓  +←  ▶↓  ■↓  *→  X→  🟢↑  ◆↑  🟢←⇕←←",
  "move_sequence": [ ... ],
  "message": "Solution found in 11 steps (BFS) after exploring 412 states."
}
```

### `GET /health`
Returns `{"status": "ok"}`

---

## Algorithms

| Algorithm | Strategy | Optimal? | States Explored |
|-----------|----------|----------|-----------------|
| BFS | Breadth-first, uniform cost | ✅ Yes | Higher |
| A* | Manhattan distance heuristic | ✅ Yes | Lower (typically) |

**A\* heuristic:** Manhattan distance from pawn position to exit (position 0) + layer penalty if on ground floor.

---

## UI Features

- **Algorithm toggle** — switch between BFS and A*
- **Compare mode** — run both algorithms and compare states explored side by side
- **Live board animation** — step-by-step tile slides and pawn movement
- **Playback controls** — play/pause, speed control, step forward/back
- **Keyboard shortcuts** — ← → to step, Space to play/pause, R to reset

---

## Tile Legend

| Tile | Symbol | Type    |
|------|--------|---------|
| A | = | Passage |
| B | ■ | Wall |
| C | + | Cross |
| D | ◆ | Stairs |
| E | * | Stairs |
| F | ▶ | Hole |
| G | X | Hole |
| H | ● | Hole |

---

## Example

```
Board: GEBDHFA_C  |  Pawn: pos=1, layer=ground
Rotations: G→180, E→90, B→270, H→270, C→90
BFS:  11 steps, 412 states explored
A*:   11 steps, fewer states explored
```
