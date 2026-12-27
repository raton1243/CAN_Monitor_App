import tkinter as tk
from tkinter import ttk

import threading
import time
import struct

from core.config import Config
from core.serial_com import SerialCom
from core.csv_logger import CSVLogger
from core.dbc_tool import DBCTool

from ui.vcp_connection import VCPConnection
from ui.logger_panel import LoggerPanel
from ui.dbc_panel import DbcPanel
from ui.data_view import DataView
from ui.info_bar import InfoBar
from ui.plot_view import PlotView

def _format_elapsed(seconds: float) -> str:
    minutes, secs = divmod(seconds, 60)
    return f"{int(minutes):02d}:{secs:06.3f}"


class BancadaViewerApp:
    def __init__(self, root: tk.Tk):
        self.config = Config()
        self.logger = CSVLogger()
        self.dbctool = DBCTool()
        self.serial = SerialCom()

        self.ui_init(root=root)
        self.logic_loop = True

        self.logic_thread = threading.Thread(target=self.logic, daemon=True)
        self.logic_thread.start()

    def ui_init(self, root: tk.Tk) -> None:
        style = ttk.Style()
        style.theme_use("winnative")

        self.root = root
        self.root.title("Bancada Viewer")
        self.root.geometry("650x600")
        self.root.minsize(650, 600)

        root.grid_columnconfigure(0, weight=1)
        root.grid_rowconfigure(0, weight=1)

        self.info_bar = InfoBar(parent=root)
        self.info_bar.grid(row=1, column=0, sticky=tk.NSEW, padx=10, pady=10)

        notebook = ttk.Notebook(root)
        notebook.grid(row=0, column=0, sticky=tk.NSEW)

        tab1 = ttk.Frame(notebook)
        tab2 = ttk.Frame(notebook)
        tab3 = ttk.Frame(notebook)

        notebook.add(tab1, text="Main")
        notebook.add(tab2, text="Treeviews")
        notebook.add(tab3, text="Graphs")

        tab1.grid_columnconfigure(0, weight=1)
        tab2.grid_columnconfigure(0, weight=1)
        tab3.grid_columnconfigure(0, weight=1)

        # TAB3
        self.plot_ui = PlotView(parent=tab3, dbc_core=self.dbctool, config_core=self.config)
        self.plot_ui.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))

        # TAB1
        VCP_connection_labelframe = ttk.LabelFrame(tab1, text="VCP Connection")
        VCP_connection_labelframe.grid(column=0, row=0, sticky=tk.EW, padx=10, pady=10)

        self.VCP_ui = VCPConnection(
            parent=VCP_connection_labelframe,
            serial_core=self.serial,
            config_core=self.config,
            on_apply=self.on_port_applied
        )
        self.VCP_ui.pack(side=tk.LEFT, padx=10, pady=(5, 10))

        dbc_labelframe = ttk.LabelFrame(tab1, text=".dbc Selector & Info Display")
        dbc_labelframe.grid(column=0, row=1, sticky=tk.EW, padx=10, pady=10)

        dbc_ui = DbcPanel(
            parent=dbc_labelframe,
            dbc_core=self.dbctool,
            on_dbc_loaded=self.on_dbc_loaded
        )
        dbc_ui.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=(5, 10))

        logger_labelframe = ttk.LabelFrame(tab1, text="Logger")
        logger_labelframe.grid(column=0, row=2, sticky=tk.EW, padx=10, pady=10)

        self.logger_ui = LoggerPanel(
            parent=logger_labelframe,
            logger_core=self.logger,
            csv_headers=["TIME", "ID", "NAME", "SIGNAL_NAME", "LENGTH", "DATA", "UNIT"]
        )
        self.logger_ui.pack(side=tk.LEFT, padx=10, pady=(5, 10))

        # TAB2
        self.data_view_ui = DataView(parent=tab2, config_core=self.config)
        self.data_view_ui.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=(0, 5))

        self.root.protocol("WM_DELETE_WINDOW", self.close_ui)

    def on_port_applied(self, port: str, baudrate: str) -> None:
        self.info_bar.set_connection_info(port, baudrate)
        self.plot_ui.reset_time()

    def on_dbc_loaded(self) -> None:
        self.data_view_ui.clear_all()
        self.plot_ui.update_signals()

    def close_ui(self) -> None:
        self.logic_loop = False
        self.serial.close_serial()
        self.root.destroy()

    def logic(self) -> None:
        while self.logic_loop:
            raw_data = self.serial.read_serial(bytes_to_read=12)

            if not raw_data:
                time.sleep(self.config.LOOP_S)
                continue

            self.info_bar.register_bytes(len(raw_data))

            id = struct.unpack("<I", raw_data[:4])[0]
            message = self.dbctool.decode_message(id, raw_data[4:])

            elapsed = self.VCP_ui.get_elapsed_time()
            timestamp = _format_elapsed(elapsed)

            self.logger_ui.write_log(timestamp=timestamp, message=message)
            self.data_view_ui.write_static_treeview(timestamp=timestamp, message=message)
            self.data_view_ui.write_dynamic_treeview(timestamp=timestamp, message=message)
            self.plot_ui.add_data(elapsed_time=elapsed, message=message)

            time.sleep(self.config.LOOP_S)
