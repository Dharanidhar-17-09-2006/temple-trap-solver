<<<<<<< HEAD
# 🏛 Temple Trap Solver — Web Application

A full-stack web app that solves the **Temple Trap** puzzle using **Breadth-First Search (BFS)**, built on top of the original Python solver.

---

## Project Structure

```
temple-trap/
├── backend/
│   ├── main.py          ← FastAPI application & API endpoints
│   ├── solver.py        ← BFS solver logic (ported from original)
│   └── requirements.txt
├── frontend/
│   └── index.html       ← Single-page UI (HTML + CSS + JS)
└── README.md
```

---

## Requirements

- **Python 3.9+**
- **pip**

---

## Setup & Run

### 1. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start the backend server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be live at: `http://localhost:8000`

### 3. Open the frontend

Open `frontend/index.html` directly in your browser, **or** visit `http://localhost:8000` to serve it via FastAPI.

---

## API Reference

### `POST /solve`

Solves the puzzle and returns the optimal path.

**Request body (JSON):**

```json
{
  "board": "GEBDHFA_C",
  "pawn_pos": 1,
  "pawn_layer": "ground",
  "tiles_rotated": {
    "G": 180,
    "E": 90,
    "B": 270,
    "H": 270,
    "C": 90
  }
}
```

| Field          | Type   | Description                                      |
|----------------|--------|--------------------------------------------------|
| `board`        | string | 9-character string using A–H and `_` for blank   |
| `pawn_pos`     | int    | 0–8, position index (left-to-right, top-to-bottom) |
| `pawn_layer`   | string | `"top"` or `"ground"`                           |
| `tiles_rotated`| object | Map of tile letter → rotation angle (90/180/270) |

**Response (JSON):**

```json
{
  "success": true,
  "steps": 11,
  "states_explored": 412,
  "symbolic_solution": "🟢↓  +←  ▶↓  ■↓  *→  X→  🟢↑  ◆↑  🟢←⇕←←",
  "move_sequence": [ ... ],
  "initial_board": ["G","E","B","D","H","F","A","_","C"],
  "initial_pawn_pos": 1,
  "initial_pawn_layer": "ground",
  "message": "Solution found in 11 steps after exploring 412 states."
}
```

Each item in `move_sequence` has:
- `type`: `"pawn_move"` | `"slide"` | `"floor_change"`
- `symbol`: Unicode symbol for display
- `direction`: Arrow direction
- `description`: Human-readable description
- `board`: Board state after this move
- `pawn_pos`, `pawn_layer`: Pawn state after this move

### `GET /health`

Returns `{"status": "ok"}` — useful to check if the server is running.

---

## UI Features

- **Live board preview** — updates as you type the board string
- **Step-by-step navigation** — click any step or use ← → arrow keys
- **Autoplay mode** — watch the solution animate automatically
- **Stats panel** — total steps, states explored, pawn moves
- **Symbolic solution** — compact notation matching the original project format

## Tile Symbol Legend

| Tile | Symbol | Type    |
|------|--------|---------|
| A    | =      | Passage |
| B    | ■      | Wall    |
| C    | +      | Cross   |
| D    | ◆      | Stairs  |
| E    | *      | Stairs  |
| F    | ▶      | Hole    |
| G    | X      | Hole    |
| H    | ●      | Hole    |
| 🟢  | Pawn   |         |
| ⇕   | Floor change | |

---

## Example Input (from project report)

```
Board:        GEBDHFA_C
Pawn pos:     1
Pawn layer:   ground
Rotations:    G→180, E→90, B→270, H→270, C→90
```

Expected output: solution in **11 steps**, exploring **412 states**.
=======
# temple-trap-solver
This project is an interactive Temple Trap puzzle solver for a 3×3 grid. The goal of the puzzle is to guide the pawn through the tiles and exit via tile 0. The solver finds the optimal sequence of moves using BFS-based search and displays step-by-step animations of both the pawn and tile slides.
>>>>>>> 0834d48aa4790671a4ccaa53c4499a5c3ed056dd
