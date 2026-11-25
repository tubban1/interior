"""Join the base and side folds while keeping both operational door reveals."""
from .正交框架并面 import replace_members

def apply(b):
    replace_members(b, {'side_skin','floor_pan'}, 'folded_parcel_box_shell')
