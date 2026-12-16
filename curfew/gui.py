"""The window: choose a delay, schedule the shutdown, or cancel it.

The window only collects a number and two button presses; every rule about what may run lives
in ``power``. Scheduling always passes through a confirmation dialog whose default button is
Cancel, so a stray Enter or a click that lands on the window by accident does not shut the
computer down. The window sets no timer of its own and can be closed once the shutdown is
scheduled.
"""

from __future__ import annotations

import tkinter as tk
from datetime import datetime, timedelta
from importlib.resources import files
from tkinter import messagebox, ttk

from . import power
from .errors import CurfewError

DEFAULT_MINUTES = 30
PADDING = 12


def main() -> int:
    root = tk.Tk()
    root.title("Curfew")
    root.resizable(False, False)
    icon = tk.PhotoImage(data=files("curfew").joinpath("assets/curfew-64.png").read_bytes())
    root.iconphoto(True, icon)

    minutes = tk.StringVar(value=str(DEFAULT_MINUTES))
    status = tk.StringVar(value="No shutdown scheduled from this window.")

    def schedule() -> None:
        try:
            delay = power.validate_minutes(minutes.get())
            if not messagebox.askokcancel(
                "Curfew",
                power.confirmation_question(delay),
                icon=messagebox.WARNING,
                default=messagebox.CANCEL,
            ):
                return
            power.schedule(delay)
        except CurfewError as error:
            status.set(f"Error: {error}")
            return
        at = datetime.now() + timedelta(minutes=delay)
        status.set(f"Shutdown scheduled for {at:%H:%M}.")

    def cancel() -> None:
        try:
            power.cancel()
        except CurfewError as error:
            status.set(f"Error: {error}")
            return
        status.set("Shutdown cancelled.")

    frame = ttk.Frame(root, padding=PADDING)
    frame.grid()
    ttk.Label(frame, text="Shut down in").grid(row=0, column=0, sticky="w")
    ttk.Spinbox(
        frame, from_=power.MIN_MINUTES, to=power.MAX_MINUTES, textvariable=minutes, width=6
    ).grid(row=0, column=1, padx=PADDING // 2)
    ttk.Label(frame, text="minutes").grid(row=0, column=2, sticky="w")
    ttk.Button(frame, text="Schedule", command=schedule).grid(
        row=1, column=0, columnspan=2, sticky="ew", pady=PADDING
    )
    ttk.Button(frame, text="Cancel shutdown", command=cancel).grid(
        row=1, column=2, sticky="ew", pady=PADDING, padx=(PADDING // 2, 0)
    )
    ttk.Label(frame, textvariable=status, wraplength=280).grid(
        row=2, column=0, columnspan=3, sticky="w"
    )

    root.eval("tk::PlaceWindow . center")
    root.mainloop()
    return 0
