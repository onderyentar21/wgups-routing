# CSV loaders – only using the built-in csv library, no external imports.
import csv
from pathlib import Path

def load_packages(csv_path: str, hash_table):

    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(f"[DATA MISSING] Check file path: {p}")

    with p.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or not row[0].strip().isdigit():

                continue
            pkg_id = int(row[0])
            address = row[1].strip()
            city = row[2].strip()

            zip_code = row[4].strip()
            deadline = row[5].strip()
            weight = row[6].strip()
            hash_table.insert(pkg_id, address, deadline, city, zip_code, weight, "At Hub", None)


def load_distance_matrix(csv_path: str):

    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(f"[DATA MISSING] Check file path: {p}")

    def to_float(cell: str):
        s = (cell or "").strip().lower()
        s = s.replace("mi", "").replace(",", "")
        if s in ("", "-", "—", "n/a"):
            return None
        try:
            return float(s)
        except ValueError:
            return None

    with p.open(newline="", encoding="utf-8-sig") as f:
        rows_raw = [r for r in csv.reader(f) if any(c.strip() for c in r)]

    # 1)here I try to find potential Header
    header_idx = None
    for i, r in enumerate(rows_raw):
        numeric_like = sum(1 for c in r[1:] if to_float(c) is not None or c.strip() == "")
        if len(r) >= 3 and numeric_like >= 1:
            header_idx = i
            break
    if header_idx is None:
        raise ValueError("Could not locate header row in distances.csv")

    header = rows_raw[header_idx]
    header_locs = [h.strip() for h in header[1:] if h.strip() != ""]


    body = rows_raw[header_idx + 1:]
    row_names = []
    matrix_rows = []

    for r in body:
        name = (r[0] if r else "").strip()
        if not name:
            continue
        row_names.append(name)
        vals = []
        cells = r[1:]
        for c in cells:
            v = to_float(c)
            vals.append(0.0 if v is None else float(v))
        matrix_rows.append(vals)


    if len(header_locs) >= 5:
        locations = header_locs
        n = len(locations)
        fixed = []
        for vals in matrix_rows:
            vals = (vals + [0.0] * n)[:n]
            fixed.append(vals)
        matrix = fixed[:n]
        while len(matrix) < n:
            matrix.append([0.0] * n)
    else:

        locations = row_names
        n = len(locations)

        matrix = []
        for vals in matrix_rows:
            vals = (vals + [0.0] * n)[:n]
            matrix.append(vals)
        matrix = matrix[:n]
        while len(matrix) < n:
            matrix.append([0.0] * n)


    for i in range(n):
        for j in range(n):
            if i == j:
                matrix[i][j] = 0.0
            else:
                a, b = matrix[i][j], matrix[j][i] if j < len(matrix) and i < len(matrix[j]) else 0.0
                if a == 0.0 and b != 0.0:
                    matrix[i][j] = b
                elif b == 0.0 and a != 0.0:
                    matrix[j][i] = a

    return locations, matrix

def build_location_indexer(locations):

    import re

    def norm_dir(s: str) -> str:
        s = s.lower()
        s = s.replace("south", "s").replace("north", "n").replace("east", "e").replace("west", "w")
        s = s.replace("  ", " ")
        return s

    def clean_addr_line(s: str) -> str:

        s = s.strip()

        parts = s.split("\n")
        last = parts[-1].strip()

        last = last.split(",")[0].strip()

        last = norm_dir(re.sub(r"[^0-9a-zA-Z\s]", " ", last))
        last = re.sub(r"\s+", " ", last).strip()
        return last


    loc_keys = []
    for i, loc in enumerate(locations):
        full_norm = norm_dir(re.sub(r"[^0-9a-zA-Z\s]", " ", loc.lower()))
        full_norm = re.sub(r"\s+", " ", full_norm).strip()

        name_norm = norm_dir(re.sub(r"[^0-9a-zA-Z\s]", " ", loc.split("\n")[0].lower()))
        name_norm = re.sub(r"\s+", " ", name_norm).strip()

        addr_norm = clean_addr_line(loc)

        tokens = set(full_norm.split()) | set(name_norm.split()) | set(addr_norm.split())
        loc_keys.append((i, full_norm, name_norm, addr_norm, tokens))

    def normalize_pkg_addr(address: str) -> tuple[str, set]:
        import re
        pre = (address or "").split(",")[0].strip()
        pre = norm_dir(re.sub(r"[^0-9a-zA-Z\s]", " ", pre.lower()))
        pre = re.sub(r"\s+", " ", pre).strip()
        toks = set(pre.split())
        return pre, toks

    def index_for(address: str) -> int:
        pre, toks = normalize_pkg_addr(address)


        for i, _, _, addr_norm, _ in loc_keys:
            if pre == addr_norm:
                return i


        for i, full_norm, name_norm, addr_norm, _ in loc_keys:
            if pre in full_norm or pre in name_norm or pre in addr_norm:
                return i


        best_i, best_score = None, 0.0
        for i, full_norm, name_norm, addr_norm, ltoks in loc_keys:
            inter = len(toks & ltoks)
            union = len(toks | ltoks) or 1
            score = inter / union
            if score > best_score:
                best_score, best_i = score, i

        if best_i is not None and best_score >= 0.34:
            return best_i


        raise KeyError(f"Address not found in locations: '{address}' (best_score={best_score:.2f})")

    return index_for