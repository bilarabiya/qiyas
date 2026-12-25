from functools import cached_property

import uharfbuzz
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from shapely import make_valid
from shapely.affinity import affine_transform
from shapely.geometry import Polygon
from shapely.ops import unary_union

JOINER = "\u200d"
MARKS = {chr(code) for code in range(0x64B, 0x653)}
ENDS = set("اأإآدذرزوؤةىء")


class Flat(BasePen):
    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.lines = []

    def _moveTo(self, point):
        self.lines.append([point])

    def _lineTo(self, point):
        self.lines[-1].append(point)

    def _qCurveToOne(self, middle, end):
        start = self._getCurrentPoint()
        for step in range(1, 6):
            t = step / 5
            self.lines[-1].append(tuple((1 - t) ** 2 * start[i] + 2 * t * (1 - t) * middle[i] + t * t * end[i] for i in (0, 1)))


class Shapes:
    def __init__(self, path):
        self.font = TTFont(path)
        self.em = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.shaper = uharfbuzz.Font(uharfbuzz.Face(uharfbuzz.Blob.from_file_path(str(path))))
        self.drawn = {}

    @cached_property
    def glyphs(self):
        return self.font.getGlyphSet()

    def glyph(self, number):
        if number not in self.drawn:
            pen = Flat(self.glyphs)
            self.glyphs[self.font.getGlyphName(number)].draw(pen)
            parts = [make_valid(Polygon(line)) for line in pen.lines if len(line) > 2]
            self.drawn[number] = unary_union(parts) if parts else Polygon()
        return self.drawn[number]

    def shape(self, text, script="Arab", direction="rtl"):
        buffer = uharfbuzz.Buffer()
        buffer.add_str(text)
        buffer.script, buffer.direction, buffer.language = script, direction, "ar" if script == "Arab" else "en"
        uharfbuzz.shape(self.shaper, buffer)
        return list(zip(buffer.glyph_infos, buffer.glyph_positions))

    def places(self, text, **how):
        x, placed = 0, []
        for info, position in self.shape(text, **how):
            placed.append((info.codepoint, info.cluster, x + position.x_offset, position.y_offset))
            x += position.x_advance
        return placed, x

    def lay(self, text, zoom=1, **how):
        placed, width = self.places(text, **how)
        zoom *= 1000 / self.em
        parts = {}
        for number, cluster, x, y in placed:
            drawing = self.glyph(number)
            if not drawing.is_empty:
                parts.setdefault(cluster, []).append(affine_transform(drawing, [zoom, 0, 0, zoom, x * zoom, y * zoom]))
        return {cluster: unary_union(each) for cluster, each in parts.items()}, width * zoom


def pieces(word):
    found, last = [[]], None
    for place, letter in enumerate(word):
        if letter not in MARKS and last and (last in ENDS or letter == "ء"):
            found.append([])
        found[-1].append(place)
        if letter not in MARKS and letter != JOINER:
            last = letter
    return found
