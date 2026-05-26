"""Point d'entrée pour python3 -m breakthrough."""

import sys

try:
    import tkinter as tk
    HAS_TKINTER = True
except ImportError:
    HAS_TKINTER = False

from .interface.cli import jouer_cli, menu_cli

if "--cli" in sys.argv:
    menu_cli()
elif "--play" in sys.argv:
    jouer_cli()
elif "--test" in sys.argv:
    import subprocess
    subprocess.run([sys.executable, "test_breakthrough.py"])
elif HAS_TKINTER:
    from .interface.gui import BreakthroughGUI
    root = tk.Tk()
    gui  = BreakthroughGUI(root)
    root.mainloop()
else:
    menu_cli()
