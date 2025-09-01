""" . """
from functools import partial
from .utils import catch_exception, get_commands, get_name, get_param_values, update_parameter_value
from .modulive_component import ModuliveComponent
from threading import Timer


class ClipWrapper(ModuliveComponent):
    """ClipWrapper component"""

    @catch_exception
    def __init__(self, clip, track, module, id):
        super().__init__()

        self._clip = clip
        self._track = track
        self._module = module

        self._trigger_callbacks = []
        self._add_listeners()

        self._id = id
        self._log(self._id)

    def get_name(self):
        """Get main track name"""
        return get_name(self._clip.name)

    def get_color_index(self):
        """Get track color index"""
        return self._clip.color_index

    def get_is_playing(self):
        """Return true if clip is playing"""
        return self._clip.is_playing

    def get_is_triggered(self):
        """Return true if clip is triggered"""
        return self._clip.is_triggered

    def get_track(self):
        """."""
        return self._track

    def _commands(self):
        """."""
        return get_commands(self._clip.name)

    @catch_exception
    def select(self):
        """Calls clip's select actions"""
        if len(self._commands()) == 0:
            self.fire()
            return
        for command in self._commands():
            if command == ClipCommandTypes.HOLD:
                self.fire(force_legato=True)
                return
            if command == ClipCommandTypes.TOGGLE:
                if not self.get_is_playing():
                    self.fire(force_legato=True)
                else:
                    self.return_to_section()
                return
            if command == ClipCommandTypes.HOLD_PARAMS:
                self._hold_params()
                return
            if command == ClipCommandTypes.TOGGLE_PARAMS:
                if not self._release_params():
                    self._hold_params()
                return
            elif command == ClipCommandTypes.FOCUS:
                self.modulive.focus_track(self._track)

    @catch_exception
    def deselect(self):
        """Call clip's deselect actions"""
        for command in self._commands():
            if command == ClipCommandTypes.HOLD:
                self.return_to_section()
                return
            if command == ClipCommandTypes.HOLD_PARAMS:
                self._release_params()
                return

    @catch_exception
    def return_to_section(self):
        """Return to the active section"""
        if self.get_is_playing() or self.get_is_triggered():
            active_section = self._module.get_selected_section()
            section_clip = (
                active_section.get_clip_for_track(self._track) if active_section else None
            )
            if section_clip:
                section_clip.fire(
                    force_legato=True,
                    quantization=self._clip.launch_quantization,
                    _q_reset=None,
                    callback=None
                )

    @catch_exception
    def fire(self, force_legato=False, quantization=None, _q_reset=None, callback=None):
        """
        Fires clip
        force_legato - sets clip as legato, returns to original value after clip is stopped or played
        quantization - set clip quantization and then delays firing until quantization takes effect
        _q-reset - internal parameter to change quantization back after firing
        callback - function to run after clip is triggered
        """

        if self._clip.muted:
            return

        if quantization:
            old_value = self._clip.launch_quantization
            self._clip.launch_quantization = quantization
            self._midi_action(
                partial(
                    self.fire,
                    force_legato=force_legato,
                    _q_reset=old_value,
                    callback=callback,
                ), True
            )
            return

        if force_legato and not self._clip.legato:
            self._clip.legato = True

            def reset_legato():
                self._clip.legato = False

            self._trigger_callbacks.append(partial(self._midi_action, reset_legato))

        if callback:
            self._trigger_callbacks.append(partial(self._midi_action, callback))

        self._clip.fire()

        if _q_reset is not None:
            self._clip.launch_quantization = _q_reset

    def stop(self):
        """"""
        self._clip.stop()

    def _hold_params(self):
        """Toggle all param automation values assigned to clip without playing clip. Stores current values"""
        self._release_params()
        stored_values = []
        target_values = get_param_values(self._track, self._clip)
        for target_value in target_values:
            stored_value = {
                "param": target_value["param"],
                "target_value": target_value["param"].value
            }
            stored_values.append(stored_value)
            update_parameter_value(target_value["param"], target_value["target_value"])
        self._module.store_params(stored_values, self._id)

    def _release_params(self):
        """Pop stored params values"""
        stored_values = self._module.retrieve_stored_params(self._id)
        if not stored_values: return False
        for stored_value in stored_values:
            update_parameter_value(stored_value["param"], stored_value["target_value"])
        return True

    @catch_exception
    def _run_trigger_callbacks(self):
        """Triggers list of callbacks once a clip is no longer triggered"""
        if not self._clip.is_triggered:
            for callback in self._trigger_callbacks:
                callback()
            self._trigger_callbacks = []

    def _add_listeners(self):
        """Broadcast state change on color or name update"""

        self._add_listener(
            self._clip.add_name_listener,
            self._clip.name_has_listener,
            self._clip.remove_name_listener,
            self._broadcast_update,
        )
        self._add_listener(
            self._clip.add_color_index_listener,
            self._clip.color_index_has_listener,
            self._clip.remove_color_index_listener,
            self._broadcast_update,
        )
        self._add_listener(
            self._clip.add_playing_status_listener,
            self._clip.playing_status_has_listener,
            self._clip.remove_playing_status_listener,
            self._broadcast_update,
        )
        self._add_listener(
            self._clip.add_playing_status_listener,
            self._clip.playing_status_has_listener,
            self._clip.remove_playing_status_listener,
            self._run_trigger_callbacks,
        )


class ClipCommandTypes:  # pylint: disable=too-few-public-methods
    """Clip Commands mappings to readable variables"""

    HOLD = "HOLD"
    TOGGLE = "TOGGLE"
    FOCUS = "FOCUS"
    HOLD_PARAMS = "HOLD_PARAMS"
    TOGGLE_PARAMS = "TOGGLE_PARAMS"
