"""Dependency-free PDF writer (valid PDF 1.4, Helvetica).

Used for invoice, credit memo, menu, locations and report downloads so
PDF export works in backend mode, Streamlit mode and offline, with no
pip packages. Lines are plain text; long lines wrap automatically.
"""
import textwrap


def _escape(text):
    return (str(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            .replace("₹", "Rs.").encode("latin-1", "replace").decode("latin-1"))


def make_pdf(title, lines, subtitle=""):
    """Return PDF bytes. lines: list of strings; '' = blank line;
    lines starting with '## ' render bold/large, '--' renders a rule."""
    wrapped = []
    for line in lines:
        line = str(line)
        if line.startswith("## "):
            wrapped.append(("h", line[3:]))
        elif set(line.strip()) <= {"-", "="} and len(line.strip()) >= 3:
            wrapped.append(("rule", ""))
        elif not line.strip():
            wrapped.append(("blank", ""))
        else:
            for part in textwrap.wrap(line, width=92) or [""]:
                wrapped.append(("t", part))

    per_page = 46
    pages = [wrapped[i:i + per_page] for i in range(0, max(1, len(wrapped)), per_page)] or [[]]

    objects = []  # list of bytes, object number = index + 1

    def add(body):
        objects.append(body if isinstance(body, bytes) else body.encode("latin-1", "replace"))
        return len(objects)

    font_regular = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    page_ids = []
    for page_no, page_lines in enumerate(pages, 1):
        stream = ["BT", "/F2 17 Tf", "48 792 Td", f"({_escape(title)}) Tj", "ET"]
        if subtitle:
            stream += ["BT", "/F1 10 Tf", "48 774 Td", f"({_escape(subtitle)}) Tj", "ET"]
        y = 748
        for kind, text in page_lines:
            if kind == "blank":
                y -= 8
                continue
            if kind == "rule":
                stream.append(f"0.85 0.16 0.16 RG 1.4 w 48 {y + 4} m 547 {y + 4} l S")
                y -= 12
                continue
            if kind == "h":
                stream += ["BT", "/F2 12.5 Tf", f"48 {y} Td", f"({_escape(text)}) Tj", "ET"]
                y -= 19
            else:
                stream += ["BT", "/F1 10.5 Tf", f"48 {y} Td", f"({_escape(text)}) Tj", "ET"]
                y -= 15
        stream += ["BT", "/F1 8.5 Tf", "48 36 Td",
                   f"(Cluck & Crust - Crispy Outside. Juicy Inside.   Page {page_no} of {len(pages)}) Tj", "ET"]
        content = "\n".join(stream).encode("latin-1", "replace")
        content_id = add(b"<< /Length " + str(len(content)).encode() + b" >>\nstream\n"
                         + content + b"\nendstream")
        page_ids.append((content_id, page_no))

    kids = []
    pages_id_placeholder = len(objects) + len(page_ids) + 1
    for content_id, _ in page_ids:
        kids.append(add(
            f"<< /Type /Page /Parent {pages_id_placeholder} 0 R /MediaBox [0 0 595 842] "
            f"/Contents {content_id} 0 R /Resources << /Font << /F1 {font_regular} 0 R "
            f"/F2 {font_bold} 0 R >> >> >>"))
    pages_id = add(f"<< /Type /Pages /Kids [{' '.join(str(k) + ' 0 R' for k in kids)}] "
                   f"/Count {len(kids)} >>")
    assert pages_id == pages_id_placeholder
    catalog_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n".encode()
    out += b"0000000000 65535 f \n"
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n").encode()
    return bytes(out)
