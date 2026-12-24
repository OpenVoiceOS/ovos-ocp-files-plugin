#!/usr/bin/env python3
"""Compare the tables, lists and imports in the pages with the source.

The source is read as text and AST. The package is never imported.
"""
import ast
import builtins
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / "ovos_ocp_files_plugin"
failures = []


def check(what, documented, source):
    print(f"compared {what}: {len(source)} item(s)")
    if documented != source:
        failures.append(f"{what}\n  pages:  {documented}\n  source: {source}")


def tree(name):
    return ast.parse((PKG / name).read_text(encoding="utf-8"))


def page(name):
    return (ROOT / name).read_text(encoding="utf-8")


def rows(name, first_header):
    """Body rows of the table whose first header cell is `first_header`."""
    lines = page(name).splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"| {first_header} |"))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def ticks(text):
    return re.findall(r"`([^`]+)`", text)


def assigned(node, name):
    """Value of the assignment to `name` inside `node`."""
    return next(n.value for n in ast.walk(node) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))


def defined(node, name):
    return next(n for n in ast.walk(node)
                if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and n.name == name)


plugin = tree("plugin.py")
meta_fn = defined(plugin, "extract_metadata")

# video extensions
listed = page("docs/extraction.md").split("## Video files")[1].split("The match is")[0]
check("video extensions", ticks(listed.split("extensions gets")[1])[1:],
      ast.literal_eval(assigned(meta_fn, "video_ext")))

# result keys: the dict literal, then each plain assignment to meta[...]
keys = [k.value for k in assigned(meta_fn, "meta").keys]
for node in ast.walk(meta_fn):
    if isinstance(node, ast.Assign):
        for target in node.targets:
            if isinstance(target, ast.Subscript) and target.value.id == "meta":
                if target.slice.value not in keys:
                    keys.append(target.slice.value)
check("result keys", sorted(ticks(r[0])[0] for r in rows("docs/extraction.md", "Key")), sorted(keys))

# result key -> tag names that the plugin reads, in order
reads = {}
for node in ast.walk(meta_fn):
    if (isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Subscript)
            and isinstance(node.value, ast.Subscript) and isinstance(node.value.value, ast.Attribute)):
        reads.setdefault(node.targets[0].slice.value, []).append(node.value.value.attr)


def field_map(module, cls):
    return ast.literal_eval(assigned(defined(tree(module), cls), "FIELD_MAP").args[0])


aliases = assigned(tree("formats/id3v2.py"), "ID3v2FrameAliases")
id3 = {k.attr: ast.literal_eval(v.args[0]) for k, v in zip(aliases.keys, aliases.values)}
id3v1 = {t.attr for n in ast.walk(defined(tree("formats/id3v1.py"), "ID3v1Fields"))
         if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Attribute)}
maps = [id3["v22"], id3["v23"], id3["v24"], None, field_map("formats/mp4.py", "MP4Tags"),
        field_map("formats/wave.py", "RIFFTags"), id3v1]

expected = []
for key, tags in reads.items():
    for tag in tags:
        row = [key]
        for fields in maps:
            if fields is None:  # Vorbis comments keep the common name
                row.append(tag)
            elif isinstance(fields, set):
                row.append(tag if tag in fields else "none")
            else:
                row.append(fields.get(tag, "none"))
        expected.append(row)
documented = [[ticks(r[0])[0]] + [c.strip("`") for c in r[1:]] for r in rows("docs/formats.md", "Result key")]
check("tag table", sorted(documented), sorted(expected))

# MP4 brands and codecs
brands = next(n for n in ast.walk(defined(tree("api.py"), "determine_format"))
              if isinstance(n, ast.Tuple) and all(isinstance(e, ast.Constant) and isinstance(e.value, bytes)
                                                  for e in n.elts))
mp4_row = next(r for r in rows("docs/formats.md", "Format") if r[0] == "MP4")
check("MP4 brands", ticks(mp4_row[1])[1:], [e.value.decode() for e in brands.elts])
codecs = [n.comparators[0].value for n in ast.walk(defined(tree("formats/mp4.py"), "MP4StreamInfo"))
          if isinstance(n, ast.Compare) and isinstance(n.left, ast.Name) and n.left.id == "codec"]
codec_line = next(l for l in page("docs/formats.md").splitlines() if "audio codec must be" in l)
check("MP4 codecs", ticks(codec_line.split(".")[0]), codecs)

# stream extractor id and entry point
sei = ast.literal_eval(next(n for n in ast.walk(defined(plugin, "supported_seis"))
                            if isinstance(n, ast.Return)).value)
step = next(l for l in page("docs/extraction.md").splitlines() if "stream extractor id" in l)
check("stream extractor id", [s.removesuffix("//") for s in ticks(step.split(". The plugin")[0])[1:]], sei)

project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
(group, entries), = project["entry-points"].items()
(name, target), = entries.items()
line = next(l for l in page("docs/extraction.md").splitlines() if "entry point group" in l)
check("entry point", ticks(line.split(" entry point group")[0]), [target.split(":")[1], name, group])
check("install line", re.findall(r"^uv pip install --prerelease=allow (\S+)$", page("README.md"), re.M),
      [project["name"]])

# public functions, exceptions and the reader version
exported = lambda module: ast.literal_eval(assigned(tree(module), "__all__"))
check("functions", sorted(ticks(r[0])[0].split("(")[0] for r in rows("docs/python.md", "Function")),
      sorted(exported("api.py")))
check("exceptions", sorted(ticks(r[0])[0] for r in rows("docs/python.md", "Exception")),
      sorted(e for e in exported("exceptions.py") if not e.endswith("Warning")))
version = ast.literal_eval(assigned(tree("__about__.py"), "__version__"))
check("reader version", re.findall(r"`ovos_ocp_files_plugin.__version__` is `([^`]+)`", page("docs/python.md")),
      [version])

# every python block parses, uses only names that it binds, and imports only names that the source defines
public = {"ovos_ocp_files_plugin": set(exported("api.py")) | set(exported("exceptions.py")),
          "ovos_ocp_files_plugin.plugin": {n.name for n in plugin.body if isinstance(n, ast.ClassDef)}}
for md in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
    for block in re.findall(r"^```python\n(.*?)^```", md.read_text(encoding="utf-8"), re.M | re.S):
        nodes = list(ast.walk(ast.parse(block)))
        bound = set(dir(builtins))
        bound |= {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
        bound |= {(a.asname or a.name).split(".")[0] for n in nodes
                  if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
        used = sorted({n.id for n in nodes if isinstance(n, ast.Name)})
        check(f"names in {md.name}", [n for n in used if n in bound], used)
        for node in nodes:
            if isinstance(node, ast.ImportFrom):
                wanted = [a.name for a in node.names]
                check(f"imports in {md.name}",
                      [w for w in wanted if w in public.get(node.module, ())], wanted)

for failure in failures:
    print(f"DIFF {failure}")
print(f"differences: {len(failures)}")
sys.exit(1 if failures else 0)
