"""Macrame wall tapestry with a wooden hanging dowel and real rope knot grid."""
from interior_engine.catalog.modeling import root,cylinder,line
from interior_engine.catalog.items._night14_contract import install_form
def macrame(p):
 o=root("wall_tapestry_macrame");w,d,h=p["width"],p["depth"],p["height"];t=p["trim"]
 dowel=cylinder(o,"solid_oak_hanging_dowel",2,w,(0,0,h*.92),"oak",24,.4);dowel.rotation_euler[1]=1.5707963
 line(o,"triangular_hanging_cord",[(-w*.42,0,h*.93),(0,0,h*1.02),(w*.42,0,h*.93)],3.2,t)
 for j in range(18):
  # 2026-11-18 r11 (gate: 28 faces with opposed normals on cords 00/01/16/17): the zig-zag always
  # ran down to 0.24 h, but the outer fringe ends higher (up to 0.30 h), so the last segment ran
  # back UP and the bevelled tube folded onto itself. Knot points now stop 3 cm above the cord's
  # own fringe end (the path only descends), and each cord starts inside the dowel (no gap).
  x=(j-8.5)*w/20
  end=h*(.09+.025*abs(j-8.5))
  pts=[(x,0,h*.92),(x,0,h*.89)]
  for k in range(9):
   z=h*(.84-.075*k)
   if z<end+3.0:break
   xoff=((k+j)%2-.5)*w*.025
   pts.append((x+xoff,0,z))
  pts.append((x,0,end))
  line(o,"knotted_hanging_cord_%02d"%j,pts,2.2,"linen_oat")
 for k in range(4):
  z=h*(.69-k*.115)
  for j in range(17):
   x=(j-8)*w/20
   line(o,"diamond_knot_%d_%d"%(k,j),[(x-w*.025,0,z+h*.028),(x,0,z),(x+w*.025,0,z+h*.028)],2.5,"linen_oat")
 return o
def install(register):install_form(register,"wall_tapestry","macrame",macrame,(72,5,105),"Macrame tapestry of individually suspended cords, diagonal knot pattern, fringe and solid wooden dowel",mount="wall",role="decor")
