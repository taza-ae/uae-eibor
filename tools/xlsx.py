"""Read the first worksheet of an .xlsx workbook with the standard library only.

Returns rows as lists of cell values (strings), in sheet order. Enough for the plain tables
that the UAE open data portal and the Central Bank of the UAE publish; not a general reader.
"""
import re
import zipfile
import xml.etree.ElementTree as ET

M = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def _col(ref):
    """'C12' -> 2 (zero-based column index)."""
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def _first_sheet_path(z):
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    sheet = wb.find(M + "sheets").find(M + "sheet")
    rid = sheet.get(R + "id")
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    for rel in rels.findall(PR + "Relationship"):
        if rel.get("Id") == rid:
            target = rel.get("Target").lstrip("/")
            return target if target.startswith("xl/") else "xl/" + target
    return "xl/worksheets/sheet1.xml"


def read_rows(path):
    """All rows of the first sheet as lists of strings ('' for an empty cell)."""
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(M + "si"):
                shared.append("".join(t.text or "" for t in si.iter(M + "t")))
        root = ET.fromstring(z.read(_first_sheet_path(z)))
    out = []
    for row in root.iter(M + "row"):
        cells = {}
        for c in row.findall(M + "c"):
            kind = c.get("t")
            if kind == "inlineStr":
                value = "".join(t.text or "" for t in c.iter(M + "t"))
            else:
                v = c.find(M + "v")
                if v is None or v.text is None:
                    continue
                value = shared[int(v.text)] if kind == "s" else v.text
            cells[_col(c.get("r"))] = value
        if cells:
            width = max(cells) + 1
            out.append([cells.get(i, "") for i in range(width)])
    return out
