import model
import view

def game_loop(state=None):
    """
    Main game loop for 2048. Create a new game state, add two initial tiles,
    and repeatedly get player input to play moves until the game is over. Then quits and display the player score.
    
    Args:
        state (dict): Optional existing state to continue

    Returns:
        dict: Final game state
    """
    if state is None:
        # Create initial game state
        state = model.create_game_state()

        # Add two initial tiles
        model.add_random_tile(state)
        model.add_random_tile(state)
        # Delete any existing save when starting new game
        model.delete_save()

    # Create console for display
    console = view.create_console()
    message = None  # Will store the final message to show
    win_shown = False  # Show win message only once

    # Main loop
    while True:
        # Display current state
        view.display_state(console, state, message)
        message = None  # Clear message after displaying
        
        # Win screen (only once)
        if state.get("won", False) and not win_shown:
            win_shown = True
            view.display_win_blocking(console, state)
   
        # Check for game over
        if state.get("game_over", False):
            # Check for high score
            position = model.add_high_score(state)
            if position > 0:
                view.display_new_high_score(console, state, position)
            else:
                view.display_game_over_blocking(console, state)
            break
        
        # Get player input
        action = view.get_player_input()
        
        if action is None:
            continue

        # Handle quit
        if action == "quit":
            model.save_game(state)  # Autosave on quit
            view.display_quit(console, state)
            view.wait_any_key()
            break

        # Handle undo
        if action == "undo":
            if model.undo_move(state):
                message = "Move undone!"
            else:
                message = "Nothing to undo"
            continue

        # Handle save
        if action == "save":
            if model.save_game(state):
                message = "Game saved!"
            else:
                message = "Save failed!"
            continue

        # Handle new game
        if action == 'new':
            model.delete_save()
            return game_loop(None)  # Start fresh

        # Handle high scores
        if action == "highscores":
            scores = model.load_high_scores()
            view.display_high_scores(console, scores)
            continue

        # Handle movement
        if action in ["up", "down", "left", "right"]:
            changed = model.play_move_with_undo(state, action)
            if not changed:
                message = "No change."
            continue

    return state


def main_menu():
    """
    Display main menu and handle menu navigation.
    """
    console = view.create_console()

    while True:
        has_save = model.has_save_file()
        view.display_menu(console, has_save)

        choice = view.get_menu_input()
        if choice is None:
            continue

        if choice == "1":
            # New game
            model.delete_save() # Clear any existing save
            game_loop(None)

        elif choice == "2":
            # Continue saved game
            if has_save:
                state = model.load_game()
                if state is None:
                    # corrupted save -> start new game
                    model.delete_save() 
                    game_loop(None)
                else:
                    game_loop(state)

        elif choice == "3":
            # View high scores
            scores = model.load_high_scores()
            view.display_high_scores(console, scores)

        elif choice == "quit":
            console.clear()
            console.print("Bye!", style="bold yellow")
            break


def main():
    main_menu()

if __name__ == "__main__":
    main()

    

