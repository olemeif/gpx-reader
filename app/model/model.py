import logging
import gpxpy

logger = logging.getLogger(__name__)


class Model:
    def __init__(self):
        self.file_path = ""
        self.gpx = None

    def load_gpx_file(self, file_path: str):
        if file_path != self.file_path:
            try:
                with open(file_path, 'r') as gpx_file:
                    self.gpx = gpxpy.parse(gpx_file)
                self.file_path = file_path
            except Exception as e:
                logger.error(f"Error loading GPX file: {e}")
                return False
        return True

    @property
    def plot_data(self) -> dict:
        # Check if tracks exist to prevent crashes
        if not self.gpx or not self.gpx.tracks:
            return {}

        segment = self.gpx.tracks[0].segments[0]
        data = {"time": [], "lat": [], "lon": [], "elevation": [], "extensions": {}}

        # Scan for all available extension keys first
        extension_keys = set()
        for point in segment.points[:100]:  # Sample first 100 points
            for ext in point.extensions:
                for child in ext:
                    extension_keys.add(child.tag)

        for key in extension_keys:
            data["extensions"][key] = []

        for point in segment.points:
            data["time"].append(point.time)
            data["lat"].append(point.latitude)
            data["lon"].append(point.longitude)
            data["elevation"].append(point.elevation)

            # Match data to found extension keys
            point_exts = {child.tag: child.text for ext in point.extensions for child in ext}
            for key in extension_keys:
                val = float(point_exts.get(key, 0))
                data["extensions"][key].append(val)

        return data