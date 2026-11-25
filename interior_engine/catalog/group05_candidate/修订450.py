"""Joined crate ribs and columns, with open cavities and a dedicated drain inlet."""
from .正交框架并面 import replace_members

def apply(b):
    replace_members(b, {'horizontal_grid_longitudinal','horizontal_grid_crossmember','interlocked_crate_column'}, 'integral_soakaway_crate_grid')
