"""Embed the campaign's brush faces and PIL materials into a standalone viewer."""
from base64 import b64encode
from io import BytesIO
import json
from pathlib import Path


def _png(image):
    stream = BytesIO()
    if image.width>=4096:
        image.convert("RGB").save(stream,format="JPEG",quality=92)
        return "data:image/jpeg;base64,"+b64encode(stream.getvalue()).decode("ascii")
    image.save(stream, format="PNG", compress_level=5)
    return "data:image/png;base64," + b64encode(stream.getvalue()).decode("ascii")


def _prop(p):
    kind, yaw = p["kind"], p.get("yaw", 0)
    # Different stock prop families use different local forward axes.
    model = p.get("model", "").lower()
    if "coffeepot" in model or "props_misc/pot-" in model:kind="teapot"
    elif "bus01" in model:
        kind = "bus"
    elif "ambulance" in model:
        kind, yaw = "ambulance", yaw + 90
    if kind in ("lamp", "barrier"):
        yaw += 90
    return [kind, *p["origin"], yaw, p.get("scale", 1)]


def write(path, boxes, textures, points, props=None, route=None, scene=None):
    """Write an offline HTML file. Points are (label, x, y, yaw[, floor_z]).

    floor_z is the height of the walkable surface, not the viewer's eyes.
    Legacy four-field points start at ground level. Only prop transforms and
    categories are passed to the viewer. The meshes are synthesized offline.
    """
    path = Path(path)
    if not points:
        raise ValueError("The preview needs at least one starting location")
    for point in points:
        if len(point) not in (4, 5):
            raise ValueError(f"Malformed viewpoint {point}")
    names = {}
    geometry = []
    for bounds, faces, mode in boxes:
        if len(bounds) != 6 or len(faces) != 6 or mode not in ("tile", "fit", "atlas"):
            raise ValueError(f"Malformed box {bounds} {faces} {mode}")
        ids = [-1 if face.lower().startswith("tools/") else names.setdefault(face, len(names))
               for face in faces]
        if max(ids) >= 0:
            geometry.append([*bounds, *ids, int(mode == "fit")])
    if not geometry:
        raise ValueError("The preview has no visible faces")
    payload = {
        "boxes": geometry,
        "humanZones": getattr(scene,"human_zones",[]),
        "landmarks": list(__import__('landmarks').facets())+list(__import__('links').ramps())+list(__import__('innovation').facets())+list(__import__('trackside').facets())+list(__import__('dining').facets())+list(__import__('quad').facets())+(list(__import__('quad').banks(scene)) if scene else []),
        "materials": [[name, _png(textures[name]) if name in textures else None]
                      for name in names],
        "points": points,
        "scavenge": __import__('scavenge').config(),
        "props": [_prop(p) for p in (props or ()) if p['kind']!='razorwire'],
        "route": route or [],
    }
    # Names may contain arbitrary text. Keep all literal '<' out of the JSON script.
    data = json.dumps(payload, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    template = Path(__file__).with_suffix(".html").read_text(encoding="utf-8")
    script = "\n".join(Path(__file__).with_name(name).read_text(encoding="utf-8")
                       for name in ("preview_props.js", "preview.js"))
    html = template.replace("/* VIEWER */", script).replace("/* WORLD */", data.replace("<", r"\u003c"))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")
