import json
import random
import sys
import unittest
from itertools import product
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path[:0] = [str(HERE), str(ROOT)]
import build
from shapes import ENDS, JOINER, MARKS, Shapes, pieces

FONTS = ROOT / "fonts"
PLANS = json.loads((ROOT / "sizes.json").read_text(encoding="utf-8"))
LETTERS = "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءأإآؤئ"
SIGNS = "“”‘’…–—•±×é%&*+=@#«»،؛؟٪٫٬ﷺﷲ﴾﴿ٱپچژگڤ"
WORDS = (HERE / "words.txt").read_text(encoding="utf-8").split()
KNOWN = {"QiyasMubassat-Regular": {"أك"}}


def uprights():
    for family, weight in product(PLANS, ("regular", "bold")):
        name = PLANS[family]["family"].replace(" ", "") + "-" + weight.capitalize()
        yield name, PLANS[family][weight]


def distances(drawn, groups):
    whole = [build_union([drawn[place] for place in group if place in drawn]) for group in groups]
    return [one.distance(two) for one, two in zip(whole, whole[1:])]


def build_union(parts):
    from shapely.ops import unary_union

    return unary_union(parts)


class Fonts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pairs = {}
        for name, plan in uprights():
            ours, source = Shapes(FONTS / f"{name}.ttf"), Shapes(ROOT / "sources" / plan["letters"])
            one, two = ours.lay("ب")[0][0].bounds, source.lay("ب")[0][0].bounds
            cls.pairs[name] = (ours, source, (one[2] - one[0]) / (two[2] - two[0]))

    def test_letters_keep_the_proportions_their_designer_gave_them(self):
        for name, (ours, source, zoom) in self.pairs.items():
            for letter in LETTERS:
                for text in (letter, letter + JOINER, JOINER + letter + JOINER, JOINER + letter):
                    if (text[-1] == JOINER and letter in ENDS) or (text[0] == JOINER and letter == "ء"):
                        continue
                    place = text.index(letter)
                    one, two = ours.lay(text)[0][place].bounds, source.lay(text, zoom)[0][place].bounds
                    with self.subTest(font=name, letter=text):
                        self.assertAlmostEqual((one[2] - one[0]) / (two[2] - two[0]), 1, delta=0.05)
                        self.assertAlmostEqual((one[3] - one[1]) / (two[3] - two[1]), 1, delta=0.05)

    def spacing(self, name, word):
        ours, source, zoom = self.pairs[name]
        groups = pieces(word)
        mine, theirs = ours.lay(word)[0], source.lay(word, zoom)[0]
        for group, now, before in zip(groups, distances(mine, groups), distances(theirs, groups)):
            if before >= 8:
                self.assertGreaterEqual(now, 8, "touching")
            self.assertAlmostEqual(now, before, delta=35)
        for group in groups:
            letters = [place for place in group if place in mine and word[place] not in MARKS and word[place] != JOINER]
            for one, two in zip(letters, letters[1:]):
                if theirs[one].distance(theirs[two]) <= 1:
                    self.assertLessEqual(mine[one].distance(mine[two]), 1, "not joined")

    def test_every_two_letters_join_or_stay_apart_as_drawn(self):
        for name in self.pairs:
            for one, two in product(LETTERS, LETTERS):
                if one + two in KNOWN.get(name, ()):
                    continue
                with self.subTest(font=name, pair=one + two):
                    self.spacing(name, one + two)

    def test_common_words(self):
        for name in self.pairs:
            for word in WORDS[:1500]:
                if any(known in word for known in KNOWN.get(name, ())):
                    continue
                with self.subTest(font=name, word=word):
                    self.spacing(name, word)

    def test_marks_do_not_fall_on_letters(self):
        for name, (ours, source, zoom) in self.pairs.items():
            for letter, mark in product("بجعسلا", MARKS):
                word = f"ب{letter}{mark}"
                mine, theirs = ours.lay(word)[0], source.lay(word, zoom)[0]
                if 2 in mine and 2 in theirs and not any(theirs[2].intersection(theirs[n]).area > 60 for n in theirs if n != 2):
                    with self.subTest(font=name, word=word):
                        self.assertFalse(any(mine[2].intersection(mine[n]).area > 60 for n in mine if n != 2))

    def test_digits_share_one_size_and_never_touch(self):
        for name, (ours, _, _) in self.pairs.items():
            space = ours.font["hmtx"][ours.cmap[32]][0] * 1000 / ours.em
            for digits, script in (("0123456789", "Latn"), ("٠١٢٣٤٥٦٧٨٩", "Arab")):
                for one, two in product(digits, digits):
                    drawn = ours.lay(one + two, script=script, direction="ltr")[0]
                    gap = drawn[1].bounds[0] - drawn[0].bounds[2]
                    with self.subTest(font=name, number=one + two):
                        self.assertGreater(gap, 12)
                        self.assertLess(gap, space * (1.35 if "٠" in one + two else 1))
            heights = [ours.lay(digit, script="Latn", direction="ltr")[0][0].bounds[3] for digit in "0123456789"]
            self.assertLess(max(heights) / min(heights), 1.06, name)

    def test_the_dot_in_a_number_is_the_same_everywhere(self):
        for name, (ours, _, _) in self.pairs.items():
            for sign in ".,:":
                seen = {
                    tuple(round(edge) for edge in ours.glyph(ours.shape(f"5{sign}5", script=script, direction=direction)[1][0].codepoint).bounds)
                    for script, direction in (("Arab", "rtl"), ("Arab", "ltr"), ("Latn", "ltr"))
                }
                with self.subTest(font=name, sign=sign):
                    self.assertEqual(len(seen), 1)

    def test_brackets_and_quotes_mirror_each_other(self):
        for name, (ours, _, _) in self.pairs.items():
            for one, two in ("()", "[]", "{}", "«»", "<>"):
                a, b = (ours.glyph(ours.font.getGlyphID(ours.cmap[ord(sign)])).bounds for sign in (one, two))
                with self.subTest(font=name, signs=one + two):
                    self.assertAlmostEqual(a[1], b[1], delta=8)
                    self.assertAlmostEqual(a[3], b[3], delta=8)
                    self.assertAlmostEqual(a[2] - a[0], b[2] - b[0], delta=8)

    def test_no_sign_is_missing(self):
        for name, (ours, _, _) in self.pairs.items():
            self.assertEqual([sign for sign in SIGNS if ord(sign) not in ours.cmap], [], name)

    def test_italic_is_the_same_text_leaning(self):
        words = random.Random(1).sample(WORDS, 600) + ["بِسْمِ", "مُحَمَّدٌ", "الرَّحْمَٰنِ", "يُعَلِّمُ", "كُلُّهُمْ", "إِنَّ", "طَالِبٌ", "1.250", "«نص»"]
        for name, (ours, _, _) in self.pairs.items():
            slanted = Shapes(FONTS / (name.replace("-Regular", "-Italic").replace("-Bold", "-BoldItalic") + ".ttf"))
            for word in words:
                (one, width), (two, leaning) = ours.places(word), slanted.places(word)
                with self.subTest(font=name, word=word):
                    self.assertAlmostEqual(width, leaning, delta=0.01 * ours.em)
                    self.assertEqual([each[0] for each in one], [each[0] for each in two])
                    moved = [(b[2] - leaning) - (a[2] - width) - a[3] * build.LEAN for a, b in zip(one, two)]
                    self.assertLess(max(moved) - min(moved), 0.01 * ours.em)

    def test_lines_are_as_tall_as_in_word(self):
        for name, plan in uprights():
            for style in (name, name.replace("-Regular", "-Italic").replace("-Bold", "-BoldItalic")):
                font = TTFont(FONTS / f"{style}.ttf")
                self.assertEqual((font["hhea"].ascent, -font["hhea"].descent, font["hhea"].lineGap), (plan["ascent"], plan["descent"], 0), style)

    def test_released_fonts_carry_our_names_and_all_owners(self):
        theirs = ("Traditional", "Simplified", "Sakkal", "Amiri-", "Noto Naskh")
        for path in FONTS.glob("*.ttf"):
            names = TTFont(path)["name"]
            for record in names.names:
                if record.nameID != 0:
                    self.assertFalse(any(word in record.toUnicode() for word in theirs), f"{path.name} {record.toUnicode()}")
            self.assertIn("Qiyas Project", names.getDebugName(0))
            self.assertRegex(names.getDebugName(0), "Amiri Project|Noto Project")
            self.assertIn("Open Font License", names.getDebugName(13))

    def test_the_arabic_only_font_stays_the_smallest(self):
        for weight in ("Regular", "Bold"):
            self.assertLess((FONTS / f"QiyasArabic-{weight}.ttf").stat().st_size, 32000)


if __name__ == "__main__":
    unittest.main()
