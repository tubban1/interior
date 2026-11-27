"""Merged grass-grid intersections preserve through-holes without duplicate surfaces."""
from .正交框架并面 import replace_members

def apply(b):
    replace_members(b, {'longitudinal_grid_wall','transverse_grid_wall'}, 'moulded_open_grass_grid')
