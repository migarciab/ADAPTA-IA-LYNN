from pathlib import Path
import hashlib, json, re

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "lynn"
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    lines = (BASE / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    expected = {}
    for line in lines:
        sha, name = line.split("  ", 1)
        assert re.fullmatch(r"[0-9a-f]{64}", sha), name
        assert name not in expected, name
        assert (BASE / name).is_file() and digest(BASE / name) == sha, name
        expected[name] = sha
    actual = {p.relative_to(BASE).as_posix() for p in BASE.rglob("*") if p.is_file()}
    assert actual == set(expected) | {"SHA256SUMS.txt"}, actual.symmetric_difference(set(expected) | {"SHA256SUMS.txt"})
    manifest = json.loads((BASE / "MANIFEST.json").read_text(encoding="utf-8"))
    for item in manifest["files"]:
        p = BASE / item["path"]
        assert p.stat().st_size == item["bytes"] and digest(p) == item["sha256"], item["path"]
    manuals = list((BASE / "CONOCIMIENTO/MANUALES_CANDIDATOS").glob("*/MANUAL.md"))
    assert len(manuals) == manifest["manuals"] == 31
    for p in BASE.rglob("*.json"):
        json.loads(p.read_text(encoding="utf-8"))
    catalog = json.loads((BASE / "CONOCIMIENTO/CATALOGO_CAPACIDADES_127.json").read_text(encoding="utf-8"))
    assert len(catalog) == len({item["id"] for item in catalog}) == manifest["capabilities"] == 127
    for item in catalog:
        loc = item["localizador_actual"]
        assert digest(BASE / loc["archivo"]) == loc["sha256"], item["id"]
    for name in ["BIENVENIDA_LYNN.png", "MENU_LYNN.png"]:
        assert digest(ROOT / "assets" / name) == digest(BASE / name)
    for p in (ROOT / "assets/iconos").glob("*.png"):
        matches = list(BASE.rglob(p.name))
        assert any(digest(q) == digest(p) for q in matches), p.name
    for p in [ROOT / "README.md", ROOT / "LICENSE.md", ROOT / "CHANGELOG.md", ROOT / "SECURITY.md", * (ROOT / "docs").glob("*.md")]:
        for target in re.findall(r"\[[^\]\n]*\]\(([^()]+)\)|src=\"([^\"]+)\"", p.read_text(encoding="utf-8")):
            link = next(s for s in target if s)
            if link.startswith(("http:", "https:", "#")) or link.endswith("/releases") or (p == ROOT / "README.md" and link in {"../../releases", "../../discussions", "../../issues", "../../issues/new"}):
                continue
            assert (p.parent / link.split("#")[0].split("?")[0]).exists(), (p, link)
    print(f"OK: {len(actual)} archivos originales, {len(expected)} hashes, {len(manifest['files'])} entradas de manifiesto, {len(manuals)} manuales, 127 capacidades y sus localizadores, JSON, recursos originales y enlaces locales.")
if __name__ == "__main__":
    main()
