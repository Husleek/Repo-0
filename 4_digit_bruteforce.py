"""
This is a simple bruteforce tool that opens a 4 digit numerical stings of numbers
Install requirements first:
    pip install pywinauto

Then run this python file 
"""

import time
from pywinauto import Application
from pywinauto.findwindows import ElementNotFoundError

# ======================= CONFIG =======================

WINDOW_TITLE_SUBSTRING = "PUT_PART_OF_THE_WINDOW_TITLE_HERE"

TEXTBOX_AUTO_ID = None          
TEXTBOX_CLASS_NAME = "Edit"     


BUTTON_TITLE = "OK"             # e.g. "Submit", "Login", "Enter" - or None probably

# needs time to process each attempt, or the window becomes unstable??? yeahhh?
DELAY_BETWEEN_GUESSES = 0.15

# ================================= Window Area ==================================== 


def get_window():
    app = Application(backend="uia").connect(title_re=f".*{WINDOW_TITLE_SUBSTRING}.*")
    return app.top_window()


def get_textbox(win):
    if TEXTBOX_AUTO_ID:
        return win.child_window(auto_id=TEXTBOX_AUTO_ID, control_type="Edit")
    return win.child_window(class_name=TEXTBOX_CLASS_NAME, control_type="Edit")


def try_guess(win, guess):
    box = get_textbox(win)
    box.set_edit_text("")          
    box.type_keys(guess, with_spaces=True)

    if BUTTON_TITLE:
        win.child_window(title=BUTTON_TITLE, control_type="Button").click_input()
    else:
        box.type_keys("{ENTER}")


def window_still_open():
    """
    Used as a crude success signal: if the target window disappears
    (e.g. it closes or a new 'success' window replaces it) after a
    guess, we treat that as a hit and stop.
    """
    try:
        get_window()
        return True
    except ElementNotFoundError:
        return False


def main():
    print("Connecting to window...")
    win = get_window()
    print(f"Connected to: '{win.window_text()}'")

    for n in range(1, 10000):
        guess = f"{n:04d}"
        try:
            try_guess(win, guess)
        except ElementNotFoundError:
            print(f"\nWindow/control disappeared right after guessing {guess}.")
            print("This likely means it was correct! Stopping.")
            return
        except Exception as e:
            print(f"Error on guess {guess}: {e}")
            continue

        if n % 50 == 0:
            print(f"Tried {guess} ({n}/9999)...")

        time.sleep(DELAY_BETWEEN_GUESSES)

        if not window_still_open():
            print(f"\nWindow closed/changed after guessing {guess} — likely the answer!")
            return

    print("Went through 0001-9999 without a clear success signal.")
    print("Check CONFIG - the success detection may need adjusting for this app.")


if __name__ == "__main__":
    main()
