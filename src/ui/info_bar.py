import tkinter as tk
from tkinter import ttk
import time

class InfoBar(tk.Frame):
    def __init__(self, parent: tk.Misc):
        super().__init__(parent)

        self.current_baudrate = None
        self.byte_count = 0
        self.last_bps_update = time.time()

        self.build_ui()

    def build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)

        labelframe = ttk.LabelFrame(self, text="Bottom Bar Info")
        labelframe.grid(column=0, row=0, sticky=tk.EW)

        self.progressbar_busload = self._create_progressbar_busload(parent=labelframe)
        self.label_busload_value = self._create_label_busload_value(parent=labelframe)
        self.label_connection = self._create_label_connection(parent=labelframe)
        self.label_cps = self._create_label_cps(parent=labelframe)

        tk.Label(labelframe, text="Busload:").pack(side=tk.LEFT)
        self.progressbar_busload.pack(side=tk.LEFT)
        self.label_busload_value.pack(side=tk.LEFT, padx=(5, 0))

        self.label_connection.pack(side=tk.LEFT, padx=(15, 0))
        self.label_cps.pack(side=tk.LEFT, padx=(15, 0))

    def _create_progressbar_busload(self, parent) -> ttk.Progressbar:
        self.progressbar_busload_state = tk.DoubleVar(value=0.0)
        return ttk.Progressbar(
            parent,
            variable=self.progressbar_busload_state
        )

    def _create_label_busload_value(self, parent) -> tk.Label:
        self.label_busload_value_var = tk.StringVar(value="0.00%")
        return tk.Label(parent, textvariable=self.label_busload_value_var)

    def _create_label_connection(self, parent) -> tk.Label:
        self.label_connection_var = tk.StringVar(value="Puerto: - | Baudrate: -")
        return tk.Label(parent, textvariable=self.label_connection_var)

    def _create_label_cps(self, parent) -> tk.Label:
        self.label_cps_var = tk.StringVar(value="Chars/s: 0")
        return tk.Label(parent, textvariable=self.label_cps_var)

    def set_connection_info(self, port: str, baudrate: str) -> None:
        self.current_baudrate = int(baudrate)
        self.label_connection_var.set(f"Puerto: {port} | Baudrate: {baudrate}")

        self.byte_count = 0
        self.last_bps_update = time.time()
        self.progressbar_busload_state.set(0.0)
        self.label_busload_value_var.set("0.00%")
        self.label_cps_var.set("Chars/s: 0")

    def register_bytes(self, n_bytes: int) -> None:
        self.byte_count += n_bytes

        elapsed = time.time() - self.last_bps_update
        if elapsed < 1.0:
            return

        cps = self.byte_count / elapsed
        self.label_cps_var.set(f"Chars/s: {cps:.0f}")
        self._update_busload(cps)

        self.byte_count = 0
        self.last_bps_update = time.time()

    def _update_busload(self, cps: float) -> None:
        if not self.current_baudrate:
            return

        bits_per_second = cps * 10
        busload = min(100.0, bits_per_second / self.current_baudrate * 100)

        self.progressbar_busload_state.set(busload)
        self.label_busload_value_var.set(f"{busload:.2f}%")