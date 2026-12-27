import tkinter as tk
from tkinter import filedialog
import datetime

from core.csv_logger import CSVLogger

class LoggerPanel(tk.Frame):
    def __init__(self, parent: tk.Misc, logger_core: CSVLogger, csv_headers: list[str]):
        super().__init__(parent)

        self.logger_core = logger_core
        self.csv_headers = csv_headers
        self.line_count = 0

        self.build_ui()

    def search_route(self) -> bool:
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')

        file_route = filedialog.asksaveasfilename(
            defaultextension = ".csv",
            initialfile = f"LOG_{timestamp}.csv",
            filetypes = [
                ("CSV files", "*.csv"),
                ("Text files", "*.txt"),
                ("All files", "*.*")
            ],
            confirmoverwrite=False
        )

        if not file_route:
            return False

        if self.logger_core.create_log_file(file_route, self.csv_headers):
            return True

    def build_ui(self):
        self.checkbutton_write = self._create_checkbutton_write()
        self.label_linecount = self._create_label_linecount()
        self.route_button = self._create_route_button()
        self.log_unkown_button = self._create_log_unknown_checkbutton()

        self.route_button.pack(side=tk.LEFT)
        self.checkbutton_write.pack(side=tk.LEFT, padx=(10, 0))
        self.log_unkown_button.pack(side=tk.LEFT, padx=(10, 0))
        self.label_linecount.pack(side=tk.LEFT, padx=(10, 0))

    def write_log(self, timestamp, message):
        if not self.checkbutton_write_state.get():
            return

        if not message["exists"]:
            if not self.checkbutton_log_unknown_state.get():
                return

            if self.logger_core.write_log_line(
                row_data=(timestamp, message["id"], message["name"], "-", message["length"], "-", "-")
            ):
                self._increment_linecount()
            return

        for signal in message["signals"]:
            if self.logger_core.write_log_line(
                row_data=(
                    timestamp,
                    message["id"],
                    message["name"],
                    signal["name"],
                    signal["length"],
                    signal["data"],
                    signal["unit"]
                )
            ):
                self._increment_linecount()

    def _increment_linecount(self) -> None:
        self.line_count += 1
        self.label_linecount_var.set(f"Line Count: {self.line_count}")

    def _create_checkbutton_write(self) -> tk.Checkbutton:
        self.checkbutton_write_state = tk.BooleanVar(value=False)
        return tk.Checkbutton(
            self,
            text="Escribir",
            variable=self.checkbutton_write_state,
            indicatoron=False,
        )

    def _create_label_linecount(self) -> tk.Label:
        self.label_linecount_var = tk.StringVar(value="Line Count: 0")
        return tk.Label(self, textvariable=self.label_linecount_var)

    def _create_route_button(self) -> tk.Button:
        return tk.Button(self, text="📁 Seleccionar Ruta", command=self.search_route)

    def _create_log_unknown_checkbutton(self) -> tk.Checkbutton:
        self.checkbutton_log_unknown_state = tk.BooleanVar(value=False)
        return tk.Checkbutton(
            self,
            text="Log unknown messages",
            variable=self.checkbutton_log_unknown_state,
            indicatoron=False
        )
