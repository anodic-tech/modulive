""" . """
from modulive.scene import Scene
from .utils import catch_exception


# TODO: Come up with a better name
class DynamicClip(Scene):
    """Dynamic Clip component"""

    @catch_exception
    def __init__(self, config_clip, clips, record_slots):
        super().__init__(config_clip, clips, record_slots)

    def select(self):
        """Select all clips in dynamic clip"""
        for clip in self._clips:
            if clip._clip != self._config_clip:
                clip.select()
        for record_slot in self._record_slots:
            record_slot.select()

    def deselect(self):
        """deSelect all clips in dynamic clip"""
        for clip in self._clips:
            if clip._clip != self._config_clip:
                clip.deselect()
