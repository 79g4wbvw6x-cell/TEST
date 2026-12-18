# Impose un livret A5 (pages dans l'ordre de lecture) sur des feuilles A4 paysage,
# pour une impression recto verso, retournement sur le bord court, puis pliage et agrafage au centre.
import sys
from pypdf import PdfReader, PdfWriter, PageObject, Transformation
src, out = sys.argv[1], sys.argv[2]
r = PdfReader(src); pages = list(r.pages); n = len(pages)
assert n % 4 == 0, f"{n} pages : il faut un multiple de 4"
W, H = 841.89, 595.28  # A4 paysage, en points
pw = float(pages[0].mediabox.width)
w = PdfWriter()
def sheet(left, right):
    s = PageObject.create_blank_page(width=W, height=H)
    for k, idx in enumerate((left, right)):
        s.merge_transformed_page(pages[idx - 1], Transformation().translate(tx=k * W / 2 + (W / 2 - pw) / 2, ty=0))
    w.add_page(s)
for i in range(n // 4):
    sheet(n - 2 * i, 2 * i + 1)        # recto de la feuille
    sheet(2 * i + 2, n - 2 * i - 1)    # verso de la feuille
w.write(out)
print(f"imposé : {n} pages A5 → {n // 4} feuilles A4 ({n // 2} faces)")
