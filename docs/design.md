# Qiyas (قياس): free fonts that take the space of Word's Arabic fonts

## Why

Most Arabic Word files ask for Traditional Arabic, Simplified Arabic or Sakkal Majalla. None of them is free, so a Linux system shows another font. Lines break elsewhere, tables grow and pages are added. For Latin text this was solved long ago by Liberation, Carlito and Caladea. We found nothing like them for these three Arabic fonts.

## What was measured

1. 131 public Arabic Word files. 101 of them hold a page count written by Word that agrees with the page breaks stored in the file. They have 1,244 pages.
2. The widths of the letters in Microsoft's fonts, read from the width lists of public PDF files. Outlines were not read and nothing was copied from those fonts.
3. The Arabic letters in Times New Roman and Arial have the widths of Simplified Arabic, in both weights, in every shape we could compare except a few rare ones with too few examples.

## How the fonts are made

1. The whole original font is kept, with every rule its designer wrote. One size is chosen for all letters, so that ordinary text takes the length it takes in Word. An earlier attempt gave each letter its exact width. It bent the letters and was dropped.
2. The line height, the word space and the width of the stretching stroke are those of the font being replaced.
3. A stop, comma or colon between digits takes its Latin form, so 1.250 looks the same in every direction.
4. In Qiyas Jarida the Latin digits have the width Word gives them, because years in narrow table cells were breaking into two lines.
5. The stretching stroke is mapped to a wide glyph and exchanged for the narrow one when a person types it. LibreOffice then rarely adds strokes of its own, which come out of a PDF as stray letters.
6. Italic is the upright font leaning by one third to the right, with the marks moved to match. Word does the same: in its PDF files the slant is 0.333 and the widths do not change.

## How programs find them

1. Programs that use fontconfig follow `61-qiyas.conf`. In LibreOffice, AbiWord and Calligra Words it also puts the Arabic letters of Qiyas Mubassat behind Liberation Serif and Liberation Sans, which already stand for Times New Roman and Arial. Other programs are left alone, because many web pages ask for Arial and their Arabic would change.
2. ONLYOFFICE does not follow fontconfig. It accepts a replacement only when a family name inside the font matches. The released fonts do not carry those names. The installer adds the name to the copy on the person's own computer.
3. For letters a font does not have, ONLYOFFICE takes them from the smallest font file that has them. Qiyas Arabic is a small copy of Qiyas Mubassat with Arabic letters only, made for that.

## Results

Difference in pages from Word, before and after:

1. LibreOffice 26.8.3, 1,244 pages: 113 to 56. Files with the exact count: 50 to 66 of 101. Files more than a tenth away: 37 to 17.
2. By main font in LibreOffice: Traditional Arabic 51 to 13 of 387, Simplified Arabic 11 to 10 of 190, Sakkal Majalla 13 to 8 of 41, Times New Roman 6 to 3 of 32, Arial 3 to 0 of 9.
3. AbiWord 3.0.8, 92 files: 217 to 54 of 579.
4. Calligra 26.12, 95 files: 577 to 574 of 604. It computes line height in its own way, so the letters are right and the page count is not.
5. ONLYOFFICE 10: five files looked at on the screen, pages not counted.

The sizes were chosen while looking at these files, so other files may differ a little.

## Known gaps

1. Qiyas Jarida has the letters of Amiri. It takes the space of Sakkal Majalla but does not look like it.
2. In Qiyas Mubassat regular, أ before ك sits 8 thousandths too far, as in the original font.
3. In a few words with stacked letters, about 1 in 70, the italic is up to 0.6% of the letter size wider or narrower than the upright.
