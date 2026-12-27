# -*- coding: utf-8 -*-
"""
UmbilicTorus.py -- the parametric hypotrochoid torus/knot scripted object.

Part of the ParametricTorus workbench addon. Because this module lives in
an installed addon under the FreeCAD Mod directory, FreeCAD trusts it and
re-imports the class by name ("UmbilicTorus") when a saved document is
reopened -- so the scripted object survives save/reload and copy/paste.

Shape definition (hypotrochoid cross-section swept + twisted along a torus knot):
    C(v) = ((R + a * (cos(Q*v) - 1)) * cos(P*v),
        (R + a * (cos(Q*v) - 1)) * sin(P*v), h * a * sin(Q*v))
where a is KnotRadius and h is AspectRatio, which scales only the path in z.
The cross-section is placed, unscaled, in a normal frame along C.

        hx(u) = (r/c) * [ (c-1) cos(u) + s cos((c-1) u) ]
        hz(u) = (r/c) * [ (c-1) sin(u) - s sin((c-1) u) ]
        p(u,v) = hx(u) cos(n v/c) - hz(u) sin(n v/c)
        w(u,v) = hx(u) sin(n v/c) + hz(u) cos(n v/c)
Roundness: 1 = sharp cusps, 0 = circle, 0<Roundness<1 = rounded (default 0.8).
The torus-knot integers are P and Q; P=1, Q=0 reproduces the original circle.
"""

import FreeCAD as App
import Part
from math import sin, cos, pi

try:
    import Mesh
    _HAS_MESH = True
except ImportError:
    _HAS_MESH = False


class UmbilicTorus:
    """Proxy attached to a Mesh::FeaturePython / Part::FeaturePython."""

    def __init__(self, obj):
        # FreeCAD sorts the Property editor alphabetically, both the groups
        # and the properties within each group, regardless of the order of
        # the addProperty calls. The group names are therefore what puts
        # the cross-section parameters ahead of the knot parameters.

        # --- cross-section parameters -------------------------------
        obj.addProperty("App::PropertyFloat", "r", "CrossSection",
                        "Cross-section size (hypocycloid large radius)")
        obj.addProperty("App::PropertyIntegerConstraint", "Cusps",
                        "CrossSection", "Number of cusps (c)")
        obj.addProperty("App::PropertyFloatConstraint", "Roundness",
                        "CrossSection",
                        "Cross-section roundness s: 1 = sharp cusps, "
                        "0 = circle, in between = rounded cusps")
        obj.addProperty("App::PropertyInteger", "Twists", "CrossSection",
                        "Number of twists along the torus (n)")

        # --- knot path parameters -----------------------------------
        obj.addProperty("App::PropertyFloat", "R", "KnotPath",
                        "Circular path radius / outer radius of knot path")
        obj.addProperty("App::PropertyFloatConstraint", "KnotRadius",
                        "KnotPath",
                        "Minor radius of the torus supporting the knot path")
        obj.addProperty("App::PropertyFloatConstraint", "AspectRatio",
                        "KnotPath",
                        "Z scale of the knot path relative to x/y (1 = "
                        "unscaled); the cross-section is not scaled. "
                        "No effect when Q = 0")
        obj.addProperty("App::PropertyIntegerConstraint", "P", "KnotPath",
                        "First torus-knot integer (P >= 1)")
        obj.addProperty("App::PropertyInteger", "Q", "KnotPath",
                        "Second torus-knot integer (Q may be 0 or negative)")

        obj.R, obj.r = 8.0, 4.0
        obj.KnotRadius = (2.0, 0.0, 1000000.0, 0.1)
        obj.AspectRatio = (1.0, 0.0, 1000000.0, 0.05)
        obj.P = (1, 1, 1000000, 1)
        obj.Q = 0
        obj.Cusps = (4, 2, 100, 1)   # value, min, max, step -> c >= 2
        obj.Twists = 1
        obj.Roundness = (0.8, 0.0, 1.0, 0.05)   # value, min, max, step

        # --- mesh resolution ----------------------------------------
        obj.addProperty("App::PropertyIntegerConstraint", "USamples",
                        "Resolution", "intervals around the cross-section")
        obj.addProperty("App::PropertyIntegerConstraint", "VSamples",
                        "Resolution", "intervals around the torus")
        obj.USamples = (120, 6, 100000, 1)
        obj.VSamples = (120, 6, 100000, 1)

        # --- output kind --------------------------------------------
        obj.addProperty("App::PropertyEnumeration", "Make", "Output",
                        "geometry type to build")
        obj.Make = ["Mesh", "Surface"]
        obj.Make = "Mesh"

        obj.Proxy = self

    # -- the fixed domain for a full torus (not user-editable) ------
    #    u sweeps the cross-section (closed -> periodic, drop last point)
    #    v sweeps around the torus  (the twist closes it -> keep endpoint)
    _U_PERIODIC = True
    _V_PERIODIC = False

    # --------------------------------------------------------------
    def _grid(self, obj):
        R, r = obj.R, obj.r
        knot_radius = float(getattr(obj, "KnotRadius", 0.0))
        # height of the path above/below the x/y plane (absent in old files)
        knot_height = knot_radius * float(getattr(obj, "AspectRatio", 1.0))
        knot_p = max(1, int(getattr(obj, "P", 1)))
        knot_q = int(getattr(obj, "Q", 0))
        c = max(2, int(obj.Cusps))
        n = int(obj.Twists)
        roundness = float(obj.Roundness)
        nu = max(6, int(obj.USamples))
        nv = max(6, int(obj.VSamples))

        def hx(u):
            return (r / c) * ((c - 1) * cos(u) + roundness * cos((c - 1) * u))

        def hz(u):
            return (r / c) * ((c - 1) * sin(u) - roundness * sin((c - 1) * u))

        # u: 0..2pi, drop duplicated endpoint (periodic)
        us = [2 * pi * i / nu for i in range(nu)]
        # v: 0..2pi inclusive (the in-plane twist welds the two ends)
        vs = [2 * pi * j / nv for j in range(nv + 1)]

        grid = []
        for u in us:
            hxu, hzu = hx(u), hz(u)
            row = []
            for v in vs:
                phi = knot_p * v
                theta = knot_q * v
                radial = R + knot_radius * (cos(theta) - 1.0)
                radial_rate = -knot_radius * knot_q * sin(theta)
                center = App.Vector(radial * cos(phi),
                                    radial * sin(phi),
                                    knot_height * sin(theta))
                tangent = App.Vector(
                    radial_rate * cos(phi) - radial * knot_p * sin(phi),
                    radial_rate * sin(phi) + radial * knot_p * cos(phi),
                    knot_height * knot_q * cos(theta))
                tangent.normalize()

                # Project the outward cylindrical radial direction into the
                # plane normal to the path. This agrees with the old radial/
                # vertical frame exactly for the (P, Q) = (1, 0) circle.
                radial_axis = App.Vector(cos(phi), sin(phi), 0.0)
                normal = radial_axis - tangent * radial_axis.dot(tangent)
                normal.normalize()
                binormal = normal.cross(tangent)
                binormal.normalize()

                ph = n * v / c
                profile_normal = hxu * cos(ph) - hzu * sin(ph)
                profile_binormal = hxu * sin(ph) + hzu * cos(ph)
                row.append(center + normal * profile_normal
                           + binormal * profile_binormal)
            grid.append(row)
        return grid, us, vs

    # --------------------------------------------------------------
    def execute(self, obj):
        """Called by FreeCAD on every recompute (i.e. on every edit)."""
        # Assigning obj.Shape / obj.Mesh below overwrites the geometry with
        # a freshly built one whose internal placement is identity, and that
        # identity propagates into obj.Placement -- wiping any manual move.
        # So remember the current placement and restore it afterwards, which
        # lets the user position the torus and keep it there across edits.
        placement = obj.Placement

        grid, us, vs = self._grid(obj)

        # seam-weld sanity check: the twist lands on u grid lines only
        # when n * USamples is divisible by c.
        c = max(2, int(obj.Cusps))
        if (int(obj.Twists) * len(us)) % c != 0:
            App.Console.PrintWarning(
                "[UmbilicTorus] seam may not weld watertight: "
                "Twists*USamples (%d*%d) is not divisible by Cusps=%d. "
                "Pick a USamples that is a multiple of %d.\n"
                % (int(obj.Twists), len(us), c, c))

        if obj.Make == "Surface":
            obj.Shape = self._build_surface(obj, grid)
        else:
            if not _HAS_MESH:
                raise RuntimeError("Mesh module not available")
            obj.Mesh = self._build_mesh(obj, grid)

        # restore the placement the geometry assignment just clobbered
        obj.Placement = placement

    def _build_surface(self, obj, grid):
        bs = Part.BSplineSurface()
        bs.interpolate(grid)
        if self._U_PERIODIC:
            try:
                bs.setUPeriodic()
            except Exception:
                pass
        return bs.toShape()

    def _build_mesh(self, obj, grid):
        nu, nv = len(grid), len(grid[0])
        u_last = nu if self._U_PERIODIC else nu - 1
        v_last = nv if self._V_PERIODIC else nv - 1
        tris = []
        for i in range(u_last):
            i2 = (i + 1) % nu
            for j in range(v_last):
                j2 = (j + 1) % nv
                p00, p10, p11, p01 = grid[i][j], grid[i2][j], \
                    grid[i2][j2], grid[i][j2]
                tris += [p00, p10, p11, p00, p11, p01]
        m = Mesh.Mesh(tris)
        m.removeDuplicatedPoints()   # welds the twisted seam
        return m

    # --- persistence -------------------------------------------------
    # All state lives in the object's own properties, so nothing extra
    # needs saving; these just need to exist and return cleanly so the
    # Proxy reconstructs on document restore. FreeCAD 1.0 calls
    # dumps/loads; older versions call __getstate__/__setstate__.
    def dumps(self):
        return None

    def loads(self, state):
        return None

    __getstate__ = dumps
    __setstate__ = loads


class ViewProvider:
    """Minimal view provider so the object survives save/reload."""
    def __init__(self, vobj):
        vobj.Proxy = self

    def attach(self, vobj):
        self.Object = vobj.Object

    def dumps(self):
        return None

    def loads(self, state):
        return None

    __getstate__ = dumps
    __setstate__ = loads


def make_umbilic_torus(doc=None, name="UmbilicTorus", kind="Mesh"):
    """Create a new hypotrochoid torus/knot object and return it."""
    doc = doc or App.ActiveDocument or App.newDocument("Parametric")
    # Mesh output needs a Mesh::FeaturePython host; Surface needs Part.
    if kind == "Surface":
        obj = doc.addObject("Part::FeaturePython", name)
    else:
        obj = doc.addObject("Mesh::FeaturePython", name)
    UmbilicTorus(obj)
    obj.Make = kind
    if App.GuiUp and obj.ViewObject is not None:
        ViewProvider(obj.ViewObject)
    doc.recompute()
    if App.GuiUp:
        try:
            import FreeCADGui as Gui
            Gui.SendMsgToActiveView("ViewFit")
        except Exception:
            pass
    return obj
