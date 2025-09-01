""" . """
from .utils import catch_exception, get_name, is_valid_color_index
from .modulive_component import ModuliveComponent


class Scene(ModuliveComponent):
    """Scene component"""

    @catch_exception
    def __init__(self, config_clip, clips, record_slots=[]):
        super().__init__()
        self._config_clip = config_clip
        self._clips = clips
        self._record_slots = record_slots

    # Get

    def get_name(self):
        """Get main track name"""
        return get_name(self._config_clip.name)

    def get_color_index(self):
        """Get track color index"""
        if is_valid_color_index(self._config_clip.color_index):
            return self._config_clip.color_index
        for clip in self._clips + self._record_slots:
            if is_valid_color_index(clip.get_color_index()):
                return clip.get_color_index()
        return 0

    def get_is_playing(self):
        """Return true if a clip is playing"""
        for clip in self._clips + self._record_slots:
            if clip.get_is_playing():
                return True
        return False

    def get_is_triggered(self):
        """Return true if a clip is triggered"""
        for clip in self._clips + self._record_slots:
            if clip.get_is_triggered() and not clip.get_is_playing():
                return True
        return False

    def get_is_recording(self):
        """Return true if a slot is recording"""
        for record_slot in self._record_slots:
            return record_slot.is_recording()

    def get_state(self):
        """Return a dict representation of object state"""
        return {
            "name": self.get_name(),
            "color_index": self.get_color_index(),
            "is_playing": self.get_is_playing(),
            "is_triggered": self.get_is_triggered(),
            "is_recording": self.get_is_recording(),
        }

    def get_quantization(self):
        return self._config_clip.launch_quantization

    # Set
    @catch_exception
    def select(self):
        """Select all clips in scene"""
        for clip in self._clips + self._record_slots:
            clip.select()

    def deselect(self):
        """deSelect all clips in scene"""
        for clip in self._clips:
            clip.deselect()

    def stop(self):
        """Stop all clips in scene"""
        for clip in self._clips + self._record_slots:
            clip.stop()

    def clear(self):
        """Clear all record slots"""
        for record_slot in self._record_slots:
            record_slot.delete_clip()

    @catch_exception
    def disconnect(self):
        """Remove all listeners and disconnect"""
        for clip in self._clips + self._record_slots:
            clip.disconnect()
        super().disconnect()
