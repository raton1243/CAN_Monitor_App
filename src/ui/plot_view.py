import tkinter as tk
import math

from core.config import Config
from core.dbc_tool import DBCTool
from core.signal_buffer import SignalBuffer
from ui.plot_panel import PlotPanel

MAX_GRAPHS = 4
GRAPH_COLUMNS = 2

class PlotView(tk.Frame):
    def __init__(self, parent: tk.Misc, dbc_core: DBCTool, config_core: Config):
        super().__init__(parent)

        self.dbc_core = dbc_core
        self.refresh_ms = config_core.PLOT_REFRESH_MS
        self.buffer = SignalBuffer(max_points=config_core.PLOT_POINTS)

        self.graphs: list[PlotPanel] = []
        self.graph_counter = 0

        self.build_ui()
        self.add_graph()
        self._refresh()

    def build_ui(self) -> None:
        self.button_add_graph = self._create_button_add_graph()
        self.button_add_graph.pack(side=tk.TOP, anchor=tk.W)

        self.graphs_frame = tk.Frame(self)
        self.graphs_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=(10, 0))

    def _create_button_add_graph(self) -> tk.Button:
        return tk.Button(self, text="➕ Nuevo gráfico", command=self.add_graph)

    def add_graph(self) -> None:
        if len(self.graphs) >= MAX_GRAPHS:
            return

        self.graph_counter += 1
        graph = PlotPanel(
            parent=self.graphs_frame,
            buffer=self.buffer,
            title=f"Gráfico {self.graph_counter}",
            on_remove=self.remove_graph
        )
        graph.update_signal_list(self.dbc_core.get_signal_tree())

        self.graphs.append(graph)
        self._update_layout()

    def remove_graph(self, graph: PlotPanel) -> None:
        self.graphs.remove(graph)
        graph.destroy()
        self._update_layout()

    def _update_layout(self) -> None:
        columns = 1 if len(self.graphs) == 1 else GRAPH_COLUMNS
        rows = math.ceil(len(self.graphs) / columns)

        for index, graph in enumerate(self.graphs):
            graph.grid(row=index // columns, column=index % columns, sticky=tk.NSEW, padx=5, pady=5)

        for row in range(MAX_GRAPHS):
            self.graphs_frame.grid_rowconfigure(row, weight=1 if row < rows else 0)

        for column in range(GRAPH_COLUMNS):
            self.graphs_frame.grid_columnconfigure(column, weight=1 if column < columns else 0)

        state = tk.DISABLED if len(self.graphs) >= MAX_GRAPHS else tk.NORMAL
        self.button_add_graph.config(state=state)

    def update_signals(self) -> None:
        signal_tree = self.dbc_core.get_signal_tree()
        for graph in self.graphs:
            graph.update_signal_list(signal_tree)

    def reset_time(self) -> None:
        self.buffer.clear()

    def add_data(self, elapsed_time: float, message: dict) -> None:
        self.buffer.add_message(elapsed_time, message)

    def _refresh(self) -> None:
        if self.winfo_viewable():
            for graph in self.graphs:
                graph.refresh()

        self.after(self.refresh_ms, self._refresh)
