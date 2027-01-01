"""Validate the radar's default static image and accessible project text."""
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = {"svg": "http://www.w3.org/2000/svg"}
PROJECTS = ("KisanHub", "Gen AI", "Online Voting System", "Visitor Management System")


class RadarTests(unittest.TestCase):
    def test_static_svg_has_no_motion(self):
        root = ET.parse(ROOT / "ashish-radar-static.svg").getroot()
        elements = [node.tag.rsplit("}", 1)[-1] for node in root.iter()]
        self.assertFalse(any(name.startswith("animate") or name == "set" for name in elements))
        self.assertNotRegex((ROOT / "ashish-radar-static.svg").read_text(),
                            r"(?i)@keyframes|animation\s*:")

    def test_direct_svg_accessible_text(self):
        for file in ("ashish-radar-static.svg", "ashish-radar-v4.svg"):
            with self.subTest(file=file):
                root = ET.parse(ROOT / file).getroot()
                self.assertEqual(root.attrib.get("role"), "img")
                references = root.attrib.get("aria-labelledby", "").split()
                title = root.find("svg:title", NS)
                description = root.find("svg:desc", NS)
                self.assertIsNotNone(title)
                self.assertIsNotNone(description)
                self.assertEqual(references, [title.attrib["id"], description.attrib["id"]])
                for project in PROJECTS:
                    self.assertIn(project, description.text)

    def test_readme_embeds_only_static_radar_and_has_text(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn('src="./ashish-radar-static.svg"', readme)
        self.assertNotIn('src="./ashish-radar-v4.svg"', readme)
        alt = re.search(r'<img[^>]+alt="([^"]+)"', readme).group(1)
        for project in PROJECTS:
            self.assertIn(project, alt)
            self.assertIn(f"- **{project}**:", readme)
        self.assertIn("[Optional: open the animated radar (continuous motion)](./ashish-radar-v4.svg)", readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
