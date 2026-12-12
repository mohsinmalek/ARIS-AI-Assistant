import tkinter as tk
from config.logging_config import setup_logging
from storage.database import init_db
from ui.main_window import MainWindow

def main():
    setup_logging()
    init_db()
    root = tk.Tk()
    app = MainWindow(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()

if __name__ == "__main__":
    main()
