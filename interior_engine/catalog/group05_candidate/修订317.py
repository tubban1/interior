"""Fit the access door and posting face between continuous cabinet rails."""
from .forms301 import Shop, slotface

def build(n,b):
    s=Shop(b);w,d,h=s.w,s.d,s.h
    # The upper opening lies directly above the secure retrieval door.
    front=-d/2+.8;mid=h*.78
    hatch_bottom=6;hatch_top=h*.615
    s.shell('drop_box',0,.6,4,w,d-1.2,h-4,2,s.m)
    s.box('plinth',0,0,2,w*.88,d*.86,4,'rubber')
    s.box('front.lower_sill',0,front,(4+hatch_bottom)/2,w-3,1.6,hatch_bottom-4,'graphite')
    for sign in (-1,1):
        s.box('access.jamb',sign*(w/2-2.35),front,(hatch_bottom+hatch_top)/2,1.7,1.6,hatch_top-hatch_bottom,'graphite')
    s.door('collection.hatch',0,front-.2,(hatch_bottom+hatch_top)/2,w-6.9,hatch_top-hatch_bottom-.55,s.m)
    for ratio in (.2,.8):
        zz=hatch_bottom+(hatch_top-hatch_bottom)*ratio
        s.box('hatch.hinge_leaf',-w/2+4.4,front,zz,3.5,1.1,3.7,'stainless')
    s.cyl('lock',w*.31,front-1.0,h*.46,2.8,1.1,2.8,'chrome','Y')
    head_top=2*mid-hatch_top
    slotface(s,0,front,mid,w-3,head_top-hatch_top,'graphite',(w*.64,4),1.6)
    s.box('header.front',0,front,(head_top+h-1.8)/2,w-3,1.6,h-1.8-head_top,'graphite')
    s.yz('chute.deflector',-w*.31,w*.31,[(front+.45,mid-2),(front+d*.24,mid-12),(front+d*.24,mid-13),(front+.45,mid-3)],'stainless')
