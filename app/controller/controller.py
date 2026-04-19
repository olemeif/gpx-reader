from app.model.model import Model
from app.view.view import View

class Controller(object):
    def __init__(self, model: Model, view: View):
        self.model = model
        self.view = view

        self.connect_signals()

    def load_gpx_file(self):
        if self.model.load_gpx_file(self.view.new_file_path):
            self.view.plot_gpx_data(self.model.plot_data)

    def connect_signals(self):
        self.view.load_file_action.triggered.connect(self.load_gpx_file)
