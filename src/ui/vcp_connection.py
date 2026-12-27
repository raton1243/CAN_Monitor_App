import tkinter as tk
from tkinter import ttk
import time

from core.serial_com import SerialCom
from core.config import Config

class VCPConnection(tk.Frame):
    def __init__(self, parent: tk.Misc, serial_core: SerialCom, config_core: Config, on_apply=None):
        super().__init__(parent)

        self.serial_core = serial_core
        self.config_core = config_core
        self.on_apply = on_apply

        self.connection_start_time = time.time()

        self.elapsed_seconds = 0
        self.timer_job = None

        self.build_ui()
        self.update_port_list()
        self.load_initial_values()

    def update_port_list(self) -> None:
        ports = self.serial_core.get_ports()
        self.combobox_port.configure(values=ports)

    def load_initial_values(self) -> None:
        self.combobox_baudrate.set(str(self.config_core.DEFAULT_BAUDRATE))

        auto_port = self.serial_core.search_default_port(
            pid = self.config_core.DEFAULT_PID,
            vid = self.config_core.DEFAULT_VID
        )

        if auto_port:
            self.combobox_port.set(auto_port)

    def apply_port(self) -> None:
        device = self.combobox_port.get()
        baudrate_str = self.combobox_baudrate.get()

        self.serial_core.update_port(device, int(baudrate_str))
        self.checkbutton_open_state.set(False)

        self.connection_start_time = time.time()
        self._stop_timer()
        self.elapsed_seconds = 0
        self._update_timer_label()

        if self.on_apply:
            self.on_apply(device, baudrate_str)

    def get_elapsed_time(self) -> float:
        return time.time() - self.connection_start_time

    def build_ui(self) -> None:
        self.button_search = self._create_button_search()
        self.combobox_port = self._create_combobox_port()
        self.combobox_baudrate = self._create_combobox_baudrate()
        self.button_apply = self._create_button_apply()
        self.checkbutton_open = self._create_checkbutton_open()
        self.label_timer = self._create_label_timer()

        self.button_search.pack(side=tk.LEFT)

        tk.Label(self, text="Puerto:").pack(side=tk.LEFT, padx=(10, 0))
        self.combobox_port.pack(side=tk.LEFT, padx=(10, 0))

        tk.Label(self, text="Baudrate:").pack(side=tk.LEFT, padx=(10, 0))
        self.combobox_baudrate.pack(side=tk.LEFT, padx=(10, 0))

        self.button_apply.pack(side=tk.LEFT, padx=(10, 0))
        self.checkbutton_open.pack(side=tk.LEFT, padx=(10, 0))
        self.label_timer.pack(side=tk.LEFT, padx=(10, 0))

    def _create_button_search(self) -> tk.Button:
        return tk.Button(self, text="Actualizar", command=self.update_port_list)

    def _create_combobox_port(self) -> ttk.Combobox:
        return ttk.Combobox(self, state="readonly")

    def _create_combobox_baudrate(self) -> ttk.Combobox:
        return ttk.Combobox(self, values=self.config_core.BAUDRATE_LIST, width=10)

    def _create_button_apply(self) -> tk.Button:
        return tk.Button(self, text="Aplicar", command=self.apply_port)

    def _create_checkbutton_open(self) -> tk.Checkbutton:
        self.checkbutton_open_state = tk.BooleanVar(value=False)
        return tk.Checkbutton(
            self,
            text="Abrir",
            variable=self.checkbutton_open_state,
            indicatoron=False,
            command=self._checkbutton_open_close_port
        )

    def _create_label_timer(self) -> tk.Label:
        return tk.Label(self, text="0:00")

    def _checkbutton_open_close_port(self) -> None:
        if self.checkbutton_open_state.get():
            if self.serial_core.open_serial():
                self._start_timer()
            else:
                self.checkbutton_open_state.set(False)
        else:
            self.serial_core.close_serial()
            self._stop_timer()

    def _start_timer(self) -> None:
        self._timer_tick()

    def _timer_tick(self) -> None:
        self.elapsed_seconds += 1
        self._update_timer_label()
        self.timer_job = self.after(1000, self._timer_tick)

    def _stop_timer(self) -> None:
        if self.timer_job:
            self.after_cancel(self.timer_job)
            self.timer_job = None

    def _update_timer_label(self) -> None:
        minutes, seconds = divmod(self.elapsed_seconds, 60)
        self.label_timer.config(text=f"{minutes}:{seconds:02d}")
