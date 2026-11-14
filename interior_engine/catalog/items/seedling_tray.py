"""Propagation seedling tray with twenty-four recessed planting cells and partition grid."""
import math
from interior_engine.catalog.modeling import root,cube,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def cell_grid(p):
 o=root("seedling_tray_cell_grid");w,d,h=p["width"],p["depth"],p["height"];b,t=p["body"],p["trim"];nx,ny=6,4
 cube(o,"bottom_drip_pan",(w,d,1.4),(0,0,.7),b,.8)
 for j in range(ny+1):
  y=-d/2+0.8+j*(d-1.6)/ny
  cube(o,"longitudinal_divider_%02d"%j,(w,1.6,h-1.4),(0,y,(h+1.4)/2),b,.5)
 for i in range(nx+1):
  x=-w/2+0.8+i*(w-1.6)/nx
  cube(o,"transverse_divider_%02d"%i,(1.6,d,h-1.4),(x,0,(h+1.4)/2),b,.5)
 for i in range(nx):
  for j in range(ny):
   x=-w/2+(i+.5)*w/nx;y=-d/2+(j+.5)*d/ny
   cylinder(o,"drainage_well_%02d_%02d"%(i,j),min(w/nx,d/ny)*.19,1,(x,y,1.5),t,12,.2)
 return o
def install(register):
 install_form(register,"seedling_tray","cell_grid",cell_grid,[54,32,11],"Propagation seedling tray with twenty-four recessed planting cells and partition grid",role="storage")
