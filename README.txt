2048 GAME

DESCRIPTION

This is a terminal-based implementation of the classic 2048 game, developed in Python following the MVC (Model-View-Controller) pattern.
The game uses the "rich" library for a styled terminal interface and the "readchar" library to handle real-time keyboard input.


REQUIREMENTS

- Python 3.6 or higher
- rich library (pip3 install rich)
- readchar library (pip3 install readchar)

Installation:
    pip3 install rich readchar


HOW TO RUN

From the terminal, navigate to the game directory and run:

    python3 controller.py


GAME RULES

- The game is played on a 4x4 grid
- At each valid move, a new tile (2 or 4) appears in a random empty cell:
  - 2 appears with 90% probability
  - 4 appears with 10% probability
- Use arrow keys to slide all tiles in one same direction
- When two tiles with the same number collide, they merge into one tile with
  double the value
- The goal is to create a tile with the value 2048
- The game ends when no more moves are possible


CONTROLS

During gameplay:
    Arrow Keys  - Move tiles (Up, Down, Left, Right)
    U           - Undo last move (up to 10 moves)
    S           - Save current game
    N           - Start new game
    H           - View high scores
    Q           - Quit (auto-saves if game is not over)

In menu:
    1           - New Game
    2           - Continue Saved Game
    3           - View High Scores
    Q           - Quit


PROJECT STRUCTURE

2048-game:
    model.py        - Game logic (pure functions)
    view.py         - Display and input handling (rich + readchar)
    controller.py   - Main game loop and menu system
    README.txt      - This documentation file


IMPLEMENTED FEATURES

1. CORE GAME (Required)
   - 4x4 game grid with tile merging
   - Random tile generation (2 or 4)
   - Movement in all 4 directions
   - Score tracking (sum of all tiles)
   - Game over detection
   - Win detection (reaching 2048)
   - Styled terminal display using rich library

2. INITIAL MENU (Optional Feature)
   - Main menu displayed at program start
   - Options to start a new game, continue a saved game,
     view high scores or quit
   - Menu navigation handled by the controller

3. UNDO FUNCTIONALITY (Optional Feature)
   - Press U to undo the last move
   - Keeps history of up to 10 moves
   - Invalid moves are not stored in history
   - Helpful for recovering from mistakes

4. SAVE/LOAD GAME (Optional Feature)
   - Automatically saves game when quitting with Q
   - Saved game can be loaded and continued later
   - Save manually with S key during gameplay
   - Save file: 2048_save.json
   - Undo history is not saved (starts empty after loading)

5. HIGH SCORES (Optional Feature)
   - Stores the top 10 scores achieved
   - Scores are saved between game sessions
   - Scores are sorted from highest to lowest
   - High scores file: 2048_highscores.json
   - Special message when a new high score is reached

6. WIN DETECTION
   - The model detects when a tile ≥ 2048 appears
   - A 'won' flag is stored in the game state
   - The win message is shown only once
   - The player can continue playing after winning


MVC ARCHITECTURE

The project follows the Model-View-Controller pattern:

MODEL (model.py):
    - Contains all game logic as pure functions
    - Manages game state (grid, score, game_over, won)
    - Handles tile movement, merging, win and game-over detection
    - Implements undo features, save/load and high scores

VIEW (view.py):
    - Handles all display using the rich library
    - Manages keyboard input using readchar
    - Displays the grid, score, menus, status messages and high scores

CONTROLLER (controller.py):
    - Coordinates the interaction between model and view
    - Implements main menu and main game loop
    - Handles user input and game flow
    - Manages quitting, saving, undo and high score display


ERROR HANDLING 

- Invalid key inputs are ignored
- Save and load operations handle missing or corrupted files
- Defensive checks are used when reading JSON data


FUNCTIONS IMPLEMENTED

model.py:
    - create_game_state()                : Initialize new game
    - get_empty_cells()                  : Find empty grid positions
    - add_random_tile()                  : Add 2 or 4 to random empty cell
    - update_score()                     : Calculate score from grid
    - merge_line_left()                  : Core merge algorithm
    - transpose_grid()                   : Grid transformation
    - reverse_grid_rows()                : Grid transformation
    - move_left/right/up/down()          : Movement functions
    - can_move()                         : Check if moves available
    - update_game_over()                 : Update game over state
    - play_move()                        : Execute a game move
    - copy_state()                       : Create a snapshot for undo
    - save_to_history()                  : Save state for undo
    - undo_move()                        : Restore previous state
    - play_move_with_undo()              : Move with history tracking
    - save_game()                        : Save game to file
    - load_game()                        : Load game from file
    - has_save_file()                    : Check if save exists
    - delete_save()                      : Delete save file
    - load_high_scores()                 : Load high scores
    - save_high_scores()                 : Save high scores
    - add_high_score()                   : Add new high score
    - is_high_score()                    : Check high score eligibility
    - reset_high_scores()                : Clear high scores
    - has_won()                          : Check win condition
    - update_win_state()                 : Update win flag

view.py:
    - get_player_input()                 : Read keyboard input
    - test_input()                       : Input debugging helper
    - wait_any_key()                     : Pause until key press
    - create_console()                   : Create rich console
    - get_tile_style()                   : Get color for tile value
    - create_grid_table()                : Create styled grid display
    - display_state()                    : Show game screen
    - display_game_over_blocking()       : Show game over screen
    - display_quit()                     : Show quit screen
    - display_win_blocking()             : Show win screen
    - display_high_scores()              : Show high scores table
    - display_new_high_score()           : Show new high score message
    - display_menu()                     : Show main menu
    - get_menu_input()                   : Read menu input

controller.py:
    - game_loop()                        : Main game loop
    - main_menu()                        : Menu navigation
    - main()                             : Program entry point


