# -*- coding: utf-8 -*-
"""
InitGui.py -- ParametricTorus addon, GUI startup.

Registers a small workbench carrying one command that creates a parametric
hypotrochoid torus or torus-knot scripted object.

IMPLEMENTATION NOTE -- why everything is wrapped in _register():
FreeCAD executes this file with *separate* globals and locals namespaces,
and without defining __file__. Under a split namespace, module-level names
assigned at the top of the file land in locals, but class bodies and method
bodies resolve free names through globals -- so a top-level `_ICON = ...`
is invisible inside `class ...: Icon = _ICON` (NameError), and likewise for
helper functions referenced from methods. Putting all definitions inside a
single function makes every cross-reference a lexical closure instead, which
does not depend on how FreeCAD splits globals/locals. We also avoid __file__
entirely, taking the addon directory from the imported UmbilicTorus module.
"""


def _register():
    import os
    import FreeCAD as App            # noqa: F401  (kept for symmetry/debugging)
    import FreeCADGui as Gui
    import UmbilicTorus

    icon = os.path.join(os.path.dirname(UmbilicTorus.__file__),
                        "Resources", "icons", "UmbilicTorus.svg")

    class CreateUmbilicTorusCommand:
        """GUI command: create a new hypotrochoid torus/knot."""

        def GetResources(self):
            return {"Pixmap": icon,
                    "MenuText": "Hypotrochoid Torus",
                    "ToolTip": "Create a parametric torus or torus knot"}

        def IsActive(self):
            return True

        def Activated(self):
            UmbilicTorus.make_umbilic_torus(kind="Mesh")

    class ParametricTorusWorkbench(Gui.Workbench):
        MenuText = "Parametric Torus"
        ToolTip = "Create parametric hypotrochoid tori and torus knots"
        Icon = icon

        def Initialize(self):
            Gui.addCommand("ParametricTorus_Create",
                           CreateUmbilicTorusCommand())
            cmds = ["ParametricTorus_Create"]
            self.appendToolbar("Parametric Torus", cmds)
            self.appendMenu("Parametric Torus", cmds)

        def Activated(self):
            pass

        def Deactivated(self):
            pass

        def GetClassName(self):
            return "Gui::PythonWorkbench"

    Gui.addWorkbench(ParametricTorusWorkbench())


_register()
