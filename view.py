import rich.box
from rich.console import Console
from rich.table import Table
from rich.text import Text
import readchar

def get_player_input():
    """
    Waits for and returns player input.

    Returns:
        str: Direction ('up', 'down', 'left', 'right') or 'quit', 'undo', 'save', 'highscores' or None
    """
    try:
        key = readchar.readkey()

        # Map keys to directions
        key_mapping = {
            readchar.key.UP: 'up',
            readchar.key.DOWN: 'down',
            readchar.key.LEFT: 'left',
            readchar.key.RIGHT: 'right',
            'q': 'quit',
            'Q': 'quit',
            'u': 'undo',
            'U': 'undo',
            's': 'save',
            'S': 'save',
            'n': 'new',
            'N': 'new',
            'h': 'highscores',
            'H': 'highscores'
        }

        return key_mapping.get(key, None)

    except Exception:
        return None


def test_input():
    """
    Waits for an arrow key until "q" or "Q" is input.
    """
    k = get_player_input()
    while k != "quit":
        print(k)
        k = get_player_input()
    print(k)
    
def wait_any_key():
    """
    Blocks until the user presses any key.
    """
    try:
        readchar.readkey()
    except Exception:
        pass
    
# Color palette for tiles
TILE_STYLES = {
    0: "dim white on grey23",  # Empty
    2: "black on grey78",  # 2
    4: "black on grey74",  # 4
    8: "white on dark_orange",  # 8
    16: "white on orange1",  # 16
    32: "white on red",  # 32
    64: "white on red3",  # 64
    128: "black on yellow",  # 128
    256: "black on gold1",  # 256
    512: "black on yellow1",  # 512
    1024: "black on gold3",  # 1024
    2048: "white on yellow1 bold",  # 2048
}


def create_console():
    """
    Creates a Rich console instance.

    Returns:
        Console: Console instance
    """
    return Console()


def get_tile_style(value):
    """
    Returns the style (color, background) for a tile value.

    Args:
        value (int): Tile value

    Returns:
        str: Rich style string
    """
    if value not in TILE_STYLES:
        # For values > 2048
        return "white on magenta bold"
    return TILE_STYLES[value]


def create_grid_table(state):
    """
    Creates a Rich Table representing the game grid.

    Args:
        state (dict): Game state

    Returns:
        Table: Styled Rich table
    """

    grid = state['grid']

    # Create table without headers
    table = Table(show_header=False, show_edge=True, show_lines=True, pad_edge=False,
                  box=rich.box.HEAVY_EDGE, padding=(0, 0))

    # Add columns
    for _ in range(len(grid)):
        table.add_column(justify="center", width=6)

    # Add rows with styled tiles
    for row in grid:
        styled_cells = []
        for value in row:
            if value == 0:
                # Empty cell
                cell = Text("·", style=get_tile_style(0))
            else:
                # Tile with value
                cell = Text(str(value), style=get_tile_style(value))
            styled_cells.append(cell)

        table.add_row(*styled_cells)

    return table

def display_state(console, state, message=None):
    """
    Clears the screen and displays the grid, the score, status (win/game over), optional message and controls.

    """
    console.clear()
    table = create_grid_table(state)
    console.print(table)
    console.print(f"Score: {state['score']}", style="bold white")
    
    # Status indicators
    if state.get("won", False):
        console.print("You reached 2048! (You can continue)", style="bold yellow")

    if state.get("game_over", False):
        console.print("GAME OVER", style="bold red")

    # Optional feedback (undo/save/high score info)
    if message:
        console.print(message, style="bold cyan")

    # Controls
    console.print(
        "Controls: arrows=move | U=undo | S=save | H=high scores | Q=quit",
        style="dim white"
    )


def display_quit(console, state):
    """
    Display a quit message (different from game over).
    """
    console.clear()
    console.print("You quit.", style="bold yellow")
    console.print(f"Final score: {state['score']}", style="bold white")


def display_win_blocking(console, state):
    """
    Optional blocking win screen (if you want to pause when player reaches 2048).
    The controller can call this once.
    """
    display_state(console, state)
    console.print("YOU WIN!", style="bold yellow")
    console.print("Press any key to continue...", style="dim white")
    wait_any_key()


def display_game_over_blocking(console, state):
    """
    Optional blocking game over screen.
    """
    display_state(console, state)
    console.print("Press any key to exit...", style="dim white")
    wait_any_key()


def display_high_scores(console, scores):
    """
    Displays the high scores screen.
    Expects: scores is a list of ints sorted from highest to lowest.
    """
    console.clear()
    console.print("High Scores", style="bold white")
    console.print("")

    # If there are no saved scores, display a message and return
    if not scores:
        console.print("No high scores yet.", style="dim white")
        console.print("\nPress any key to go back.", style="dim white")
        wait_any_key()
        return

    # Create a table to display the ranking
    table = Table(show_header=True, header_style="bold white", box=rich.box.SIMPLE)
    table.add_column("#", justify="right", width=4)
    table.add_column("Score", justify="right", width=10)

    # Add one row per score
    for index, score in enumerate(scores, start=1):
        table.add_row(str(index), str(score))

    console.print(table)
    console.print("\nPress any key to go back.", style="dim white")
    wait_any_key()
    
    
def display_new_high_score(console, state, position):
    """
    Displays a congratulations message for a new high score.

    Args:
        console (Console): Rich console instance
        state (dict): Game state
        position (int): Position in high scores (1-based)
    """
    console.clear()

    # Title
    console.print("NEW HIGH SCORE!", style="bold green")
    console.print()

    # Grid
    table = create_grid_table(state)
    console.print(table)
    console.print()

    # Position message
    if position == 1:
        console.print("You got the #1 spot!", style="bold yellow")
    elif position == 2:
        console.print("You got the #2 spot!", style="bold bright_white")
    elif position == 3:
        console.print("You got the #3 spot!", style="bold orange1")
    else:
        console.print(f"You ranked #{position}!", style="bold cyan")

    console.print()

    # Score
    console.print(f"Final Score: {state['score']}", style="bold cyan")
    console.print()

    # Prompt
    console.print("Press any key to continue", style="dim white")
    
    wait_any_key()


def display_menu(console, has_save):
    """
    Displays the main menu.
    """
    console.clear()
    console.print("2048", style="bold white")
    console.print()

    console.print("1) New game", style="bold white")
    if has_save:
        console.print("2) Continue", style="bold white")
    else:
        console.print("2) Continue (no save found)", style="dim white")

    console.print("3) High scores", style="bold white")
    console.print("Q) Quit", style="bold white")
    console.print()
    console.print("Choose an option: 1 / 2 / 3 / Q", style="dim white")
    
def get_menu_input():
    """
    Reads and returns a menu choice: '1', '2', '3', or 'quit'.
    Returns None for other keys.
    """
    try:
        key = readchar.readkey()
        mapping = {
            "1": "1",
            "2": "2",
            "3": "3",
            "n": "1",
            "N": "1",
            "q": "quit",
            "Q": "quit",
        }
        return mapping.get(key, None)
    except Exception:
        return None