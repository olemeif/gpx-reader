import logging
import sys
from PyQt6.QtWidgets import QApplication
import os

from app.model.model import Model
from app.view.view import View
from app.controller.controller import Controller

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    # Create the application
    os.environ["QT_QUICK_CONTROLS_STYLE"] = "Material"
    os.environ["QT_QUICK_CONTROLS_MATERIAL_THEME"] = "Dark"
    app = QApplication(sys.argv)

    # Create instances of the model, view and controller
    model = Model()
    view = View()
    controller = Controller(model, view)

    # Show the main window
    view.showMaximized()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
