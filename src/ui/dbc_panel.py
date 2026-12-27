import tkinter as tk
from tkinter import ttk
from tkinter import filedialog

from core.dbc_tool import DBCTool

class DbcPanel(tk.Frame):
    def __init__(self, parent: tk.Misc, dbc_core: DBCTool, on_dbc_loaded=None):
        super().__init__(parent)

        self.dbc_core = dbc_core
        self.on_dbc_loaded = on_dbc_loaded

        self.build_ui()

    def search_route(self) -> bool:
        file_route = filedialog.askopenfilename(
            defaultextension = ".dbc",
            filetypes = [
                ("DBC files", "*.dbc"),
                ("All files", "*.*")
            ]
        )

        if not file_route:
            return False

        dbc_info = self.dbc_core.get_dbc_info(file_route)
        self.load_dbc_to_treeview(dbc_info)

        if self.on_dbc_loaded:
            self.on_dbc_loaded()

        return True

    def load_dbc_to_treeview(self, data):
        self.treeview.delete(*self.treeview.get_children())

        for msg, signals in data.items():
            parent = self.treeview.insert("", tk.END, values=msg[1:], text=msg[0])
            signals_length = len(signals)
            counter = 0
            for signal in signals:
                counter += 1
                connector = "└─> " if counter == signals_length else "├─> "
                self.treeview.insert(parent, tk.END, values=signal[1:], text=connector + signal[0], tags="child")

    def build_ui(self):
        self.route_button = self._create_route_button()
        self.treeview = self._create_treeview()

        self.route_button.pack(side=tk.TOP)
        self.treeview.pack(side=tk.BOTTOM, pady=(10, 0), fill=tk.BOTH, expand=True)

    def _create_route_button(self) -> tk.Button:
        return tk.Button(self, text="📁 Seleccionar DBC", command=self.search_route)

    def _create_treeview(self) -> ttk.Treeview:
        columns = ("Name", "ID/Unit", "Length B/b", "Minimum", "Maximum", "Scale", "Offset")
        tree = ttk.Treeview(self, columns=columns[1:], show="tree headings")

        tree.heading("#0", text=columns[0])
        tree.column("#0", width=70, minwidth=70, anchor=tk.W, stretch=True)

        for col in columns[1:]:
            tree.heading(col, text=col)
            tree.column(col, width=70, minwidth=70, anchor=tk.W, stretch=True)

        tree.tag_configure("child", background="gray90")
        return tree
