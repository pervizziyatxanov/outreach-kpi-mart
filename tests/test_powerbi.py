"""Check the source project offline. Desktop refresh and DAX evaluation are separate."""
import base64
import json
import re
import unittest
import zlib

from build_model import BI, MODEL, ROOT, model


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class PowerBIProject(unittest.TestCase):
    def test_embedded_export_and_query_sources_match(self):
        database = read(MODEL)
        self.assertEqual(database, model(), "Rebuild the semantic model with python build_model.py")
        m = "\n".join(database["model"]["expressions"][0]["expression"])
        payload = m.split("Binary.FromText(", 1)[1].split(", BinaryEncoding.Base64", 1)[0]
        raw = zlib.decompress(base64.b64decode("".join(re.findall(r'"([^"]+)"', payload))), -15)
        self.assertEqual(raw, (ROOT / "data/channel_export.csv").read_bytes())

    def test_visual_references_and_page_order(self):
        report = BI / read(BI / "Outreach.pbip")["artifacts"][0]["report"]["path"]
        reference = read(report / "definition.pbir")["datasetReference"]["byPath"]["path"]
        self.assertEqual((report / reference).resolve(), MODEL.parent.resolve())
        pages = report / "definition/pages"
        order = read(pages / "pages.json")["pageOrder"]
        self.assertEqual(len(order), 4)
        tables = {t["name"]: t for t in read(MODEL)["model"]["tables"]}
        for page in order:
            self.assertEqual(read(pages / page / "page.json")["name"], page)
            visuals = list((pages / page).glob("visuals/*/visual.json"))
            self.assertGreaterEqual(len(visuals), 5)
            for path in visuals:
                visual = read(path)["visual"]
                if visual["visualType"] == "textbox":
                    continue
                for role in visual["query"]["queryState"].values():
                    for projection in role["projections"]:
                        kind, field = next(iter(projection["field"].items()))
                        table = tables[field["Expression"]["SourceRef"]["Entity"]]
                        keys = {c["name"] for c in table[kind.lower() + "s"]}
                        self.assertIn(field["Property"], keys, str(path))


if __name__ == "__main__":
    unittest.main()
