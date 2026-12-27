import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from core.signal_buffer import SignalBuffer

PLOT_COLORS = (
    "#1f77b4", "#d62728", "#2ca02c", "#ff7f0e",
    "#9467bd", "#8c564b", "#e377c2", "#17becf"
)

class PlotPanel(ttk.LabelFrame):
    def __init__(self, parent: tk.Misc, buffer: SignalBuffer, title: str, on_remove=None):
        super().__init__(parent, text=title)

        self.buffer = buffer
        self.on_remove = on_remove

        self.signal_vars: dict[str, tk.BooleanVar] = {}
        self.lines: dict = {}
        self.last_version = -1

        self.build_ui()

    def build_ui(self) -> None:
        header = tk.Frame(self)
        header.pack(side=tk.TOP, fill=tk.X, padx=5, pady=(5, 0))

        self.menubutton_signals = self._create_menubutton_signals(parent=header)
        self.button_remove = self._create_button_remove(parent=header)
        self.canvas = self._create_canvas()

        self.menubutton_signals.pack(side=tk.LEFT)
        self.button_remove.pack(side=tk.RIGHT)
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=5, pady=5)

    def _create_menubutton_signals(self, parent) -> tk.Menubutton:
        menubutton = tk.Menubutton(parent, text="Señales ▾", relief=tk.RAISED)
        self.menu_signals = tk.Menu(menubutton, tearoff=False)
        menubutton.configure(menu=self.menu_signals)
        return menubutton

    def _create_button_remove(self, parent) -> tk.Button:
        return tk.Button(parent, text="✖ Eliminar", command=self._remove)

    def _create_canvas(self) -> FigureCanvasTkAgg:
        self.fig = Figure(figsize=(3, 2.2), dpi=100)
        self.fig.subplots_adjust(left=0.13, right=0.97, top=0.96, bottom=0.17)

        self.ax = self.fig.add_subplot(111)
        self.ax.set_xlabel("Tiempo (s)", fontsize=8)
        self.ax.tick_params(labelsize=8)
        self.ax.grid(True, linestyle="--", linewidth=0.5)

        return FigureCanvasTkAgg(self.fig, master=self)

    def _remove(self) -> None:
        if self.on_remove:
            self.on_remove(self)

    def update_signal_list(self, signal_tree: dict[str, list[str]]) -> None:
        previous_vars = self.signal_vars
        self.signal_vars = {}

        self.menu_signals.delete(0, tk.END)
        for child in self.menu_signals.winfo_children():
            child.destroy()

        if not signal_tree:
            self.menu_signals.add_command(label="(sin DBC cargado)", state=tk.DISABLED)

        for message_name, signal_names in signal_tree.items():
            submenu = tk.Menu(self.menu_signals, tearoff=False)

            for signal_name in signal_names:
                full_name = f"{message_name}.{signal_name}"
                was_selected = full_name in previous_vars and previous_vars[full_name].get()
                var = tk.BooleanVar(value=was_selected)

                submenu.add_checkbutton(
                    label=signal_name,
                    variable=var,
                    command=self._on_selection_change
                )
                self.signal_vars[full_name] = var

            self.menu_signals.add_cascade(label=message_name, menu=submenu)

        self._on_selection_change()

    def _on_selection_change(self) -> None:
        selected = [name for name, var in self.signal_vars.items() if var.get()]

        for name in list(self.lines):
            if name not in selected:
                self.lines.pop(name).remove()

        for name in selected:
            if name not in self.lines:
                (line,) = self.ax.plot([], [], label=name, color=self._next_color(), linewidth=1.2)
                self.lines[name] = line

        self._update_legend()

        self.last_version = -1
        self.refresh()

    def _next_color(self) -> str:
        used_colors = {line.get_color() for line in self.lines.values()}
        return next((color for color in PLOT_COLORS if color not in used_colors), PLOT_COLORS[0])

    def _update_legend(self) -> None:
        if self.lines:
            self.ax.legend(handles=list(self.lines.values()), loc="upper left", fontsize=7)
        elif self.ax.get_legend():
            self.ax.get_legend().remove()

    def refresh(self) -> None:
        if self.buffer.version == self.last_version:
            return
        self.last_version = self.buffer.version

        x_min = y_min = float("inf")
        x_max = y_max = float("-inf")

        for name, line in self.lines.items():
            x_data, y_data = self.buffer.get_signal(name)
            line.set_data(x_data, y_data)

            if x_data:
                x_min = min(x_min, x_data[0])
                x_max = max(x_max, x_data[-1])
                y_min = min(y_min, min(y_data))
                y_max = max(y_max, max(y_data))

        if x_min != float("inf"):
            self._set_limits(x_min, x_max, y_min, y_max)

        self.canvas.draw_idle()

    def _set_limits(self, x_min: float, x_max: float, y_min: float, y_max: float) -> None:
        if x_max == x_min:
            x_max = x_min + 1

        margin = (y_max - y_min) * 0.1 or 1.0

        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min - margin, y_max + margin)
