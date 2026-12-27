import tkinter as tk
from tkinter import ttk

from core.config import Config

TAG_COLORS = {
    "parent": "gray95",
    "child": "gray85",
    "unknown": "PaleVioletRed1",
}


class DataView(tk.Frame):
    def __init__(self, parent: tk.Misc, config_core: Config):
        super().__init__(parent)

        self.parent = parent
        self.max_dynamic_rows = config_core.MAX_LOG_LINES

        self.existing_iids = set()
        self.existing_ids = set()
        self.signal_stats = {}

        self.build_ui()

    def build_ui(self):
        self.checkbutton_unknown = self._create_checkbutton_unknown(parent=self.parent)
        self.checkbutton_unknown.pack(side=tk.BOTTOM, anchor=tk.W, padx=10, pady=(0, 10))

        notebook = ttk.Notebook(self.parent)
        notebook.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=10)

        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)

        notebook.add(tab1, text="Static")
        notebook.add(tab2, text="Dynamic")

        tab1.grid_columnconfigure(0, weight=1)
        tab2.grid_columnconfigure(0, weight=1)

        tab1.grid_rowconfigure(0, weight=1)
        tab2.grid_rowconfigure(0, weight=1)

        static_columns = ("TIME/signal_name", "ID/length", "NAME/last", "lowerst", "highest", "average", "unit")
        dynamic_columns = ("TIME/signal_name", "ID/length", "NAME/data", "unit")

        self.static_treeview = self._build_treeview(parent=tab1, columns=static_columns)
        self.dynamic_treeview = self._build_treeview(parent=tab2, columns=dynamic_columns)

        self.static_treeview.pack(side=tk.LEFT, pady=10, fill=tk.BOTH, expand=True)
        self.dynamic_treeview.pack(side=tk.LEFT, pady=10, fill=tk.BOTH, expand=True)

    def _create_checkbutton_unknown(self, parent) -> tk.Checkbutton:
        self.show_unknown_state = tk.BooleanVar(value=False)
        return tk.Checkbutton(
            parent,
            text="Mostrar mensajes desconocidos",
            variable=self.show_unknown_state,
            indicatoron=False
        )

    def _build_treeview(self, parent, columns: tuple[str, ...]) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=columns[1:], show="tree headings")

        tree.heading("#0", text=columns[0])
        tree.column("#0", width=70, minwidth=70, anchor=tk.W, stretch=True)

        for col in columns[1:]:
            tree.heading(col, text=col)
            tree.column(col, width=70, minwidth=70, anchor=tk.W, stretch=True)

        for tag, color in TAG_COLORS.items():
            tree.tag_configure(tag, background=color)

        return tree

    def clear_all(self) -> None:
        self.static_treeview.delete(*self.static_treeview.get_children())
        self.dynamic_treeview.delete(*self.dynamic_treeview.get_children())

        self.existing_ids.clear()
        self.existing_iids.clear()
        self.signal_stats.clear()

    def write_dynamic_treeview(self, timestamp, message):
        if not message["exists"] and not self.show_unknown_state.get():
            return

        tag = "unknown" if not message["exists"] else "parent"

        parent_id = self.dynamic_treeview.insert(
            "",
            tk.END,
            text=timestamp,
            values=(
                message["id"],
                message["name"]
            ),
            open=True,
            tags=tag
        )
        for signal in message["signals"] or []:
            self.dynamic_treeview.insert(
                parent_id,
                tk.END,
                text=signal["name"],
                values=(
                    signal["length"],
                    signal["data"],
                    signal["unit"]
                ),
                tags="child"
            )
        self.dynamic_treeview.yview_moveto(1.0)

        top_level_rows = self.dynamic_treeview.get_children()
        if len(top_level_rows) > self.max_dynamic_rows:
            self.dynamic_treeview.delete(top_level_rows[0])

    def write_static_treeview(self, timestamp, message):
        if not message["exists"] and not self.show_unknown_state.get():
            return

        tree = self.static_treeview
        tag = "unknown" if not message["exists"] else "parent"

        if message["id"] in self.existing_ids:
            tree.item(
                message["id"],
                text=timestamp,
                values=(
                    message["id"],
                    message["name"]
                ),
                tags=tag
            )
        else:
            tree.insert(
                "",
                tk.END,
                iid=message["id"],
                text=timestamp,
                values=(
                    message["id"],
                    message["name"]
                ),
                open=True,
                tags=tag
            )
            self.existing_ids.add(message["id"])

        for signal in message["signals"] or []:
            child_iid = f"{signal['name']}_{message['id']}"
            lowest, highest, average = self._update_signal_stats(child_iid, signal["data"])

            values = (
                signal["length"],
                signal["data"],
                lowest,
                highest,
                average,
                signal["unit"]
            )

            if child_iid in self.existing_iids:
                tree.item(child_iid, values=values)
            else:
                tree.insert(
                    message["id"],
                    tk.END,
                    iid=child_iid,
                    text=signal["name"],
                    values=values,
                    tags="child"
                )
                self.existing_iids.add(child_iid)

    def _update_signal_stats(self, child_iid: str, value):
        if not isinstance(value, (int, float)):
            return "-", "-", "-"

        stats = self.signal_stats.get(child_iid)
        if stats is None:
            stats = {"lowest": value, "highest": value, "average": value, "counter": 0}
            self.signal_stats[child_iid] = stats

        stats["counter"] += 1
        stats["lowest"] = min(stats["lowest"], value)
        stats["highest"] = max(stats["highest"], value)
        stats["average"] += (value - stats["average"]) / stats["counter"]

        return round(stats["lowest"], 3), round(stats["highest"], 3), round(stats["average"], 3)
