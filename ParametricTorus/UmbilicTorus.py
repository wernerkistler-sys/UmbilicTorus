# -*- coding: utf-8 -*-
"""
UmbilicTorus.py -- the parametric umbilic-torus scripted object.

Part of the ParametricTorus workbench addon. Because this module lives in
an installed addon under the FreeCAD Mod directory, FreeCAD trusts it and
re-imports the class by name ("UmbilicTorus") when a saved document is
reopened -- so the scripted object survives save/reload and copy/paste.

Shape definition (hypotrochoid cross-section swept + twisted):
        x = ( p(u, v) + R ) * cos(v)
        y = ( p(u, v) + R ) * sin(v)
        z =   w(u, v)
with
        hx(u) = (r/c) * [ (c-1) cos(u) + q cos((c-1) u) ]
        hz(u) = (r/c) * [ (c-1) sin(u) - q sin((c-1) u) ]
        p(u,v) = hx(u) cos(n v/c) - hz(u) sin(n v/c)
        w(u,v) = hx(u) sin(n v/c) + hz(u) cos(n v/c)
Roundness q: 1 = sharp cusps, 0 = circle, 0<q<1 = rounded (default 0.8).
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
        # --- the parameters that define the torus -------------------
        obj.addProperty("App::PropertyFloat", "R", "Parameters",
                        "Large (torus) radius")
        obj.addProperty("App::PropertyFloat", "r", "Parameters",
                        "Cross-section size (hypocycloid large radius)")
        obj.addProperty("App::PropertyIntegerConstraint", "Cusps",
                        "Parameters", "Number of cusps (c)")
        obj.addProperty("App::PropertyInteger", "Twists", "Parameters",
                        "Number of twists along the torus (n)")
        obj.addProperty("App::PropertyFloatConstraint", "Roundness",
                        "Parameters",
                        "Cross-section roundness q: 1 = sharp cusps, "
                        "0 = circle, in between = rounded cusps")
        obj.R, obj.r = 8.0, 4.0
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
        c = max(2, int(obj.Cusps))
        n = int(obj.Twists)
        q = float(obj.Roundness)
        nu = max(6, int(obj.USamples))
        nv = max(6, int(obj.VSamples))

        def hx(u):
            return (r / c) * ((c - 1) * cos(u) + q * cos((c - 1) * u))

        def hz(u):
            return (r / c) * ((c - 1) * sin(u) - q * sin((c - 1) * u))

        # u: 0..2pi, drop duplicated endpoint (periodic)
        us = [2 * pi * i / nu for i in range(nu)]
        # v: 0..2pi inclusive (the in-plane twist welds the two ends)
        vs = [2 * pi * j / nv for j in range(nv + 1)]

        grid = []
        for u in us:
            hxu, hzu = hx(u), hz(u)
            row = []
            for v in vs:
                ph = n * v / c
                p = hxu * cos(ph) - hzu * sin(ph)
                w = hxu * sin(ph) + hzu * cos(ph)   # z; NOT 'q' (roundness)
                row.append(App.Vector((p + R) * cos(v),
                                      (p + R) * sin(v),
                                      w))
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
    """Create a new umbilic-torus object and return it."""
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
