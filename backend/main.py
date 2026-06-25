from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, field_validator
from typing import Dict, List, Optional
import os

from solver import Templetrap, build_move_sequence, get_symbolic_solution, TILE_SYMBOLS, TILE_NAMES

app = FastAPI(title="Temple Trap Solver API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")


class SolveRequest(BaseModel):
    board: str
    pawn_pos: int
    pawn_layer: str
    tiles_rotated: Optional[Dict[str, int]] = {}
    algorithm: Optional[str] = "bfs"  # "bfs" or "astar"

    @field_validator("board")
    @classmethod
    def validate_board(cls, v):
        v = v.upper().strip()
        if len(v) != 9:
            raise ValueError("Board must be exactly 9 characters.")
        valid_chars = set("ABCDEFGH_")
        for ch in v:
            if ch not in valid_chars:
                raise ValueError(f"Invalid tile character: {ch}. Must be A–H or _.")
        if v.count("_") != 1:
            raise ValueError("Board must contain exactly one empty space '_'.")
        return v

    @field_validator("pawn_pos")
    @classmethod
    def validate_pawn_pos(cls, v):
        if not (0 <= v <= 8):
            raise ValueError("Pawn position must be between 0 and 8.")
        return v

    @field_validator("pawn_layer")
    @classmethod
    def validate_pawn_layer(cls, v):
        v = v.lower().strip()
        if v not in ("top", "ground"):
            raise ValueError("Pawn layer must be 'top' or 'ground'.")
        return v

    @field_validator("tiles_rotated")
    @classmethod
    def validate_rotations(cls, v):
        valid_tiles = set("ABCDEFGH")
        valid_angles = {0, 90, 180, 270}
        for tile, angle in v.items():
            if tile.upper() not in valid_tiles:
                raise ValueError(f"Invalid tile name for rotation: {tile}")
            if angle not in valid_angles:
                raise ValueError(f"Invalid rotation angle {angle}.")
        return {k.upper(): v for k, v in v.items()}

    @field_validator("algorithm")
    @classmethod
    def validate_algorithm(cls, v):
        if v not in ("bfs", "astar"):
            raise ValueError("Algorithm must be 'bfs' or 'astar'.")
        return v


class StepDetail(BaseModel):
    type: str
    symbol: str
    direction: str
    description: str
    board: List[str]
    pawn_pos: int
    pawn_layer: str
    tile: Optional[str] = None


class SolveResponse(BaseModel):
    success: bool
    steps: int
    states_explored: int
    symbolic_solution: str
    move_sequence: List[StepDetail]
    initial_board: List[str]
    initial_pawn_pos: int
    initial_pawn_layer: str
    algorithm: str
    message: str


@app.get("/")
def root():
    return FileResponse(os.path.join(frontend_path, "index.html"))


@app.post("/solve", response_model=SolveResponse)
def solve_puzzle(req: SolveRequest):
    initial_board = list(req.board)

    if initial_board[req.pawn_pos] == "_":
        raise HTTPException(status_code=400, detail="Pawn cannot start on the empty space '_'.")

    try:
        puzzle = Templetrap(initial_board, req.pawn_pos, req.pawn_layer, req.tiles_rotated)
        if req.algorithm == "astar":
            solution_path, explored = puzzle.solve_astar()
        else:
            solution_path, explored = puzzle.solve()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Solver error: {str(e)}")

    if solution_path is None:
        return SolveResponse(
            success=False,
            steps=0,
            states_explored=explored,
            symbolic_solution="",
            move_sequence=[],
            initial_board=initial_board,
            initial_pawn_pos=req.pawn_pos,
            initial_pawn_layer=req.pawn_layer,
            algorithm=req.algorithm,
            message=f"No solution found after exploring {explored} states.",
        )

    fixed_path = []
    for step in solution_path:
        fixed_path.append([tuple(step[0]), step[1], step[2]])

    num_steps = len(fixed_path) - 1
    symbolic = get_symbolic_solution(fixed_path)
    moves = build_move_sequence(fixed_path)

    move_details = []
    for m in moves:
        move_details.append(StepDetail(
            type=m["type"],
            symbol=m.get("symbol", ""),
            direction=m.get("direction", ""),
            description=m["description"],
            board=m["board"],
            pawn_pos=m["pawn_pos"],
            pawn_layer=m["pawn_layer"],
            tile=m.get("tile"),
        ))

    return SolveResponse(
        success=True,
        steps=num_steps,
        states_explored=explored,
        symbolic_solution=symbolic,
        move_sequence=move_details,
        initial_board=initial_board,
        initial_pawn_pos=req.pawn_pos,
        initial_pawn_layer=req.pawn_layer,
        algorithm=req.algorithm,
        message=f"Solution found in {num_steps} steps ({req.algorithm.upper()}) after exploring {explored} states.",
    )


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)