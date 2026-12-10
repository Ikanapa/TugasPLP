import sys
from pathlib import Path
import tree_sitter_python as tspython
from tree_sitter import Language, Parser, Query, QueryCursor

PY = Language(tspython.language())
parser = Parser(PY)

# Query Fitur 1: Mencari komentar TODO atau FIXME
Q_TODO = Query(PY, '((comment) @c (#match? @c "TODO|FIXME"))')

# Query Fitur 2: Mencari definisi fungsi beserta namanya
Q_FUNGSI = Query(PY, '(function_definition name: (identifier) @nama) @fungsi')

# Folder yang dilewati saat memindai repositori besar
ABAIKAN_FOLDER = {"venv", ".venv", ".git", "node_modules", "__pycache__"}


def cari_node_error_pertama(node):
    """Mencari node pertama yang berstatus is_error atau is_missing secara rekursif (DFS)."""
    if node.is_error or node.is_missing:
        return node
    for child in node.children:
        hasil = cari_node_error_pertama(child)
        if hasil is not None:
            return hasil
    return None


def cek_file(path: Path):
    kode = path.read_bytes()
    tree = parser.parse(kode)

    # Fitur 1: Komentar TODO / FIXME
    captures_todo = QueryCursor(Q_TODO).captures(tree.root_node).get("c", [])
    for node in captures_todo:
        baris = node.start_point[0] + 1
        teks = node.text.decode(errors="replace").strip()
        print(f"[TODO/FIXME] {path}:{baris}: {teks}")

    # Fitur 2: Fungsi yang panjangnya lebih dari 30 baris
    matches_fungsi = QueryCursor(Q_FUNGSI).matches(tree.root_node)
    for _, cap in matches_fungsi:
        node_fungsi = cap["fungsi"][0]
        node_nama = cap["nama"][0]

        baris_mulai = node_fungsi.start_point[0] + 1
        baris_selesai = node_fungsi.end_point[0] + 1
        jumlah_baris = baris_selesai - baris_mulai + 1

        if jumlah_baris > 30:
            nama_fungsi = node_nama.text.decode(errors="replace")
            print(f"[FUNGSI PANJANG] {path}:{baris_mulai}: fungsi '{nama_fungsi}' ({jumlah_baris} baris)")

    # Fitur 3: File yang pohon sintaksnya mengandung error
    if tree.root_node.has_error:
        node_err = cari_node_error_pertama(tree.root_node)
        if node_err is not None:
            baris_err = node_err.start_point[0] + 1
            kolom_err = node_err.start_point[1]
            jenis_err = "MISSING" if node_err.is_missing else "ERROR"
            print(f"[SYNTAX ERROR] {path}:{baris_err}:{kolom_err}: ditemukan node {jenis_err} ({node_err.type})")
        else:
            print(f"[SYNTAX ERROR] {path}: pohon mengandung error")


def main():
    if len(sys.argv) < 2:
        print("Penggunaan: python cek.py <folder>")
        sys.exit(1)

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"Folder tidak ditemukan: {target}")
        sys.exit(1)

    for path in sorted(target.rglob("*.py")):
        if any(bagian in ABAIKAN_FOLDER for bagian in path.parts):
            continue
        cek_file(path)


if __name__ == "__main__":
    main()
