import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageOps, ImageTk
from catalogue_module import Storage, Product
from search_module import SearchModule
from pricing_module import number_text
from export_module import ExportModule
from import_module import ImportModule

FONT = ("Helvetica", 12)
TITLE_FONT = ("Helvetica", 16, "bold")
PHOTO_SIZE = 140
THUMB_SIZE = 40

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
        SearchScreen(window, self._catalogue)
        self._return_to_menu(window)

    def _open_catalogue(self):
        window = self._new_window("Manage catalogue")
        CatalogueBrowser(window, self._catalogue)
        self._return_to_menu(window)

    def _open_import(self):
        window = self._new_window("Import Excel list")
        ImportScreen(window, self._catalogue)
        self._return_to_menu(window)

    def _open_export(self):
        window = self._new_window("Export price list")
        ExportScreen(window, self._catalogue)
        self._return_to_menu(window)

    def mainloop(self):
        self._root.mainloop()

class SearchScreen:
    def __init__(self, window, catalogue):
        self._window = window
        self._catalogue = catalogue
        self._search_module = SearchModule(catalogue)
        self._photos = []
        self._build()

    def _build(self):
        top = tk.Frame(self._window)
        top.pack(padx=10, pady=10)
        self._query_entry = tk.Entry(top, font=FONT, width=30)
        self._query_entry.pack(side="left")
        self._query_entry.bind("<Return>", self._on_enter)
        tk.Button(top, text="Search", font=FONT, command=self._search).pack(side="left", padx=10)
        self._message_label = tk.Label(self._window, text="", font=FONT, fg="red")
        self._message_label.pack(anchor="w", padx=10)
        self._results_frame = tk.Frame(self._window)
        self._results_frame.pack(fill="x", padx=10)
        hint = tk.Label(self._window, text="Click a result to open the product view", font=FONT)
        hint.pack(anchor="w", padx=10, pady=5)
        tk.Button(self._window, text="Back to menu", font=FONT, command=self._window.destroy).pack(pady=10)
        self._query_entry.focus_set()

    def _on_enter(self, event):
        self._search()

    def _search(self):
        for widget in self._results_frame.winfo_children():
            widget.destroy()
        self._photos = []
        self._message_label.config(text="")
        query = self._query_entry.get().strip()
        if query == "":
            self._message_label.config(text="Type a product name")
            return
        matches = self._search_module.search(query)
        if not matches:
            self._message_label.config(text="No matches found")
            return
        tk.Label(self._results_frame, text="Pw", font=FONT).grid(row=0, column=2)
        tk.Label(self._results_frame, text="Pr", font=FONT).grid(row=0, column=3)
        row = 1
        for match in matches:
            self._show_result(match[0], row)
            row = row + 1

    def _show_result(self, product, row):
        photo = self._thumbnail(product.photo_path())
        if photo is None:
            photo_label = tk.Label(self._results_frame, text="no photo", font=FONT)
        else:
            photo_label = tk.Label(self._results_frame, image=photo)
            self._photos.append(photo)
        name_label = tk.Label(self._results_frame, text=product.name(), font=FONT, width=30, anchor="w")
        pw_label = tk.Label(self._results_frame, text=number_text(product.wholesale()), font=FONT, width=8)
        pr_label = tk.Label(self._results_frame, text=number_text(product.retail()), font=FONT, width=8)
        labels = [photo_label, name_label, pw_label, pr_label]
        column = 0
        for label in labels:
            label.grid(row=row, column=column, padx=5, pady=3)
            label.config(cursor="hand2")
            label.bind("<Button-1>", lambda event: self._open_product(product))
            column = column + 1

    def _thumbnail(self, path):
        if not path:
            return None
        try:
            image = Image.open(path)
        except OSError:
            return None
        image = ImageOps.exif_transpose(image)
        image.thumbnail((THUMB_SIZE, THUMB_SIZE))
        photo = ImageTk.PhotoImage(image)
        return photo

    def _open_product(self, product):
        form = ProductForm(self._window, self._catalogue, product)
        form.show()
        self._search()


class ExportScreen:
    def __init__(self, window, catalogue):
        self._window = window
        self._catalogue = catalogue
        self._export_module = ExportModule(catalogue)
        self._build()

    def _build(self):
        top = tk.Frame(self._window)
        top.pack(padx=10, pady=10)
        tk.Label(top, text="Category", font=FONT).pack(side="left")
        self._category_box = ttk.Combobox(top, values=self._categories(), state="readonly", font=FONT, width=20)
        self._category_box.pack(side="left", padx=10)
        tk.Button(top, text="Export", font=FONT, command=self._export).pack(side="left")
        hint = tk.Label(self._window, text="Writes a PDF with name, wholesale and retail", font=FONT)
        hint.pack(anchor="w", padx=10)
        self._message_label = tk.Label(self._window, text="", font=FONT, fg="red")
        self._message_label.pack(anchor="w", padx=10)
        self._result_label = tk.Label(self._window, text="", font=FONT, justify="left")
        self._result_label.pack(anchor="w", padx=10, pady=10)
        tk.Button(self._window, text="Back to menu", font=FONT, command=self._window.destroy).pack(pady=10)

    def _categories(self):
        categories = []
        for product in self._catalogue.products():
            category = product.category()
            if category != "" and category not in categories:
                categories.append(category)
        categories.sort()
        return categories

    def _export(self):
        self._message_label.config(text="")
        self._result_label.config(text="", bg=self._window.cget("bg"))
        category = self._category_box.get()
        if category == "":
            self._message_label.config(text="Choose a category first")
            return
        if not self._catalogue.get_category(category):
            self._message_label.config(text=f"No products in {category}")
            return
        default_name = "precios_" + category.lower().replace(" ", "_") + ".pdf"
        path = filedialog.asksaveasfilename(parent=self._window, initialfile=default_name, defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        try:
            count = self._export_module.export_pdf(category, path)
        except OSError:
            self._message_label.config(text="Could not save the PDF there")
            return
        file_name = os.path.basename(path)
        self._result_label.config(text=f"Saved: {file_name}\n{count} products - current prices", bg="#e8e8e8", fg="black")


class ImportScreen:
    def __init__(self, window, catalogue):
        self._window = window
        self._catalogue = catalogue
        self._import_module = ImportModule(catalogue)
        self._path = ""
        self._sheet = ""
        self._rows = {}
        self._build()

    def _build(self):
        file_row = tk.Frame(self._window)
        file_row.pack(anchor="w", padx=10, pady=10)
        tk.Button(file_row, text="Choose file...", font=FONT, command=self._choose_file).pack(side="left")
        self._file_label = tk.Label(file_row, text="no file chosen", font=FONT)
        self._file_label.pack(side="left", padx=10)
        sheet_row = tk.Frame(self._window)
        sheet_row.pack(anchor="w", padx=10)
        tk.Label(sheet_row, text="Sheet", font=FONT).pack(side="left")
        self._sheet_box = ttk.Combobox(sheet_row, values=[], state="readonly", font=FONT, width=15)
        self._sheet_box.pack(side="left", padx=10)
        tk.Button(sheet_row, text="Import", font=FONT, command=self._import).pack(side="left")
        self._message_label = tk.Label(self._window, text="", font=FONT, fg="red")
        self._message_label.pack(anchor="w", padx=10)
        self._summary_label = tk.Label(self._window, text="", font=FONT)
        self._summary_label.pack(anchor="w", padx=10)
        frame = tk.Frame(self._window)
        frame.pack(fill="both", expand=True, padx=10)
        self._tree = ttk.Treeview(frame, columns=("row", "name", "cost", "problem"), show="headings", height=10)
        self._column("row", "Row", 50)
        self._column("name", "Name", 260)
        self._column("cost", "Cost", 80)
        self._column("problem", "Problem", 220)
        scrollbar = tk.Scrollbar(frame, command=self._tree.yview)
        self._tree.config(yscrollcommand=scrollbar.set)
        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        buttons = tk.Frame(self._window)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Fix selected", font=FONT, command=self._fix).pack(side="left", padx=5)
        tk.Button(buttons, text="Skip selected", font=FONT, command=self._skip).pack(side="left", padx=5)
        tk.Button(buttons, text="Back to menu", font=FONT, command=self._window.destroy).pack(side="left", padx=5)

    def _column(self, key, heading, width):
        self._tree.heading(key, text=heading)
        self._tree.column(key, width=width)

    def _choose_file(self):
        path = filedialog.askopenfilename(parent=self._window, filetypes=[("Excel 97-2003", "*.xls")])
        if not path:
            return
        sheets = self._import_module.sheet_names(path)
        if not sheets:
            self._message_label.config(text="Could not open this file")
            return
        self._message_label.config(text="")
        self._path = path
        self._file_label.config(text=os.path.basename(path))
        self._sheet_box.config(values=sheets)
        self._sheet_box.set(sheets[0])

    def _import(self):
        self._message_label.config(text="")
        if self._path == "":
            self._message_label.config(text="Choose a file first")
            return
        sheet = self._sheet_box.get()
        before = len(self._catalogue.products())
        review_list = self._import_module.import_file(self._path, sheet)
        for row_id in self._tree.get_children():
            self._tree.delete(row_id)
        self._rows = {}
        self._summary_label.config(text="")
        if review_list and review_list[0][0] == 0:
            self._message_label.config(text=review_list[0][3])
            return
        self._sheet = sheet
        new_products = self._catalogue.products()[before:]
        manual = 0
        for product in new_products:
            if product.manual_retail():
                manual = manual + 1
        self._summary_label.config(text=f"{len(new_products)} rows imported - {len(review_list)} to review - {manual} manual retails")
        for entry in review_list:
            values = (entry[0], entry[1], self._cost_text(entry[2]), entry[3])
            row_id = self._tree.insert("", "end", values=values)
            self._rows[row_id] = entry

    def _cost_text(self, cost):
        if isinstance(cost, float):
            text = number_text(cost)
        else:
            text = str(cost)
        return text

    def _selected_row(self):
        selection = self._tree.selection()
        if not selection:
            self._message_label.config(text="Select a row first")
            return None
        self._message_label.config(text="")
        row_id = selection[0]
        return row_id

    def _fix(self):
        row_id = self._selected_row()
        if row_id is None:
            return
        entry = self._rows[row_id]
        name = entry[1]
        if name == "(empty)":
            name = ""
        before = len(self._catalogue.products())
        form = ProductForm(self._window, self._catalogue, None)
        form.prefill(name, self._sheet, self._cost_text(entry[2]))
        form.show()
        if len(self._catalogue.products()) > before:
            self._remove_row(row_id)

    def _skip(self):
        row_id = self._selected_row()
        if row_id is None:
            return
        self._remove_row(row_id)

    def _remove_row(self, row_id):
        self._tree.delete(row_id)
        del self._rows[row_id]


class CatalogueBrowser:
    def __init__(self, window, catalogue):
        self._window = window
        self._catalogue = catalogue
        self._rows = {}
        self._build()
        self._refresh()

    def _build(self):
        style = ttk.Style()
        style.configure("Treeview", font=FONT, rowheight=26)
        style.configure("Treeview.Heading", font=FONT)
        add_button = tk.Button(self._window, text="+ Add product", font=FONT, command=self._add)
        add_button.pack(anchor="w", padx=10, pady=10)
        frame = tk.Frame(self._window)
        frame.pack(fill="both", expand=True, padx=10)
        self._tree = ttk.Treeview(frame, columns=("name", "cost", "pw", "pr"), show="headings", height=15)
        self._column("name", "Name", 320)
        self._column("cost", "Cost", 80)
        self._column("pw", "Pw", 80)
        self._column("pr", "Pr", 80)
        scrollbar = tk.Scrollbar(frame, command=self._tree.yview)
        self._tree.config(yscrollcommand=scrollbar.set)
        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._tree.bind("<Double-1>", self._on_double_click)
        note = tk.Label(self._window, text="* manually set retail", font=FONT)
        note.pack(anchor="w", padx=10)
        self._message_label = tk.Label(self._window, text="", font=FONT, fg="red")
        self._message_label.pack(anchor="w", padx=10)
        buttons = tk.Frame(self._window)
        buttons.pack(pady=10)
        tk.Button(buttons, text="Edit", font=FONT, command=self._edit).pack(side="left", padx=5)
        tk.Button(buttons, text="Delete", font=FONT, command=self._delete).pack(side="left", padx=5)
        tk.Button(buttons, text="Back to menu", font=FONT, command=self._window.destroy).pack(side="left", padx=5)

    def _column(self, key, heading, width):
        self._tree.heading(key, text=heading)
        self._tree.column(key, width=width)

    def _refresh(self):
        for row_id in self._tree.get_children():
            self._tree.delete(row_id)
        self._rows = {}
        for product in self._catalogue.products():
            retail = number_text(product.retail())
            if product.manual_retail():
                retail = retail + "*"
            values = (product.name(), number_text(product.cost()), number_text(product.wholesale()), retail)
            row_id = self._tree.insert("", "end", values=values)
            self._rows[row_id] = product
        self._message_label.config(text="")

    def _selected(self):
        selection = self._tree.selection()
        if not selection:
            self._message_label.config(text="Select a product first")
            return None
        product = self._rows[selection[0]]
        return product

    def _add(self):
        form = ProductForm(self._window, self._catalogue, None)
        form.show()
        self._refresh()

    def _edit(self):
        product = self._selected()
        if product is None:
            return
        form = ProductForm(self._window, self._catalogue, product)
        form.show()
        self._refresh()

    def _on_double_click(self, event):
        self._edit()

    def _delete(self):
        product = self._selected()
        if product is None:
            return
        answer = messagebox.askyesno("Delete product", f"Delete {product.name()}?", parent=self._window)
        if answer:
            self._catalogue.delete(product)
            self._refresh()


class ProductForm:
    def __init__(self, parent, catalogue, product):
        self._parent = parent
        self._catalogue = catalogue
        self._product = product
        self._photo_path = None
        self._photo = None
        self._window = tk.Toplevel(parent)
        self._window.title("Product view / edit")
        self._window.grab_set()
        self._build()
        if product is not None:
            self._fill()

    def _build(self):
        self._photo_label = tk.Label(self._window, text="no photo", font=FONT, width=14, height=6, relief="groove")
        self._photo_label.grid(row=0, column=0, rowspan=4, padx=10, pady=10)
        photo_button = tk.Button(self._window, text="Choose photo...", font=FONT, command=self._choose_photo)
        photo_button.grid(row=4, column=0, padx=10)
        self._name_entry = self._entry(0, "Name")
        self._category_entry = self._entry(1, "Category")
        self._supplier_entry = self._entry(2, "Supplier")
        self._cost_entry = self._entry(3, "Supplier cost")
        tk.Label(self._window, text="Wholesale (auto)", font=FONT).grid(row=5, column=1, sticky="w", pady=(15, 0))
        self._wholesale_label = tk.Label(self._window, text="computed on save", font=FONT)
        self._wholesale_label.grid(row=5, column=2, sticky="w", pady=(15, 0))
        self._retail_entry = self._entry(6, "Retail")
        self._hint_label = tk.Label(self._window, text="Empty = formula price, a value = manual (*)", font=FONT)
        self._hint_label.grid(row=7, column=1, columnspan=2, sticky="w", padx=10)
        self._error_label = tk.Label(self._window, text="", font=FONT, fg="red")
        self._error_label.grid(row=8, column=1, columnspan=2, sticky="w", padx=10)
        save_button = tk.Button(self._window, text="Save changes", font=FONT, command=self._save)
        save_button.grid(row=9, column=1, pady=15)
        back_button = tk.Button(self._window, text="Back", font=FONT, command=self._window.destroy)
        back_button.grid(row=9, column=2, pady=15)
        self._window.bind("<Return>", self._on_enter)

    def _entry(self, row, caption):
        tk.Label(self._window, text=caption, font=FONT).grid(row=row, column=1, sticky="w", padx=10)
        entry = tk.Entry(self._window, font=FONT, width=28)
        entry.grid(row=row, column=2, padx=10, pady=4)
        return entry

    def _fill(self):
        self._name_entry.insert(0, self._product.name())
        self._category_entry.insert(0, self._product.category())
        self._supplier_entry.insert(0, self._product.supplier())
        self._cost_entry.insert(0, number_text(self._product.cost()))
        self._wholesale_label.config(text=number_text(self._product.wholesale()))
        if self._product.manual_retail():
            self._retail_entry.insert(0, number_text(self._product.retail()))
            self._hint_label.config(text="* Manual price. Empty = formula price")
        else:
            self._hint_label.config(text="Formula price now: " + number_text(self._product.retail()) + ". A value = manual (*)")
        self._photo_path = self._product.photo_path()
        if self._photo_path is not None:
            self._show_photo()

    def prefill(self, name, category, cost):
        self._name_entry.insert(0, name)
        self._category_entry.insert(0, category)
        self._cost_entry.insert(0, cost)

    def _choose_photo(self):
        path = filedialog.askopenfilename(parent=self._window, filetypes=[("Images", "*.jpg *.jpeg *.png *.gif")])
        if path == "":
            return
        self._photo_path = path
        self._show_photo()

    def _show_photo(self):
        try:
            image = Image.open(self._photo_path)
        except OSError:
            self._photo_label.config(text="photo not found", image="", width=14, height=6)
            return
        image = ImageOps.exif_transpose(image)
        image.thumbnail((PHOTO_SIZE, PHOTO_SIZE))
        self._photo = ImageTk.PhotoImage(image)
        self._photo_label.config(image=self._photo, width=PHOTO_SIZE, height=PHOTO_SIZE)

    def _on_enter(self, event):
        self._save()

    def _save(self):
        name = self._name_entry.get().strip()
        category = self._category_entry.get().strip()
        supplier = self._supplier_entry.get().strip()
        cost = self._read_number(self._cost_entry.get())
        retail_text = self._retail_entry.get().strip()
        if name == "":
            self._error_label.config(text="Name must not be empty")
            return
        if cost is None:
            self._error_label.config(text="Cost must be a positive number")
            return
        retail = None
        if retail_text != "":
            retail = self._read_number(retail_text)
            if retail is None:
                self._error_label.config(text="Retail must be a positive number or empty")
                return
        if self._product is None:
            product = Product(name, category, supplier, cost, self._photo_path, retail)
            self._catalogue.add(product)
        else:
            changes = self._changes(name, category, supplier, cost, retail)
            self._catalogue.edit(self._product, changes)
        self._window.destroy()

    def _read_number(self, text):
        try:
            value = float(text)
        except ValueError:
            return None
        if not 0 < value < float("inf"):
            return None
        return value

    def _changes(self, name, category, supplier, cost, retail):
        changes = {}
        if name != self._product.name():
            changes["name"] = name
        if category != self._product.category():
            changes["category"] = category
        if supplier != self._product.supplier():
            changes["supplier"] = supplier
        if cost != self._product.cost():
            changes["cost"] = cost
        current_retail = None
        if self._product.manual_retail():
            current_retail = self._product.retail()
        if retail != current_retail:
            changes["retail"] = retail
        if self._photo_path != self._product.photo_path():
            changes["photo_path"] = self._photo_path
        return changes

    def show(self):
        self._parent.wait_window(self._window)
        self._parent.grab_set()