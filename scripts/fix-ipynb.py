import nbformat
import sys
import re

FRONTMATTER_RE = re.compile(r"^---[\n\s]+title:")
MARKER_HIDDEN = "# source_hidden"
MARKER_SOLUTION = "# solution_hidden"
SEPARATORS    = {"<!-- -->", "<!-- cell -->", ""}   # cells to remove

def process_notebook(nb):
    new_cells = []
    for cell in nb.cells:
        if FRONTMATTER_RE.match(cell.source):
            title = re.search(r"^title:\s*(.+)$", cell.source, re.MULTILINE)
            if title:
                title_str = title.group(1).strip('"').strip("'")
                cell.source = f"# {title_str}\n"
            else:
                print("WARNING: Frontmatter cell found but no title extracted, using default (Untitled)")
                cell.source = "# Untitled\n"
        source = "".join([x.strip() for x in cell.source])
        if (cell.cell_type == "raw") and (cell.source in SEPARATORS):
            continue
        if cell.source.startswith(MARKER_HIDDEN):
            cell.metadata["jupyter"] = {"source_hidden": True}
        if cell.source.startswith(MARKER_SOLUTION):
            cell.metadata["jupyter"] = {"source_hidden": True}
            cell.metadata["cellView"] = "form"
            title_str = "# @title source_hidden"
            source = cell.source.split("\n")
            source = source[0] + "\n" + title_str + "\n" + "\n".join(source[1:])
            cell.source = source
        new_cells.append(cell)
    nb.cells = new_cells
    return nb

with open(sys.argv[1]) as f:
    nb = nbformat.read(f, as_version=4)

nb = process_notebook(nb)

with open(sys.argv[1], "w") as f:
    nbformat.write(nb, f)
