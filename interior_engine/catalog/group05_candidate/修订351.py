"""卡座长凳（靠墙）：固定木底箱与后立板、两端通高侧板、连续靠垫、三段座垫。

A wall-backed banquette, width W (X) x depth D (Y, front -Y, wall at +Y) x height H (Z).  It
replaces the shared recipe, whose back corners overlapped the end caps with coplanar tops (they
rendered as black slots), whose end caps stopped in mid-air above the seat and whose lumbar
ledger and back pads ran into the seat cushions and the back carcase.

Construction (centimetres in the finished frame):

* Recessed toe kick: a plinth set back 6 cm at the front, 5 cm at the ends and 1.5 cm from the
  wall, ZK (10 cm) high.  The parts above it bed 1.5 mm into its top, so no faces coincide.
* Fixed base box and back panel: ONE closed L-section solid run along X between the end panels,
  so the rear reads as a single sealed panel from the plinth to the top and the box front is
  one board.  The back panel thickness is the depth the back cushion does not need
  (D - seat_depth - cushion), at least 1.8 cm.  The solid's ends bed 1.5 mm into the end panels.
* End panels: one closed solid per end, full depth of the base box and full height.  Above the
  base box the panel rises as a wing that stands 2 cm proud of the back cushion face, with a
  rounded top-front corner, so it frames the back and closes the cushion ends; nothing
  cantilevers above the seat.
* Upholstery: one continuous back cushion between the end panels (its front face is the fixed
  backrest plane, seat_depth_cm behind the seat front edge) and three separate seat cushions
  whose tops are seat_height_cm.  Cushions bed 2 mm into the base box top and the back panel
  (compressed foam on its support), stand 3 mm off the end panels and 6 mm apart.
* Every wood solid has a 3 mm three-segment eased edge (2 mm on the plinth) with hardened
  normals; the panel wing's round is a true 12-segment arc.

Extents: x = +/-W/2 at the end panels' outer faces, y from the seat cushion front (-D/2) to the
wall face of the back panel and end panels (+D/2), z from the floor to H at the panel tops.  The
runtime fits edited builds with the contract calibration (x scale 1.0043521766), so the raw half
width is W/2 divided by that scale; the default fit and the calibrated fit then both land on the
contract box exactly.
"""
import math

CAL_X = 1.0043521766420636   # contract calibration fit_scale[0]
ZK = 10.0          # toe kick height
TOE_FRONT = 6.0    # toe kick set back from the base box front
TOE_END = 5.0      # toe kick set back from the end faces
TOE_WALL = 1.5     # toe kick stops short of the wall
BED = 0.15         # wood parts bed into the part they sit on or against
SOFT_BED = 0.2     # cushions bed into their wood supports
BOX_SET = 2.5      # base box front behind the seat cushion front
END_T = 3.0        # end panel thickness
WING_PROUD = 2.0   # end panel wing in front of the back cushion face
WING_R = 8.0       # rounded top-front corner of the wing
SEAT_T = 10.0      # seat cushion thickness above the base box top
BACK_TOP = 4.0     # back panel shows this much above the back cushion
BACK_CUSHION = 11.0
PANEL_MIN = 1.8
END_GAP = 0.3      # cushion ends to end panels
SEAT_GAP = 0.6     # between seat cushions
REAR_GAP = 0.3     # seat cushion rear to back cushion face
EASE = 0.003       # metres
TOE_EASE = 0.002


def _ease(ob, width):
    for poly in ob.data.polygons:
        poly.use_smooth = True
    mod = ob.modifiers.new('eased_edge', 'BEVEL')
    mod.width = width
    mod.segments = 3
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(30)
    mod.harden_normals = True
    return ob


def _prism_x(b, name, profile, x0, x1, mat, ease):
    """Closed solid: the YZ polygon `profile` (cm, counter-clockwise seen from +X) run from x0 to x1."""
    n = len(profile)
    verts = [(x / 100, y / 100, z / 100) for x in (x0, x1) for y, z in profile]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    faces += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return _ease(b.create(name, verts, faces, mat, recalc=True), ease)


def _box(b, name, x0, x1, y0, y1, z0, z1, mat, ease):
    verts = [(x / 100, y / 100, z / 100) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    return _ease(b.create(name, verts, faces, mat, recalc=True), ease)


def build(n, b):
    from mathutils import Matrix
    from .finishes import upholstered_seat
    if n != 351:
        raise ValueError(n)
    W, D, H = (float(v) for v in b.dims)
    p = b.params
    wood = p.get('frame_finish_ref', 'oiled_ash')
    cloth = p.get('upholstery_ref', 'sand_weave')
    SH = float(p['seat_height_cm'])
    SD = float(p['seat_depth_cm'])

    def N(x, y, z):
        return (x / W, y / D, z / H)

    XW = W / 2 / CAL_X            # raw half width (outer faces of the end panels)
    XI = XW - END_T               # inner faces of the end panels
    front, rear = -D / 2, D / 2
    yf = front + BOX_SET          # base box front
    zbt = SH - SEAT_T             # base box top
    back_face = front + SD        # fixed backrest plane
    avail = rear - back_face
    if avail >= BACK_CUSHION + PANEL_MIN:
        panel = max(PANEL_MIN, avail - BACK_CUSHION)
    else:
        panel = max(PANEL_MIN, .45 * avail) if avail > 2 * PANEL_MIN else avail * .5
    yp = rear - panel             # back panel front face
    cushion_t = yp - back_face

    # Recessed toe kick.
    _box(b, 'recessed.toe_kick', -XW + TOE_END, XW - TOE_END, yf + TOE_FRONT, rear - TOE_WALL,
         0.0, ZK + BED, wood, TOE_EASE)

    # Fixed base box and back panel: one L-section solid between the end panels.
    body = [(yf, ZK), (rear, ZK), (rear, H), (yp, H), (yp, zbt), (yf, zbt)]
    _prism_x(b, 'fixed.base_box_and_back', body, -XI - BED, XI + BED, wood, EASE)

    # End panels with the rounded wing that frames the back cushion.
    yc = back_face - WING_PROUD
    r = max(1.0, min(WING_R, .45 * (rear - yc), .4 * (H - zbt)))
    arc = [(yc + r - r * math.sin(math.pi / 2 * k / 12), H - r + r * math.cos(math.pi / 2 * k / 12))
           for k in range(13)]
    side = [(yf, ZK), (rear, ZK), (rear, H)] + arc + [(yc, zbt), (yf, zbt)]
    for sign in (-1, 1):
        x0, x1 = (XI, XW) if sign > 0 else (-XW, -XI)
        _prism_x(b, 'end.panel', side, x0, x1, wood, EASE)

    # Continuous back cushion, built flat (crowned face +Z) and stood up to face the seat.
    span = 2 * (XI - END_GAP)
    z0, z1 = zbt - SOFT_BED, H - BACK_TOP
    depth_t = cushion_t + SOFT_BED
    back = upholstered_seat(b, 'continuous.back_cushion', (0, 0, 0),
                            (span / W, (z1 - z0) / D, depth_t / H), cloth)
    # Local (x, y, z) -> (x, -z, y): the crowned face looks to -Y, local Y becomes height.
    turn = Matrix.Translation((0.0, (back_face + depth_t / 2) / 100, (z0 + z1) / 200)) @ Matrix.Rotation(math.pi / 2, 4, 'X')
    back.data.transform(turn)
    back.data.update()

    # Three seat cushions.
    seat_w = (span - 2 * SEAT_GAP) / 3
    seat_d = SD - REAR_GAP
    for j in range(3):
        cx = -span / 2 + seat_w / 2 + j * (seat_w + SEAT_GAP)
        upholstered_seat(b, f'seat.cushion.{j}', N(cx, front + seat_d / 2, (zbt - SOFT_BED + SH) / 2),
                         (seat_w / W, seat_d / D, (SH - zbt + SOFT_BED) / H), cloth)
