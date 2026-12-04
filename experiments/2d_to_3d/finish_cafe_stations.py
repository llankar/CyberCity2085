"""Split the cafe's oversized displays into individual gaming stations."""
import argparse
from pathlib import Path

from glb_document import Glb


ROWS = ("gaming_row_n", "gaming_row_s")
INNER_ROWS = ("gaming_nw", "gaming_ne", "gaming_sw", "gaming_se")
COMPONENTS = ("display", "display bezel", "input tray", "monitor foot",
              "monitor stand", "terminal")


def split_gaming_rows(doc, rows=ROWS):
    nodes = doc["nodes"]
    for row in rows:
        group, = [node for node in nodes if node["name"] == f"Occludable_{row}"]
        children = group["children"]
        by_name = {nodes[index]["name"]: index for index in children}
        worktop = nodes[by_name[f"{row} worktop"]]
        center = worktop["translation"][0]
        mesh = doc["meshes"][worktop["mesh"]]
        primitive = mesh["primitives"][0]
        bounds = doc["accessors"][primitive["attributes"]["POSITION"]]
        width = bounds["max"][0] - bounds["min"][0]
        for component in COMPONENTS:
            index = by_name[f"{row} {component}"]
            template = nodes[index]
            for station in range(4):
                position = list(template["translation"])
                position[0] = center + (station - 1.5) * width * .235
                node = {**template, "name": f"{row} {component} station {station + 1}",
                        "translation": position, "scale": [.22, 1, 1]}
                if station == 0:
                    nodes[index] = node
                else:
                    children.append(len(nodes))
                    nodes.append(node)
        keys = sorted(index for name, index in by_name.items() if name.startswith(f"{row} control key"))
        for station, index in enumerate(keys):
            nodes[index]["translation"][0] = center + (station - 1.5) * width * .235
            nodes[index]["scale"] = [.55, 1, 1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--inner-cafe", action="store_true", help="Use the four Inner 11 source rows")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new candidate output path")
    model = Glb(args.source)
    split_gaming_rows(model.doc, INNER_ROWS if args.inner_cafe else ROWS)
    model.save(args.output)
