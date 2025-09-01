""" . """
from functools import partial
from .utils import catch_exception, clip_slot_can_record, get_commands, get_name
from .modulive_component import ModuliveComponent
from threading import Timer


class RecordSlot(ModuliveComponent):
    """ClipWrapper component"""

    @catch_exception
    def __init__(self, slot, track, module):
        super().__init__()

        self._slot = slot
        self._track = track
        self._module = module

        self._trigger_callbacks = []
        self._add_listeners()

    def get_is_playing(self):
        """Return true if slot is playing"""
        return self._slot.is_playing

    def get_is_triggered(self):
        """Return true if slot is triggered"""
        return self._slot.is_triggered

    def has_clip(self):
        """Return true if slot has clip"""
        return self._slot.has_clip

    def is_recording(self):
        """Return true if slot is recording"""
        return self._slot.is_recording
    
    def get_color_index(self):
        """Get clip color index"""
        if self.has_clip():
            return self._slot.clip.color_index
        return 28

    def get_track(self):
        """."""
        return self._track

    def _commands(self):
        """."""
        return get_commands(self._clip.name)

    @catch_exception
    def select(self):
        """Fires clip"""
        self._slot.fire()

    @catch_exception
    def stop(self):
        """Stop clip"""
        self._slot.stop()

    @catch_exception
    def delete_clip(self):
        """Delete clip if it exists"""
        if self._slot.has_clip:
            self._slot.delete_clip()

    def _rename_clip(self):
        """Renames clip"""
        if self._slot.has_clip:
            self._slot.clip.name = "RECORD_CLIP"

    def _add_listeners(self):
        """Broadcast state change on color or name update"""

        self._add_listener(
            self._slot.add_has_clip_listener,
            self._slot.has_clip_has_listener,
            self._slot.remove_has_clip_listener,
            self._broadcast_update,
        )
        self._add_listener(
            self._slot.add_has_clip_listener,
            self._slot.has_clip_has_listener,
            self._slot.remove_has_clip_listener,
            lambda: self._midi_action(self._rename_clip),
        )
        self._add_listener(
            self._slot.add_playing_status_listener,
            self._slot.playing_status_has_listener,
            self._slot.remove_playing_status_listener,
            self._broadcast_update,
        )

    def disconnect(self):
        self.delete_clip()
        return super().disconnect()
