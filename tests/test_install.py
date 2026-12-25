import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import install


class Install(unittest.TestCase):
    def setUp(self):
        self.place = tempfile.TemporaryDirectory()
        self.home = Path(self.place.name)
        self.fonts = self.home / ".local/share/fonts/qiyas"
        self.rules = self.home / ".config/fontconfig/conf.d/61-qiyas.conf"

    def tearDown(self):
        self.place.cleanup()

    def run_it(self, *words):
        clean = {key: value for key, value in os.environ.items() if not key.startswith("XDG_")}
        done = subprocess.run([sys.executable, str(ROOT / "install.py"), *words], env={**clean, "HOME": str(self.home)}, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_install_twice_then_undo(self):
        self.run_it()
        self.run_it()
        self.assertEqual(len(list(self.fonts.glob("*.ttf"))), 14)
        self.assertTrue((self.fonts / "OFL.txt").exists() and self.rules.exists())
        other = self.fonts / "theirs.ttf"
        other.write_bytes(b"x")
        self.run_it("undo")
        self.assertEqual([path.name for path in self.fonts.iterdir()], ["theirs.ttf"])
        self.assertFalse(self.rules.exists())

    def test_second_name_leaves_a_sound_font(self):
        for path in (ROOT / "fonts").glob("*.ttf"):
            data = install.prepared(path)
            copy = self.home / path.name
            copy.write_bytes(data)
            before, after = TTFont(path), TTFont(copy, checkChecksums=2)
            for tag in before.reader.keys():
                if tag not in ("name", "head"):
                    self.assertEqual(before.reader[tag], after.reader[tag], f"{path.name} {tag}")
            self.assertEqual(install.checksum(data), install.MAGIC if path.stem.partition("-")[0] in install.STANDS_FOR else install.checksum(path.read_bytes()))
            families = {record.toUnicode() for record in after["name"].names if record.nameID == 1}
            wanted = install.STANDS_FOR.get(path.stem.partition("-")[0])
            self.assertEqual(families, {before["name"].getDebugName(1)} | ({wanted} if wanted else set()))

    def test_rules_name_only_our_fonts(self):
        tree = ElementTree.parse(ROOT / install.RULES)
        used = {family.text for family in tree.iterfind("alias/accept/family")}
        made = {TTFont(path)["name"].getDebugName(1) for path in (ROOT / "fonts").glob("*.ttf")}
        used |= {family.text for family in tree.iterfind("match/edit/string")} - set(install.STANDS_FOR.values())
        self.assertLessEqual(used, made)

    @unittest.skipUnless(shutil.which("fc-match"), "fontconfig is not here")
    def test_other_programs_keep_their_arabic(self):
        self.run_it()
        clean = {key: value for key, value in os.environ.items() if not key.startswith("XDG_")}
        for name in ("Arial", "Times New Roman", "Liberation Serif", "sans-serif", "serif", "monospace"):
            done = subprocess.run(["fc-match", "-s", f"{name}:lang=ar"], env={**clean, "HOME": str(self.home)}, capture_output=True, text=True)
            self.assertFalse(done.stdout.startswith("Qiyas"), name)
        done = subprocess.run(["fc-pattern", "-c", "Liberation Serif"], env={**clean, "HOME": str(self.home)}, capture_output=True, text=True)
        self.assertNotIn("Qiyas", done.stdout)


if __name__ == "__main__":
    unittest.main()
