import FreeCAD as App
import Part
import Draft
import Mesh
import Import
import os
from FreeCAD import Vector

OUT = "/home/marc/coding/in-der-kothe/page/content/3d"
os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

doc = App.newDocument("KotheKeychain")
App.setActiveDocument(doc.Name)

# --- Grundplatte 70 x 34 x 4 mm, gerundete Ecken ---
W, H, T = 70.0, 34.0, 4.0
plate = Part.makeBox(W, H, T, Vector(-W / 2, -H / 2, 0))
vertical_edges = [e for e in plate.Edges if isinstance(e.Curve, Part.Line) and abs(e.Curve.Direction.z) > 0.99]
plate = plate.makeFillet(6.0, vertical_edges)

# --- Loch fuer den Schluesselring (Ø 6 mm) ---
hole = Part.makeCylinder(3.0, T + 2, Vector(-W / 2 + 9.0, 0, -1))
plate = plate.cut(hole)

# --- Gravur "KOTHE" auf der Oberseite ---
txt = Draft.make_shapestring("KOTHE", FONT, 10.5)
bb = txt.Shape.BoundBox
# Text so platzieren, dass er zwischen Loch und rechtem Rand zentriert sitzt
x_center = 5.0
txt.Placement = App.Placement(
    Vector(x_center - (bb.XMin + bb.XMax) / 2, -(bb.YMin + bb.YMax) / 2, T - 0.8),
    App.Rotation(0, 0, 0),
)
face = Part.makeFace(txt.Shape.Wires, "Part::FaceMakerBullseye")
engraving = face.extrude(Vector(0, 0, 2.0))
result = plate.cut(engraving)

result = result.removeSplitter()
print("valid:", result.isValid())
print("volume_mm3:", round(result.Volume, 1))
print("bbox:", result.BoundBox)

# --- Dokument speichern und exportieren ---
obj = doc.addObject("Part::Feature", "Keychain")
obj.Shape = result
doc.recompute()

stl_path = os.path.join(OUT, "kothe-keychain.stl")
step_path = os.path.join(OUT, "kothe-keychain.step")
fcstd_path = os.path.join(OUT, "kothe-keychain.FCStd")

Mesh.export([obj], stl_path)
Import.export([obj], step_path)
doc.saveAs(fcstd_path)

print("STL bytes:", os.path.getsize(stl_path))
print("STEP bytes:", os.path.getsize(step_path))
print("FCStd bytes:", os.path.getsize(fcstd_path))

# Materialabschaetzung PLA (1.24 g/cm^3), 0.2 mm Layer -> Druckzeit-Schaetzung grob
mass_g = result.Volume / 1000.0 * 1.24
print("mass_pla_g:", round(mass_g, 1))
