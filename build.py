import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import uharfbuzz
from fontTools import subset
from fontTools.otlLib.builder import buildCoverage
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import otTables, ttProgram

HERE = Path(__file__).resolve().parent
VERSION = "0.1.0"
EM = 2048
MADE = 3849379200
COPYRIGHT = "Copyright 2026 The Qiyas Project Authors (https://github.com/bilarabiya/qiyas)"
TATWEEL = 0x640
ARABIC_DIGITS = range(0x660, 0x66A)
LATIN_DIGITS = range(0x30, 0x3A)
LATIN_LETTERS = [*range(0x41, 0x5B), *range(0x61, 0x7B)]
STOPS = ".,:;!"
SIGNS = [
    *range(0xA1, 0x180), *range(0x2010, 0x2027),
    0x2030, 0x2032, 0x2033, 0x2039, 0x203A, 0x20AC, 0x2122, 0x2212,
    0x2248, 0x2260, 0x2264, 0x2265, *range(0x391, 0x3CA),
]
ARABIC_ONLY = [
    0x20, 0xA0, 0x60C, 0x61B, 0x61F, *range(0x621, 0x63B),
    *range(0x640, 0x656), *range(0x660, 0x66E), 0x670, 0x671,
]
LEAN = 1 / 3
HINTING = ("DSIG", "STAT", "fpgm", "prep", "cvt ", "gasp", "hdmx", "VDMX", "LTSH", "meta", "FFTM")


class Source:
    def __init__(self, path):
        self.path = path
        self.font = TTFont(path)
        self.em = self.font["head"].unitsPerEm
        self.cmap = self.font.getBestCmap()
        self.glyphs = self.font.getGlyphSet()

    def width(self, glyph):
        return self.font["hmtx"][glyph][0]

    def between_letters(self, sign):
        shaper = uharfbuzz.Font(uharfbuzz.Face(uharfbuzz.Blob.from_file_path(str(self.path))))
        text = uharfbuzz.Buffer()
        text.add_str(f"a{sign}a")
        text.direction, text.script, text.language = "ltr", "Latn", "en"
        uharfbuzz.shape(shaper, text)
        return self.font.getGlyphName(text.glyph_infos[1].codepoint)


class Builder:
    def __init__(self, plan):
        self.plan = plan
        self.letters = Source(HERE / "sources" / plan["letters"])
        self.latin = Source(HERE / "sources" / plan["latin"])
        self.same = plan["letters"] == plan["latin"]
        self.scale = EM * plan["size"]
        self.font = TTFont(self.letters.path, recalcTimestamp=False)
        self.changed = {}
        self.stops = {}

    def resize(self):
        for table in HINTING:
            if table in self.font:
                del self.font[table]
        glyf = self.font["glyf"]
        for glyph in glyf.glyphs.values():
            glyph.expand(glyf)
            if glyph.numberOfContours and hasattr(glyph, "program"):
                glyph.program = ttProgram.Program()
                glyph.program.fromBytecode(b"")
        scale_upem(self.font, round(self.scale))
        self.font["head"].unitsPerEm = EM
        self.cmap = self.font.getBestCmap()
        self.order = list(self.font.getGlyphOrder())

    def outline(self, glyphs, name, matrix):
        record = DecomposingRecordingPen(glyphs)
        glyphs[name].draw(record)
        pen = TTGlyphPen(None)
        record.replay(TransformPen(pen, matrix))
        return pen.glyph()

    def add(self, name, glyph, width):
        glyf = self.font["glyf"]
        if name not in self.order:
            self.order.append(name)
            self.font.setGlyphOrder(self.order)
            glyf.glyphOrder = self.order
        glyf.glyphs[name] = glyph
        glyph.recalcBounds(glyf)
        self.font["hmtx"].metrics[name] = (round(width), getattr(glyph, "xMin", 0) or 0)

    def bring(self, name, source, glyph):
        zoom = self.scale / source.em
        width = source.width(glyph) * zoom
        self.add(name, self.outline(source.glyphs, glyph, (zoom, 0, 0, zoom, 0, 0)), width)

    def tighten_arabic_digits(self):
        widths = {self.font["hmtx"][self.cmap[code]][0] for code in (0x661, 0x665)}
        if len(widths) > 1:
            return
        side = 0.052 * self.scale
        for code in ARABIC_DIGITS:
            name = f"q{code:04X}"
            self.bring(name, self.letters, self.letters.cmap[code])
            glyph = self.font["glyf"][name]
            width = round(glyph.xMax - glyph.xMin + 2 * side)
            glyph.coordinates.translate((round(side - glyph.xMin), 0))
            self.add(name, glyph, width)
            self.changed[code] = name

    def add_missing(self):
        wanted = [code for code in SIGNS if code not in self.cmap]
        if not self.same:
            printed = range(33, 127)
            wanted += [code for code in printed if chr(code).isalnum() or code not in self.cmap]
        for code in wanted:
            if code in self.latin.cmap:
                name = f"q{code:04X}"
                self.bring(name, self.latin, self.latin.cmap[code])
                self.changed[code] = name

    def mirror_quotes(self):
        if self.same:
            return
        opening = self.cmap[0xAB]
        width = self.font["hmtx"][opening][0]
        self.add("q00BB", self.outline(self.font.getGlyphSet(), opening, (-1, 0, 0, 1, width, 0)), width)
        self.changed[0xBB] = "q00BB"

    def fit_digits(self):
        digits = self.plan.get("digits")
        if not digits:
            return
        slot = digits["width"] * EM / 1000
        for code in LATIN_DIGITS:
            glyph = self.latin.cmap[code]
            zoom = self.scale / self.latin.em * digits["size"]
            shift = (slot - self.latin.width(glyph) * zoom) / 2
            name = f"d{code:04X}"
            self.add(name, self.outline(self.latin.glyphs, glyph, (zoom, 0, 0, zoom, shift, 0)), slot)
            self.changed[code] = name

    def add_latin_stops(self):
        for sign in STOPS:
            code = ord(sign)
            glyph = self.latin.between_letters(sign) if self.same else self.latin.cmap[code]
            current = self.changed.get(code, self.cmap.get(code))
            if self.same and glyph == current:
                continue
            name = f"lat{code:04X}"
            self.bring(name, self.latin, glyph)
            self.stops[current] = name

    def add_strokes(self):
        source = self.letters
        glyph = source.cmap[TATWEEL]
        for name, width in (("strokewide", EM / 2), ("strokenarrow", self.plan["stroke"] * EM / 1000)):
            matrix = (width / source.width(glyph), 0, 0, self.scale / source.em, 0, 0)
            self.add(name, self.outline(source.glyphs, glyph, matrix), width)
        self.changed[TATWEEL] = "strokewide"

    def set_spaces(self):
        for code in (0x20, 0xA0):
            if code in self.cmap:
                self.font["hmtx"].metrics[self.cmap[code]] = (self.plan["space"], 0)

    def map_characters(self):
        for table in self.font["cmap"].tables:
            if table.isUnicode():
                for code, name in self.changed.items():
                    if code < 0x10000 or table.format == 12:
                        table.cmap[code] = name
        self.font["maxp"].numGlyphs = len(self.order)
        classes = self.font["GDEF"].table.GlyphClassDef.classDefs
        for name in [*self.changed.values(), "strokenarrow", *self.stops.values()]:
            classes[name] = 1

    def add_lookup(self, kind, table):
        lookups = self.font["GSUB"].table.LookupList
        lookup = otTables.Lookup()
        lookup.LookupType, lookup.LookupFlag = kind, 0
        lookup.SubTable, lookup.SubTableCount = [table], 1
        lookups.Lookup.append(lookup)
        lookups.LookupCount = len(lookups.Lookup)
        return lookups.LookupCount - 1

    def add_swap(self, mapping):
        table = otTables.SingleSubst()
        table.mapping = dict(mapping)
        return self.add_lookup(1, table)

    def add_swap_between(self, before, after, swap):
        ids = {name: number for number, name in enumerate(self.order)}
        table = otTables.ChainContextSubst()
        table.Format = 3
        table.BacktrackCoverage = [buildCoverage(before, ids)]
        table.InputCoverage = [buildCoverage(list(self.stops), ids)]
        table.LookAheadCoverage = [buildCoverage(after, ids)] if after else []
        table.BacktrackGlyphCount = table.InputGlyphCount = 1
        table.LookAheadGlyphCount = len(table.LookAheadCoverage)
        record = otTables.SubstLookupRecord()
        record.SequenceIndex, record.LookupListIndex = 0, swap
        table.SubstLookupRecord, table.SubstCount = [record], 1
        return self.add_lookup(6, table)

    def add_feature(self, lookups):
        features = self.font["GSUB"].table.FeatureList
        record = otTables.FeatureRecord()
        record.FeatureTag = "ccmp"
        record.Feature = otTables.Feature()
        record.Feature.FeatureParams = None
        record.Feature.LookupListIndex = list(lookups)
        record.Feature.LookupCount = len(lookups)
        features.FeatureRecord.append(record)
        features.FeatureCount = len(features.FeatureRecord)
        return features.FeatureCount - 1

    def languages(self):
        for script in self.font["GSUB"].table.ScriptList.ScriptRecord:
            for system in [script.Script.DefaultLangSys, *(r.LangSys for r in script.Script.LangSysRecord)]:
                if system:
                    yield system

    def write_rules(self):
        table = self.font["GSUB"].table
        records = table.FeatureList.FeatureRecord
        rules = [self.add_swap({"strokewide": "strokenarrow"})]
        swap = None
        if self.stops:
            swap = self.add_swap(self.stops)
            name = lambda code: self.changed.get(code, self.cmap.get(code))
            digits = [name(code) for code in LATIN_DIGITS]
            letters = [name(code) for code in LATIN_LETTERS]
            stroke = rules[0]
            rules += [self.add_swap_between(digits, digits, swap), self.add_swap_between(letters, None, swap)]
        present = {number for number, record in enumerate(records) if record.FeatureTag == "ccmp"}
        for number in present:
            records[number].Feature.LookupListIndex += rules
            records[number].Feature.LookupCount = len(records[number].Feature.LookupListIndex)
        added = self.add_feature(rules)
        for system in self.languages():
            if not present & set(system.FeatureIndex):
                system.FeatureIndex.append(added)
                system.FeatureCount = len(system.FeatureIndex)
        if swap is not None and not self.same:
            self.set_latin_script(self.add_feature([stroke, swap]))
        self.sort_features()

    def set_latin_script(self, feature):
        scripts = self.font["GSUB"].table.ScriptList
        found = [record for record in scripts.ScriptRecord if record.ScriptTag == "latn"]
        if not found:
            record = otTables.ScriptRecord()
            record.ScriptTag = "latn"
            record.Script = otTables.Script()
            system = record.Script.DefaultLangSys = otTables.LangSys()
            system.LookupOrder, system.ReqFeatureIndex = None, 0xFFFF
            scripts.ScriptRecord.append(record)
            scripts.ScriptRecord.sort(key=lambda each: each.ScriptTag)
            scripts.ScriptCount = len(scripts.ScriptRecord)
            found = [record]
        for record in found:
            record.Script.LangSysRecord, record.Script.LangSysCount = [], 0
            record.Script.DefaultLangSys.FeatureIndex = [feature]
            record.Script.DefaultLangSys.FeatureCount = 1

    def sort_features(self):
        records = self.font["GSUB"].table.FeatureList.FeatureRecord
        order = sorted(range(len(records)), key=lambda number: records[number].FeatureTag)
        place = {old: new for new, old in enumerate(order)}
        records[:] = [records[number] for number in order]
        for system in self.languages():
            system.FeatureIndex = sorted(place[number] for number in system.FeatureIndex)
            if system.ReqFeatureIndex != 0xFFFF:
                system.ReqFeatureIndex = place[system.ReqFeatureIndex]

    def set_lines(self):
        header, windows = self.font["hhea"], self.font["OS/2"]
        ascent, descent = self.plan["ascent"], self.plan["descent"]
        header.ascent = windows.sTypoAscender = windows.usWinAscent = ascent
        header.descent = windows.sTypoDescender = -descent
        windows.usWinDescent = descent
        header.lineGap = windows.sTypoLineGap = 0
        self.font["post"].underlinePosition = -220
        self.font["post"].underlineThickness = 100

    def build(self):
        self.resize()
        self.tighten_arabic_digits()
        self.add_missing()
        self.mirror_quotes()
        self.fit_digits()
        self.add_latin_stops()
        self.set_spaces()
        self.add_strokes()
        self.map_characters()
        self.write_rules()
        self.set_lines()
        return self.font


def set_names(font, family, bold, italic, owners):
    style = " ".join(word for word, on in (("Bold", bold), ("Italic", italic)) if on) or "Regular"
    postscript = f"{family}-{style}".replace(" ", "")
    table = font["name"]
    kept = {number: table.getDebugName(number) for number in (13, 14)}
    table.names = []
    names = {
        0: ". ".join(owner.rstrip(".") for owner in owners), 1: family, 2: style, 3: f"{VERSION};{postscript}",
        4: f"{family} {style}", 5: f"Version {VERSION}", 6: postscript, **kept,
    }
    for number, text in names.items():
        table.setName(text, number, 3, 1, 0x409)
    windows = font["OS/2"]
    windows.fsSelection &= ~0x61
    windows.fsSelection |= (0x20 if bold else 0) | (1 if italic else 0) | (0 if bold or italic else 0x40)
    windows.usWeightClass = 700 if bold else 400
    font["head"].macStyle = (1 if bold else 0) | (2 if italic else 0)
    font["head"].fontRevision = 0.1
    font["head"].created = font["head"].modified = MADE


def anchors(node, seen):
    if node is None or id(node) in seen:
        return
    seen.add(id(node))
    if isinstance(node, otTables.Anchor):
        yield node
    elif isinstance(node, (list, tuple)):
        for each in node:
            yield from anchors(each, seen)
    elif isinstance(node, dict):
        for each in node.values():
            yield from anchors(each, seen)
    elif hasattr(node, "__dict__"):
        for each in list(vars(node).values()):
            yield from anchors(each, seen)


def lean(font):
    glyf, metrics = font["glyf"], font["hmtx"].metrics
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        if glyph.isComposite():
            for part in glyph.components:
                part.x += round(part.y * LEAN)
        elif glyph.numberOfContours > 0:
            for number, (x, y) in enumerate(glyph.coordinates):
                glyph.coordinates[number] = (round(x + y * LEAN), y)
    for name in font.getGlyphOrder():
        glyf[name].recalcBounds(glyf)
        metrics[name] = (metrics[name][0], getattr(glyf[name], "xMin", 0) or 0)
    font["GPOS"].ensureDecompiled(recurse=True)
    for anchor in anchors(font["GPOS"].table, set()):
        anchor.XCoordinate = round(anchor.XCoordinate + anchor.YCoordinate * LEAN)
        anchor.Format = 1
    font["post"].italicAngle = -18.43
    font["hhea"].caretSlopeRise, font["hhea"].caretSlopeRun = 3, 1


def save_arabic_only(path, target, bold, owners):
    options = subset.Options()
    options.layout_features = ["*"]
    options.hinting = False
    options.notdef_outline = True
    options.name_IDs = ["*"]
    options.recalc_timestamp = False
    font = subset.load_font(str(path), options)
    cutter = subset.Subsetter(options)
    cutter.populate(unicodes=ARABIC_ONLY)
    cutter.subset(font)
    set_names(font, "Qiyas Arabic", bold, False, owners)
    font.save(target)


def make(family, weight, folder):
    plans = json.loads((HERE / "sizes.json").read_text(encoding="utf-8"))
    plan, bold = plans[family][weight], weight == "bold"
    builder = Builder(plan)
    owners = [COPYRIGHT]
    for source in (builder.letters, builder.latin):
        owner = source.font["name"].getDebugName(0)
        if owner not in owners:
            owners.append(owner)
    name = plans[family]["family"]
    stem = folder / name.replace(" ", "")
    font = builder.build()
    set_names(font, name, bold, False, owners)
    upright = Path(f"{stem}-{'Bold' if bold else 'Regular'}.ttf")
    font.save(upright)
    made = [upright]
    slanted = TTFont(upright, recalcTimestamp=False)
    lean(slanted)
    set_names(slanted, name, bold, True, owners)
    made.append(Path(f"{stem}-{'BoldItalic' if bold else 'Italic'}.ttf"))
    slanted.save(made[-1])
    if family == "mubassat":
        made.append(folder / f"QiyasArabic-{'Bold' if bold else 'Regular'}.ttf")
        save_arabic_only(upright, made[-1], bold, owners)
    return [path.name for path in made]


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "fonts"
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(family, weight) for family in ("naskh", "mubassat", "jarida") for weight in ("regular", "bold")]
    with ProcessPoolExecutor() as pool:
        for names in pool.map(make, *zip(*jobs), [folder] * len(jobs)):
            print("\n".join(names))


if __name__ == "__main__":
    main()
