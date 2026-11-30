from pathlib import Path
import json
import re
import unittest
from zipfile import ZipFile

SITE = Path(__file__).resolve().parents[1]
TOOLKIT = SITE.parent / "toolkit"
PUBLIC = SITE / "public/resources"


class PublicAssets(unittest.TestCase):
    def test_downloads_match_repository(self):
        expected = {"AGENTS.md", "CHECKLIST.md", "PROMPT_LIBRARY_FULL.md"}
        for name in expected:
            self.assertEqual((PUBLIC / name).read_bytes(), (TOOLKIT / name).read_bytes())
        for file in (TOOLKIT / "prompts").glob("*/*-*.md"):
            name = file.name[:3] + ".md"
            expected.add(name)
            self.assertEqual((PUBLIC / name).read_bytes(), file.read_bytes())
        self.assertEqual({p.name for p in PUBLIC.iterdir()}, expected | {"python-starter.zip"})
        self.assertEqual(len(expected), 17)

    def test_archive(self):
        names = {".github/workflows/tests.yml", ".gitignore", "AGENTS.md", "README.md", "pyproject.toml",
                 "requirements-dev.txt", "src/research_example/__init__.py", "tests/test_wavelength.py"}
        with ZipFile(PUBLIC / "python-starter.zip") as archive:
            self.assertEqual(set(archive.namelist()), {"python-starter/" + n for n in names})
            for path in archive.namelist():
                self.assertEqual(archive.read(path), (TOOLKIT / path).read_bytes())

    def test_content_matches_sources(self):
        content = json.loads((SITE / "src/generated/content.json").read_bytes())
        self.assertEqual(content["prompts"], json.loads((TOOLKIT / "prompts.json").read_bytes()))
        items = [i for g in content["checklist"] for i in g["items"]]
        self.assertEqual(len(items), 12)
        self.assertEqual(items, re.findall(r"^- \[ \] (.+)$", (TOOLKIT / "CHECKLIST.md").read_text(), re.M))

    def test_theme_contrast(self):
        css = (SITE / "src/style.css").read_text()
        palettes = re.findall(r":root(?:\[data-theme=[^\]]+\])?\s*\{([^}]+)\}", css)
        self.assertEqual(len(palettes), 2)

        def luminance(value):
            if len(value) == 3:
                value = "".join(v * 2 for v in value)
            rgb = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in rgb]
            return sum(a*b for a, b in zip(linear, (.2126, .7152, .0722)))

        for palette in palettes:
            colors = {k: luminance(v) for k, v in re.findall(r"--([a-z]+):\s*#([a-f0-9]{3,6})", palette)}
            for foreground, minimum in (("text", 4.5), ("muted", 4.5), ("link", 4.5), ("line", 3), ("accent", 3)):
                for background in ("bg", "surface", "tint"):
                    lo, hi = sorted([colors[foreground], colors[background]])
                    self.assertGreaterEqual((hi + .05) / (lo + .05), minimum, (foreground, background))
