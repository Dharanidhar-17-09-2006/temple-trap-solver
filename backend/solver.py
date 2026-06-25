import heapq
from collections import deque


class Templetrap():
    def __init__(self, initial_board, pawn_position, pawn_layer, tiles_rotated):
        self.initial_state = [initial_board, pawn_position, pawn_layer]

        self.tiles = {
            "A": {"top": {"I", "II"}, "ground": set(), "hole": False, "stairs": None},
            "B": {"top": {"I", "II"}, "ground": set(), "hole": False, "stairs": None},
            "C": {"top": {"II", "IV"}, "ground": set(), "hole": False, "stairs": None},
            "D": {"top": {"IV"}, "ground": {"II"}, "hole": True, "stairs": "IV"},
            "E": {"top": {"IV"}, "ground": {"II"}, "hole": True, "stairs": "IV"},
            "F": {"top": set(), "ground": {"I", "II"}, "hole": True, "stairs": None},
            "G": {"top": set(), "ground": {"I", "II"}, "hole": True, "stairs": None},
            "H": {"top": set(), "ground": {"I", "II"}, "hole": True, "stairs": None},
        }

        for tile_name, rotation_angle in tiles_rotated.items():
            if rotation_angle == 90:
                if tile_name in ("A", "B"):
                    self.tiles[tile_name]["top"] = {"II", "III"}
                elif tile_name == "C":
                    self.tiles[tile_name]["top"] = {"III", "I"}
                elif tile_name in ("D", "E"):
                    self.tiles[tile_name].update({"top": {"I"}, "stairs": "I", "ground": {"III"}})
                else:
                    self.tiles[tile_name]["ground"] = {"II", "III"}
            elif rotation_angle == 180:
                if tile_name in ("A", "B"):
                    self.tiles[tile_name]["top"] = {"III", "IV"}
                elif tile_name == "C":
                    self.tiles[tile_name]["top"] = {"II", "IV"}
                elif tile_name in ("D", "E"):
                    self.tiles[tile_name].update({"top": {"II"}, "stairs": "II", "ground": {"IV"}})
                else:
                    self.tiles[tile_name]["ground"] = {"III", "IV"}
            elif rotation_angle == 270:
                if tile_name in ("A", "B"):
                    self.tiles[tile_name]["top"] = {"IV", "I"}
                elif tile_name == "C":
                    self.tiles[tile_name]["top"] = {"III", "I"}
                elif tile_name in ("D", "E"):
                    self.tiles[tile_name].update({"top": {"III"}, "stairs": "III", "ground": {"I"}})
                else:
                    self.tiles[tile_name]["ground"] = {"IV", "I"}

    def adj_tiles(self, pawn_pos):
        adj = {}
        if (pawn_pos + 1) % 3 != 0:
            adj[pawn_pos + 1] = 0
        if pawn_pos % 3 != 0:
            adj[pawn_pos - 1] = 1
        if pawn_pos - 3 >= 0:
            adj[pawn_pos - 3] = 2
        if pawn_pos + 3 <= 8:
            adj[pawn_pos + 3] = 3
        return adj

    def get_possible_moves(self, state):
        board, pawn_pos, pawn_lay = state
        possible_moves = []
        tile_type = board[pawn_pos]
        tile_info = self.tiles[tile_type]

        if tile_info["stairs"]:
            new_layer = "ground" if pawn_lay == "top" else "top"
            possible_moves.append(([board, pawn_pos, new_layer], 1))

        openings = tile_info[pawn_lay]
        for adj_pos, direction in self.adj_tiles(pawn_pos).items():
            if board[adj_pos] == "_":
                continue
            adj_tile_type = board[adj_pos]
            adj_openings = self.tiles[adj_tile_type][pawn_lay]
            can_move = False
            if direction == 0 and "II" in openings and "IV" in adj_openings:
                can_move = True
            elif direction == 1 and "IV" in openings and "II" in adj_openings:
                can_move = True
            elif direction == 2 and "I" in openings and "III" in adj_openings:
                can_move = True
            elif direction == 3 and "III" in openings and "I" in adj_openings:
                can_move = True
            if can_move:
                possible_moves.append(([board, adj_pos, pawn_lay], 1))

        if tile_info["hole"]:
            try:
                blank_pos = board.index("_")
                for adj_tile_pos in self.adj_tiles(blank_pos):
                    if adj_tile_pos == pawn_pos:
                        continue
                    new_board = list(board)
                    new_board[blank_pos], new_board[adj_tile_pos] = new_board[adj_tile_pos], new_board[blank_pos]
                    possible_moves.append(([new_board, pawn_pos, pawn_lay], 1))
            except ValueError:
                pass

        return possible_moves

    def goal_reached(self, state):
        board, pawn_pos, pawn_lay = state
        if pawn_pos != 0 or pawn_lay != "top":
            return False
        first_tile = board[0]
        if first_tile == "_":
            return False
        exit_tile = self.tiles[first_tile]
        return "IV" in exit_tile["top"]

    def heuristic(self, state):
        """
        Manhattan distance heuristic for A*.
        Estimates cost to reach position 0 (exit) on top layer.
        """
        board, pawn_pos, pawn_lay = state
        row, col = divmod(pawn_pos, 3)
        # Manhattan distance to position 0 (row=0, col=0)
        dist = row + col
        # Add 1 if on ground layer (needs a floor change)
        layer_penalty = 1 if pawn_lay != "top" else 0
        return dist + layer_penalty

    def solve(self):
        """BFS solver"""
        start_state = self.initial_state
        queue = deque([start_state])
        visited = {(tuple(start_state[0]), start_state[1], start_state[2])}
        parent = {(tuple(start_state[0]), start_state[1], start_state[2]): None}
        explored = 0

        while queue:
            explored += 1
            current_state = queue.popleft()

            if self.goal_reached(current_state):
                goal_state = [current_state[0], -1, current_state[2]]
                parent[(tuple(goal_state[0]), goal_state[1], goal_state[2])] = current_state
                path = self.reconstruct(parent, goal_state)
                return path, explored

            for next_state, _ in self.get_possible_moves(current_state):
                state_key = (tuple(next_state[0]), next_state[1], next_state[2])
                if state_key not in visited:
                    visited.add(state_key)
                    parent[state_key] = current_state
                    queue.append(next_state)

        return None, explored

    def solve_astar(self):
        """A* solver with Manhattan distance heuristic"""
        start_state = self.initial_state
        start_key = (tuple(start_state[0]), start_state[1], start_state[2])

        # (f_score, g_score, counter, state)
        counter = 0
        g_score = {start_key: 0}
        f_score = self.heuristic(start_state)
        heap = [(f_score, 0, counter, start_state)]
        parent = {start_key: None}
        visited = set()
        explored = 0

        while heap:
            f, g, _, current_state = heapq.heappop(heap)
            current_key = (tuple(current_state[0]), current_state[1], current_state[2])

            if current_key in visited:
                continue
            visited.add(current_key)
            explored += 1

            if self.goal_reached(current_state):
                goal_state = [current_state[0], -1, current_state[2]]
                goal_key = (tuple(goal_state[0]), goal_state[1], goal_state[2])
                parent[goal_key] = current_state
                path = self.reconstruct(parent, goal_state)
                return path, explored

            for next_state, cost in self.get_possible_moves(current_state):
                next_key = (tuple(next_state[0]), next_state[1], next_state[2])
                if next_key in visited:
                    continue
                tentative_g = g_score[current_key] + cost
                if tentative_g < g_score.get(next_key, float('inf')):
                    g_score[next_key] = tentative_g
                    h = self.heuristic(next_state)
                    f_new = tentative_g + h
                    counter += 1
                    heapq.heappush(heap, (f_new, tentative_g, counter, next_state))
                    parent[next_key] = current_state

        return None, explored

    def reconstruct(self, parent, goal_state):
        path = []
        current = goal_state
        key = (tuple(current[0]), current[1], current[2])
        while key in parent:
            path.append(current)
            current = parent[key]
            if not current:
                break
            key = (tuple(current[0]), current[1], current[2])
        path.reverse()
        return path


TILE_SYMBOLS = {
    "A": "=", "B": "■", "C": "+", "D": "◆",
    "E": "*", "F": "▶", "G": "X", "H": "●"
}

TILE_NAMES = {
    "A": "Passage (A)", "B": "Wall (B)", "C": "Cross (C)", "D": "Stairs (D)",
    "E": "Stairs (E)", "F": "Hole (F)", "G": "Hole (G)", "H": "Hole (H)"
}


def build_move_sequence(solution_path):
    steps = []
    if not solution_path:
        return steps

    for i in range(1, len(solution_path)):
        prev_board, prev_pawn_pos, prev_pawn_layer = solution_path[i - 1]
        curr_board, curr_pawn_pos, curr_pawn_layer = solution_path[i]

        prev_board_t = tuple(prev_board) if not isinstance(prev_board, tuple) else prev_board
        curr_board_t = tuple(curr_board) if not isinstance(curr_board, tuple) else curr_board

        step = {
            "board": list(curr_board_t),
            "pawn_pos": curr_pawn_pos,
            "pawn_layer": curr_pawn_layer,
        }

        if prev_board_t != curr_board_t:
            prev_blank = prev_board_t.index('_')
            curr_blank = curr_board_t.index('_')
            moved_tile_char = prev_board_t[curr_blank]
            symbol = TILE_SYMBOLS.get(moved_tile_char, '?')
            pos_diff = prev_blank - curr_blank
            dir_map = {1: '→', -1: '←', 3: '↓', -3: '↑'}
            direction = dir_map.get(pos_diff, '?')
            step["type"] = "slide"
            step["symbol"] = symbol
            step["tile"] = moved_tile_char
            step["direction"] = direction
            step["description"] = f"Slide tile {moved_tile_char} ({symbol}) {direction}"
        elif prev_pawn_layer != curr_pawn_layer:
            step["type"] = "floor_change"
            step["symbol"] = "⇕"
            step["direction"] = "⇕"
            step["description"] = f"Change floor: {prev_pawn_layer} → {curr_pawn_layer}"
        else:
            pos_diff = prev_pawn_pos - curr_pawn_pos
            dir_map = {1: '←', -1: '→', 3: '↑', -3: '↓'}
            direction = dir_map.get(pos_diff, '?')
            step["type"] = "pawn_move"
            step["symbol"] = "🟢"
            step["direction"] = direction
            step["description"] = f"Move pawn {direction} (pos {prev_pawn_pos} → {curr_pawn_pos})"

        steps.append(step)

    return steps


def get_symbolic_solution(solution_path):
    if not solution_path:
        return ""

    pawn_moves_buffer = []
    output_parts = []

    for i in range(1, len(solution_path)):
        prev_board, prev_pawn_pos, prev_pawn_layer = solution_path[i - 1]
        curr_board, curr_pawn_pos, curr_pawn_layer = solution_path[i]

        prev_board_t = tuple(prev_board) if not isinstance(prev_board, tuple) else prev_board
        curr_board_t = tuple(curr_board) if not isinstance(curr_board, tuple) else curr_board

        if prev_board_t != curr_board_t:
            if pawn_moves_buffer:
                output_parts.append(f"🟢{''.join(pawn_moves_buffer)}")
                pawn_moves_buffer = []
            prev_blank = prev_board_t.index('_')
            curr_blank = curr_board_t.index('_')
            moved_tile_char = prev_board_t[curr_blank]
            symbol = TILE_SYMBOLS.get(moved_tile_char, '?')
            pos_diff = prev_blank - curr_blank
            dir_map = {1: '→', -1: '←', 3: '↓', -3: '↑'}
            direction = dir_map.get(pos_diff, '?')
            output_parts.append(f"{symbol}{direction}")
        elif prev_pawn_pos != curr_pawn_pos or prev_pawn_layer != curr_pawn_layer:
            if prev_pawn_layer != curr_pawn_layer:
                pawn_moves_buffer.append('⇕')
            else:
                pos_diff = prev_pawn_pos - curr_pawn_pos
                dir_map = {1: '←', -1: '→', 3: '↑', -3: '↓'}
                pawn_moves_buffer.append(dir_map.get(pos_diff, '?'))

    if pawn_moves_buffer:
        if solution_path[-1][1] == -1:
            pawn_moves_buffer.append('←')
        output_parts.append(f"🟢{''.join(pawn_moves_buffer)}")

    return "  ".join(output_parts)