import tkinter as tk
from catalogue_module import Storage

FONT = ("Helvetica", 12)
TITLE_FONT = ("Helvetica", 16, "bold")

class UI:
    def __init__(self):
        self._storage = Storage()
        self._catalogue = self._storage.load()
        self._root = tk.Tk()
        self._root.title("Catalogue manager")
        self._build_menu()

    def _build_menu(self):
        title = tk.Label(self._root, text="Main menu", font=TITLE_FONT)
        title.pack(padx=60, pady=20)
        self._menu_button("Search product", self._open_search)
        self._menu_button("Manage catalogue", self._open_catalogue)
        self._menu_button("Import Excel list", self._open_import)
        self._menu_button("Export price list", self._open_export)
        exit_button = tk.Button(self._root, text="Exit", font=FONT, width=20, command=self._root.destroy)
        exit_button.pack(pady=20)

    def _menu_button(self, text, command):
        button = tk.Button(self._root, text=text, font=FONT, width=20, command=command)
        button.pack(pady=5)

    def _new_window(self, title):
        window = tk.Toplevel(self._root)
        window.title(title)
        window.grab_set()
        return window

    def _return_to_menu(self, window):
        self._root.wait_window(window)
        self._storage.save(self._catalogue)

    def _open_search(self):
        window = self._new_window("Search product")
        tk.Label(window, text="Search screen (step 4)", font=FONT).pack(padx=40, pady=40)
        self._return_to_menu(window)

    def _open_catalogue(self):
        window = self._new_window("Manage catalogue")
        tk.Label(window, text="Catalogue browser (step 3)", font=FONT).pack(padx=40, pady=40)
        self._return_to_menu(window)

    def _open_import(self):
        window = self._new_window("Import Excel list")
        tk.Label(window, text="Import screen (step 6)", font=FONT).pack(padx=40, pady=40)
        self._return_to_menu(window)

    def _open_export(self):
        window = self._new_window("Export price list")
        tk.Label(window, text="Export screen (step 5)", font=FONT).pack(padx=40, pady=40)
        self._return_to_menu(window)

    def mainloop(self):
        self._root.mainloop()