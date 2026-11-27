"""Continuous stove window frame with an open viewing aperture."""
from .正交框架并面 import replace_members

def apply(b):
    replace_members(b, {'door_side_stile','door_crossrail'}, 'one_piece_stove_door_frame')
