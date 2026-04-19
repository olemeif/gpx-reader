import pyqtgraph_gis as pggis
from pyqtgraph_gis.utils import vectorized_wgs84_to_wm
import pyqtgraph as pg
from PyQt6.QtWidgets import QMainWindow, QFileDialog, QSplitter, QWidget, QVBoxLayout, QScrollArea
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt
from app.view.components.time_plot_widget import TimePlotWidget
import logging

logger = logging.getLogger(__name__)


class View(QMainWindow):
    def __init__(self):
        super().__init__()
        self.plots = []
        self.coords = ([], [])
        self._new_file_path = ""
        self.load_file_action = QAction("&Load File", self)
        self.init_main_view()
        self.create_menu_bar()

    def init_main_view(self):
        self.setWindowTitle("GPX-Reader")
        self.setWindowIconText("GPX-Reader")

        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Map Side
        headers = {"User-Agent": "MyMapApp/1.0 (contact: email@example.com)"}
        attr = '© <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        self.map_widget = pggis.MapWidget("https://tile.openstreetmap.org/{z}/{x}/{y}.png", headers=headers,
                                          attribution_text=attr)
        splitter.addWidget(self.map_widget)

        # Plot Side
        self.right_container = QWidget()
        self.right_container.setMinimumWidth(280)
        self.right_container.setMaximumWidth(500)

        self.right_layout = QVBoxLayout(self.right_container)

        self.scroll_area = QScrollArea()
        self.scroll_area.setMinimumWidth(300)
        self.scroll_area.setMaximumWidth(500)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.right_container)
        splitter.addWidget(self.scroll_area)

        self.setCentralWidget(splitter)

    def create_menu_bar(self):
        menu_bar = self.menuBar()

        # Create the "File" menu
        file_menu = menu_bar.addMenu("&File")  # & is used to create a shortcut key

        # Load File Button
        self.load_file_action.triggered.connect(self.upload_file)
        file_menu.addAction(self.load_file_action)

        # Create the "Exit" action
        exit_action = QAction("&Exit", self)
        exit_action.triggered.connect(self.exit_app)
        file_menu.addAction(exit_action)

    def clear_plots(self):
        # Properly remove widgets to prevent memory buildup
        for plot in self.plots:
            self.right_layout.removeWidget(plot)
            plot.deleteLater()
        self.plots.clear()
        self.coords = ([], [])

    def plot_gpx_data(self, data: dict):
        if not data: return
        self.clear_plots()

        self.coords = (data["lat"], data["lon"])
        self.map_widget.clear()
        self.map_widget.plot(self.coords[0], self.coords[1], pen=pg.mkPen('b', width=2))
        self.marker = self.map_widget.scatter([self.coords[0][0]], [self.coords[1][0]], brush="r")

        # Elevation Plot
        self.add_time_plot(data["time"], data["elevation"], "Elevation")

        # Extension Plots (Heart Rate, Cadence, etc.)
        for name, values in data["extensions"].items():
            self.add_time_plot(data["time"], values, name)

        # Synchronize all plots
        for source in self.plots:
            source.sigTimeChanged.connect(self.sync_cursors)
            source.sigIndexChanged.connect(self.update_marker)

    def add_time_plot(self, time, values, name):
        plot = TimePlotWidget()
        plot.setMinimumHeight(200)
        plot.plot_data(time, values, name)
        self.plots.append(plot)
        self.right_layout.addWidget(plot)

    def sync_cursors(self, x):
        for plot in self.plots:
            plot.update_cursor(x)

    def update_marker(self, idx):
        if 0 <= idx < len(self.coords[0]):
            x, y = vectorized_wgs84_to_wm([self.coords[0][idx]], [self.coords[1][idx]])
            self.marker.setData(x=x, y=y)

    def upload_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Select GPX", "", "GPX Files (*.gpx)")
        if path: self._new_file_path = path

    def exit_app(self):
        """
        Exit the application.
        """
        logger.info("Exit action triggered")

        self.close()
        exit()

    @property
    def new_file_path(self):
        return self._new_file_path
