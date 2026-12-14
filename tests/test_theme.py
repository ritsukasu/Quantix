import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = (ROOT / "assets" / "styles.css").read_text()
PY = [
    p
    for p in (ROOT / "quantix").rglob("*.py")
    if p.name not in {"theme.py", "mascot.py"} and "seed" not in p.name and "migrations" not in p.parts
]


def _root_vars() -> dict[str, str]:
    block = re.search(r":root\s*\{(.*?)\}", CSS, re.S).group(1)
    return dict(re.findall(r"(--[\w-]+):\s*([^;]+);", block))


def test_chart_hex_match_css_tokens():
    from quantix import theme

    tokens = _root_vars()
    assert tokens["--ink"].lower() == theme.CHART_INK
    assert tokens["--green"].lower() == theme.CHART_GREEN
    assert tokens["--ink"].lower() == theme.THEME_COLOR


def test_theme_variables_exist_in_css():
    from quantix import theme

    tokens = _root_vars()
    for name, value in vars(theme).items():
        match = re.fullmatch(r"var\((--[\w-]+)\)", value) if isinstance(value, str) else None
        if match:
            assert match.group(1) in tokens, f"{name} -> {match.group(1)} missing in :root"


def test_no_stray_hex_literals_in_python():
    hits = []
    for path in PY:
        for n, line in enumerate(path.read_text().splitlines(), 1):
            if re.search(r"[\"']#[0-9a-fA-F]{3,8}[\"']", line):
                hits.append(f"{path.relative_to(ROOT)}:{n}")
    assert not hits, "use quantix.theme constants: " + ", ".join(hits)
