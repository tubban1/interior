"""边梁端对接；篷布在横撑上方沿屋顶轻微弧垂。"""
from math import sin,pi
from .forms451 import slab,legs,strip

def build(n,b):
    mat=b.params['primary_material_ref']
    legs(b,'free standing column',.88,.85,.01,.945,.036,.045,'wood')
    for x in (-.44,.44):
        for y in (-.425,.425):slab(b,'post anchor shoe',x,y,.022,.078,.092,.044,'metal')
    for y in (-.443,.443):slab(b,'end header',0,y,.931,.94,.044,.052,'wood')
    for x in (-.448,.448):slab(b,'side beam',x,0,.931,.044,.842,.052,'wood')
    for j in range(9):
        x=-.424+j*.106
        slab(b,'roof batten',x,0,.963,.026,.91,.042,'wood')
    rows=[((-.50,-.50+j/14,.996-.006*sin(pi*j/14)),(.50,-.50+j/14,.996-.006*sin(pi*j/14))) for j in range(15)]
    strip(b,'sewn tension canopy',rows,.008,mat)
