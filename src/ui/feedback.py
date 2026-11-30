"""
Writer: Ayman Mohammed
"""

import tkinter as tk
from tkinter import messagebox

from ..core import ValidationError


def show_info(msg: str, title: str = "Notice"):
    """
    use src/core/messages.py info_message() function to create the msg
    """
    messagebox.showinfo(title, msg)


def show_warning(msg, title: str = "Warning"):
    """uv run ruff check


    use src/core/messages.py warning_message() function to create the msg
    """
    messagebox.showwarning(title, msg)


def show_error(msg: str, title: str = "Error"):
    """
    use src/core/messages.py warning_message() function to create the msg
    """
    messagebox.showerror(title, msg)


def run_action(action, on_success=None):
    """
     expect action is function or lambada function
     expect action is function or lambada function or None
    """
    try:
        result = action()

    except ValidationError as error:
        messagebox.showerror("Error", str(error))

    except (OSError, RuntimeError, TypeError, ValueError):
        messagebox.showerror("Error", "Unexpected error")

    else:
        if on_success:
            on_success(result)

        return result



if __name__ == "__main__":
    # to run this file : uv run python -m src.ui.feedback
    from ..core import ErrorMessage, error_message

    root = tk.Tk()
    tk.Button(
        root,
        text="Show Dialog",
        command=lambda: show_error(
            error_message(ErrorMessage.FIELD_REQUIRED, field="Phone")
        ),
    ).pack()
    root.mainloop()
