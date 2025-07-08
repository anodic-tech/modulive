""" . """
import logging
from _Framework.InputControlElement import MIDI_NOTE_ON_STATUS  # type: ignore
from modulive.utils import catch_exception
from modulive_wootingone.constants import Animations

logger = logging.getLogger("modulive")


@catch_exception
def handle_session_record_key_press(wooting, modulive, _, value):
    """."""
    modulive.toggle_session_record()


@catch_exception
def handle_session_record_key_feedback(_, modulive, __, btn, note):
    """Send note to controler to update LED"""
    if modulive.get_state()["session_record"]:
        btn.send_midi((MIDI_NOTE_ON_STATUS + Animations.MEDIUM, note, 56))
    else:
        btn.send_midi((MIDI_NOTE_ON_STATUS + Animations.DIM, note, 24))
