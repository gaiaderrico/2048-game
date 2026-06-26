import random
import json
import os

# CONSTANTS FOR EXTRA FEATURES
SAVE_FILE = "2048_save.json"
HIGH_SCORES_FILE = "2048_highscores.json"
MAX_HIGH_SCORES = 10
MAX_UNDO_HISTORY = 10

# ==================================================================================

def create_game_state(size=4):
    """
    Creates a new initial game state.

    Args:
        size (int): Grid size (default 4)

    Returns:
        dict: Initial game state
    """
    return {
    "grid": [[0 for _ in range(size)] for _ in range(size)],
    "score": 0,
    "game_over": False,
    "won": False, # For win detection
    "size": size,
    "history": []  # For undo functionality
    }


def get_empty_cells(grid):
    """
    Returns the list of coordinates of empty cells.
    
    Args:
        grid (list): Game grid
    
    Returns:
        list: List of tuples (row, column)
    """
    empty = []
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] == 0:
                empty.append((row, col))
    return empty


def add_random_tile(state):
    """
    Add a random tile (2 or 4) to an empty cell in the grid.

    Args:
        state (dict): Current game state

    Returns:
        bool: True if a tile was added, False otherwise
    """
    grid = state["grid"]
    empty_cells = get_empty_cells(grid)
    
    # If no empty cells are available, no tile can be added
    if not empty_cells:
        return False

    row, col = random.choice(empty_cells)
    # Generate a new tile: either 2 (with a 90% chance) or 4 (with a 10% chance)
    tile = 4 if random.random() < 0.1 else 2
    grid[row][col] = tile
    
    return True



def update_score(state):
    """
    Updates the score in the game state. The score is the sum of all tiles.

    Args:
        state (dict): Current game state

    Returns:
        None
    """
    grid = state["grid"]
    
    # Compute the sum of every tile in the grid
    total = sum(cell for row in grid for cell in row)
    state["score"] = total


def merge_line_left(line):
    """
    Moves and merges tiles in a line to the left.
    
    Args:
        line (list): A grid line
    
    Returns:
        tuple: (new_line)
    
    Example:
        [2, 0, 2, 4] -> ([4, 4, 0, 0])
        [2, 2, 4, 4] -> ([4, 8, 0, 0])
    """
    # Remove all the zeros
    non_zero_line = [x for x in line if x != 0]
    
    new_line_merged = [] 
    i = 0
    
    # Merge adjacent identical values
    while i < len(non_zero_line):
        
        # If we are at the last number, it cannot be merged
        if i == len(non_zero_line) - 1:
            new_line_merged.append(non_zero_line[i])
            i += 1
            
        else:
            # If two adjacent tiles are equal, merge them
            if non_zero_line[i] == non_zero_line[i + 1]:
                merged_value = non_zero_line[i] * 2
                new_line_merged.append(merged_value)
                i += 2 # Skip next tile because it was merged
                
            # Otherwise move the number to the merged line
            else:
                new_line_merged.append(non_zero_line[i])
                i += 1
                    
    # Fill with zeros on the right
    while len(new_line_merged) < len(line):
        new_line_merged.append(0)
    
    return new_line_merged
    

def transpose_grid(grid):
    """
    Returns the transpose of the grid.
    
    Args:
        grid (list): Grid to transpose
    
    Returns:
        list: Transposed grid
    """
    size = len(grid)
    return [[grid[row][col] for row in range(size)] for col in range(size)]


def reverse_grid_rows(grid):
    """
    Returns a grid with reversed rows.
    
    Args:
        grid (list): Original grid
    
    Returns:
        list: Grid with reversed rows
    """
    return [row[::-1] for row in grid]


def move_left(state):
    """
    Returns a new state after moving left.
    
    Args:
        state (dict): Current game state
    
    Returns:
        dict: New state after the move
    """
    grid = state["grid"]
    new_grid = []
    changed = False # Becomes True if at least one row is modified

    for row in grid:
        new_row = merge_line_left(row)
        new_grid.append(new_row)
        # If the row changed, the move is valid
        if new_row != row:
            changed = True

    # Update the game state and the score 
    state["grid"] = new_grid
    update_score(state)
    return changed


def move_right(state):
    """Returns a new state after moving right."""
    
    # Reverse rows to transform a right move into a left move
    state["grid"] = reverse_grid_rows(state["grid"])

    # Reuse move_left logic
    changed = move_left(state)

    # Restore original orientation
    state["grid"] = reverse_grid_rows(state["grid"])
    return changed


def move_up(state):
    """Returns a new state after moving up."""
    
    # Transpose grid to turn columns into rows
    state["grid"] = transpose_grid(state["grid"])
    
    # Apply left move on transposed grid
    changed = move_left(state)

    # Transpose back to original orientation
    state["grid"] = transpose_grid(state["grid"])
    return changed


def move_down(state):
    """Returns a new state after moving down."""
    
    # Transpose grid to work on columns as rows
    state["grid"] = transpose_grid(state["grid"])

    # Apply right move on transposed grid
    changed = move_right(state)

    # Transpose back to original orientation
    state["grid"] = transpose_grid(state["grid"])
    return changed


def can_move(grid):
    """
    Checks if at least one move is possible.
    
    Args:
        grid (list): Grid to check
    
    Returns:
        bool: True if a move is possible, False otherwise
    """
    size = len(grid)

    # Check for empty cells
    for row in range(size):
        for col in range(size):
            if grid[row][col] == 0:
                return True

    # Check for horizontal merges
    for row in range(size):
        for col in range(size - 1):
            if grid[row][col] == grid[row][col + 1]:
                return True

    # Check for vertical merges
    for col in range(size):
        for row in range(size - 1):
            if grid[row][col] == grid[row + 1][col]:
                return True

    return False



def update_game_over(state):
    """
    Returns a new state with game_over updated.
    
    Args:
        state (dict): Current state
    
    Returns:
        dict: New state with updated game_over
    """
    state["game_over"] = not can_move(state["grid"])
    return state


def play_move(state, direction):
    """
    Performs a move in the given direction.
    
    Args:
        state (dict): Current game state
        direction (str): 'up', 'down', 'left', 'right'
    
    Returns:
        dict: New state after the move
    """
    # 1. Perform the move according to direction
    move_functions = {
        "up": move_up,
        "down": move_down,
        "left": move_left,
        "right": move_right
    }

    if direction not in move_functions:
        return state

    changed = move_functions[direction](state)

    # 2. If the grid has changed:
    if changed:
        # Add a new tile
        add_random_tile(state)
        # Check game over
        update_game_over(state)
        # Check win state
        update_win_state(state)

    # 3. Return the new state
    return state

# EXTRA FEATURES

# Undo move

def copy_state(state):
    """
    Creates a deep copy of the game state.
    
    """
    return {
        "grid": [row[:] for row in state["grid"]],
        "score": state["score"],
        "game_over": state["game_over"],
        "won": state["won"],
        "size": state["size"]
    }

def save_to_history(state):
    """
    Saves the current state to history for undo functionality.
    
    """
    if "history" not in state:
        state["history"] = []

    # Save a copy of current state (without history)
    state_copy = copy_state(state)
    state["history"].append(state_copy)

    # Limit history size
    if len(state["history"]) > MAX_UNDO_HISTORY:
        state["history"].pop(0)
        

def undo_move(state):
    """
    Restores the previous game state.

    Args:
        state (dict): Current game state

    Returns:
        bool: True if undo was successful, False otherwise
    """
    if "history" not in state or len(state["history"]) == 0:
        return False

    # Get the previous state
    previous = state["history"].pop()

    # Restore the state
    state["grid"] = previous["grid"]
    state["score"] = previous["score"]
    state["game_over"] = previous["game_over"]
    state["won"] = previous["won"]

    return True


def play_move_with_undo(state, direction):
    """
    Performs a move with undo support.
    """
    # Save grid state before move to detect changes
    old_grid = [row[:] for row in state["grid"]]

    # Save current state before move
    save_to_history(state)

    play_move(state, direction)

    # Check if grid changed by comparing with old grid
    changed = state["grid"] != old_grid

    # If move didn't change anything, remove from history
    if not changed:
        if state["history"]:
            state["history"].pop()

    return changed

# Save/Load Game

def save_game(state, filename=SAVE_FILE):
    try:
        # Build a minimal JSON-serializable snapshot of the game (exclude undo history)
        save_data = {
            "grid": state["grid"],
            "score": state["score"],
            "game_over": state["game_over"],
            "won": state["won"],
            "size": state["size"]
        }
        # Write the snapshot to disk (creates the file if it doesn't exist, overwrites otherwise)
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(save_data, f)

        return True
    except Exception:
        return False
    
    
def load_game(filename=SAVE_FILE):
    """
    Loads a game state from a JSON file.

    Args:
        filename (str): Save file name

    Returns:
        dict: Loaded game state, or None if load failed
    """
    try:
        if not os.path.exists(filename):
            return None
        
        # Read the saved JSON data from disk and rebuild a valid game state dictionary
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)

        state = {
            "grid": data["grid"],
            "score": data["score"],
            "game_over": data["game_over"],
            "won": data.get("won", False),
            "size": data["size"]
        }

        # History is not stored in the save file; start with an empty undo history after loading
        state["history"] = []

        return state
    except Exception:
        return None
    
    
def has_save_file(filename=SAVE_FILE):
    """
    Checks if a save file exists.

    Args:
        filename (str): Save file name

    Returns:
        bool: True if the save file exists, False otherwise
    """
    return os.path.exists(filename)


def delete_save(filename=SAVE_FILE):
    """
    Deletes the save file if it exists.

    Args:
        filename (str): Save file name

    Returns:
        None
    """
    try:
        if os.path.exists(filename):
            os.remove(filename)
    except Exception:
        pass

# High Scores

def load_high_scores(filename=HIGH_SCORES_FILE):
    """
    Loads the high scores list from a JSON file.

    Args:
        filename (str): High scores file name

    Returns:
        list: List of scores (ints), sorted from highest to lowest
    """
    try:
        # If the high score file doesn't exist yet, return an empty ranking
        if not os.path.exists(filename):
            return []

        with open(filename, "r", encoding="utf-8") as f:
            scores = json.load(f)

        # Defensive checks: ensure it's a list of ints
        if not isinstance(scores, list):
            return []

        clean = []
        for x in scores:
            if isinstance(x, int):
                clean.append(x)

        #  Keep the ranking sorted and limited to the top MAX_HIGH_SCORES       
        clean.sort(reverse=True)
        return clean[:MAX_HIGH_SCORES]

    except Exception:
        return []
    

def save_high_scores(scores, filename=HIGH_SCORES_FILE):
    """
    Saves the high scores list to a JSON file.

    Args:
        scores (list): List of int scores
        filename (str): High scores file name

    Returns:
        bool: True if saved successfully, False otherwise
    """
    try:
        # Clean, sort and truncate scores before saving
        clean = [x for x in scores if isinstance(x, int)]
        clean.sort(reverse=True)
        clean = clean[:MAX_HIGH_SCORES]

        # Write the ranking to disk in a readable JSON format
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(clean, f, indent=2)
        return True
    
    except Exception:
        return False
    

def add_high_score(state, filename=HIGH_SCORES_FILE, max_scores=MAX_HIGH_SCORES):
    """
    Adds the current state's score to the high score list (if it fits).

    Args:
        state (dict): Game state
        filename (str): High scores file name
        max_scores (int): Maximum number of scores to keep

    Returns:
        int: Position in the ranking (1-based), or 0 if not added
    """
    
    # Load existing ranking, insert current score, then re-sort and keep only the top scores
    scores = load_high_scores(filename)
    current = state["score"]
    scores.append(current)
    scores.sort(reverse=True)
    scores = scores[:max_scores]

    save_high_scores(scores, filename)

    if current in scores:
        return scores.index(current) + 1
    return 0


def is_high_score(state, filename=HIGH_SCORES_FILE, max_scores=MAX_HIGH_SCORES):
    """
    Checks if the current score qualifies as a high score.

    Args:
        state (dict): Game state (must contain "score")
        filename (str): High scores file name
        max_scores (int): Maximum number of high scores allowed

    Returns:
        bool: True if the score qualifies, False otherwise
    """
    scores = load_high_scores(filename)

    current = state["score"]
    
    # If there is still room in the ranking, it's a high score
    if len(scores) < max_scores:
        return True

    # Otherwise, check if it beats the lowest high score
    return current > scores[-1]

def reset_high_scores(filename=HIGH_SCORES_FILE):
    """
    Deletes the high scores file (useful for testing or resetting the ranking).

    Args:
        filename (str): High scores file name

    Returns:
        None
    """
    try:
        if os.path.exists(filename):
            os.remove(filename)
    except Exception:
        pass

# Win detection

def has_won(grid, target=2048):
    """
    Checks if the grid contains a tile >= target.

    Args:
        grid (list): Game grid
        target (int): Winning tile value (default 2048)

    Returns:
        bool: True if a tile >= target exists, False otherwise
    """
    for row in grid:
        for value in row:
            if value >= target:
                return True
    return False

            
def update_win_state(state, target=2048):
    """
    Updates state["won"] depending on whether the player reached the target tile.

    Args:
        state (dict): Game state
        target (int): Winning tile value (default 2048)

    Returns:
        None
    """
    state["won"] = has_won(state["grid"], target)


