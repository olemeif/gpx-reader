import pyqtgraph as pg

"""
This object creates a custom time axis for the plot that shows the time in hh:mm:ss format.
"""

import pyqtgraph as pg
from datetime import datetime
from PyQt6 import QtCore


class TimeAxisItem(pg.AxisItem):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def tickStrings(self, values, scale, spacing):
        """
        Create the tick strings for the time axis.

        Args:
            values (list): List of values in seconds to convert
            scale (int): Scale
            spacing (int): Spacing
        """
        # Convert numeric values to hh:mm:ss,SS format
        # Used a string formatter to get the milliseconds, no rounding
        # Rounding would need additional logic for border cases
        return [
            datetime.fromtimestamp(value).strftime("%H:%M:%S")
            + f",{int((value - int(value)) * 100):02}"
            for value in values
        ]


class TimePlotWidget(pg.PlotWidget):
    sigTimeChanged = QtCore.pyqtSignal(float)
    sigIndexChanged = QtCore.pyqtSignal(int)
    _curve: pg.PlotCurveItem | None

    def __init__(self, parent=None):
        # Create custom PlotItem with a TimeAxisItem
        time_axis = TimeAxisItem(orientation="bottom")
        self.plotItem = pg.PlotItem(axisItems={"bottom": time_axis})
        super().__init__(parent, plotItem=self.plotItem)

        self._curve = None
        self._legend_item = ""  # {curve: (sample, label)}

        # Set up the plot widget
        self.showGrid(x=True, y=True)
        self.addLegend()
        self.vLine = pg.InfiniteLine(angle=90, movable=False)
        self.plotItem.addItem(self.vLine, ignoreBounds=True)

        self.setLabel("bottom", "Time (hh:mm:ss,SS)")

        self.plotItem.scene().sigMouseMoved.connect(self.mouse_moved)

    def mouse_moved(self, pos):
        if self.plotItem.sceneBoundingRect().contains(pos):
            mousePoint = self.plotItem.vb.mapSceneToView(pos)
            x_val = mousePoint.x()
            idx = (abs(self._curve.getData()[0] - x_val)).argmin()

            self.sigIndexChanged.emit(idx)
            self.sigTimeChanged.emit(x_val)

    def update_cursor(self, x):
        self.vLine.setPos(x)

        data = self._curve.getData()
        x_data, y_data = data

        index = (abs(x_data - x)).argmin()
        y_val = y_data[index]

        if self._curve.name() is not None:
            new_text = f"{self._curve.name()}: {y_val:.2f}"

            # Remove and re-add the updated text
            self.plotItem.legend.removeItem(self._curve)
            self.plotItem.legend.addItem(self._curve, new_text)

            self._legend_item = new_text

    def plot_data(self, time: list[datetime], value: list, name: str) -> None:
        """
        Clears the plot and plots the data from the given PlotData objects.
        """

        unix = [timestamp.timestamp() for timestamp in time]
        curve = pg.PlotCurveItem(unix, value, name=name)
        self.plotItem.addItem(curve)
        self._curve = curve
        self._legend_item = name
