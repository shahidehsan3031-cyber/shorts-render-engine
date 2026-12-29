"""Run a project script from any checkout, including Windows PowerShell.

Python:  py scripts/run.py scripts/v3/eval_v3.py renders/frame_match_v3/captain_iter7.png 7
Blender: blender --factory-startup -b --python-exit-code 1 --python scripts/run.py -- --hip scripts/v3/match_captain_v3.py <absolute-output.png>
"""
import ast
import importlib.abc
import importlib.machinery
import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get("RENDER_ROOT", str(REPO / "render_workspace"))).expanduser().resolve()
SCRIPTS = REPO / "scripts"
HIP = False


def local(p):
    return Path(p).as_posix()


def relocate(s):
    if "/workspace/" not in s:
        return s
    old = "/workspace/engine-research/clone"
    exact = [
        (old + "/scripts_v3", SCRIPTS / "v3"),
        (old + "/scripts_v2", SCRIPTS / "v2"),
        (old + "/scripts", SCRIPTS),
        (old + "/ref", REPO / "reference"),
        (old + "/LOOKDEV.md", REPO / "docs" / "LOOKDEV.md"),
        ("/workspace/engine-research/media/frames/liked_pulpsnip_RmxkjitYDWY", REPO / "reference" / "initial"),
    ]
    for n in ("captain", "hangar", "flight", "explosion"):
        exact.append((old + "/renders/frame_match/ref_" + n + ".png", REPO / "reference" / ("ref_" + n + ".png")))
    exact.append((old, WORK))
    for a, b in exact:
        if s == a or s.startswith(a) and (s[len(a)] in "/ " or a.endswith(".png")):
            return local(b) + s[len(a):]
    return s


def configure_hip():
    import bpy
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "HIP"
    prefs.get_devices()
    devices = [d for d in prefs.devices if d.type == "HIP"]
    if not devices:
        raise RuntimeError("No AMD HIP device found. Check the AMD driver, or omit --hip to render on CPU.")
    for d in prefs.devices:
        d.use = d.type == "HIP"
    bpy.context.scene.cycles.device = "GPU"
    print("Cycles HIP:", ", ".join(d.name for d in devices))


class HipRender:
    def __init__(self, original):
        self.original = original

    def __call__(self, *args, **kwargs):
        configure_hip()
        return self.original(*args, **kwargs)


class Rewrite(ast.NodeTransformer):
    def __init__(self):
        self.fstrings = 0

    def visit_Constant(self, node):
        if isinstance(node.value, str):
            node.value = relocate(node.value)
        return node

    def visit_JoinedStr(self, node):
        self.generic_visit(node)
        return node

    def visit_Call(self, node):
        self.generic_visit(node)
        if HIP and isinstance(node.func, ast.Attribute) and ast.unparse(node.func) == "bpy.ops.render.render":
            return ast.copy_location(ast.Call(
                func=ast.Name(id="_handoff_render", ctx=ast.Load()),
                args=node.args, keywords=node.keywords), node)
        return node


def compiled(path):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"), filename=str(path))
    tree = ast.fix_missing_locations(Rewrite().visit(tree))
    return compile(tree, str(path), "exec")


def handoff_render(**kwargs):
    import bpy
    configure_hip()
    return bpy.ops.render.render(**kwargs)


class Loader(importlib.abc.Loader):
    def __init__(self, path):
        self.path = path

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        module.__dict__["_handoff_render"] = handoff_render
        exec(compiled(self.path), module.__dict__)


class Finder(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if "." in fullname:
            return None
        p = SCRIPTS / (fullname + ".py")
        if p.is_file():
            return importlib.util.spec_from_file_location(fullname, str(p), loader=Loader(p))
        return None


def main():
    global HIP
    args = sys.argv[1:]
    if "--" in sys.argv and "bpy" in sys.modules:
        args = sys.argv[sys.argv.index("--") + 1:]
    else:
        try:
            import bpy  # noqa: F401
            if "--" in sys.argv:
                args = sys.argv[sys.argv.index("--") + 1:]
        except ImportError:
            pass
    if args and args[0] == "--hip":
        HIP = True
        args = args[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return
    target = Path(args[0])
    if not target.is_absolute():
        target = REPO / target
    target = target.resolve()
    if not target.is_file():
        raise SystemExit("Script not found: " + str(target))

    rest = []
    for a in args[1:]:
        # Blender and the evaluator run with different working directories.
        if target.name == "eval_v3.py" and not rest and not Path(a).is_absolute():
            a = str(Path(a).resolve())
        rest.append(a)

    WORK.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("RENDER_ROOT", local(WORK))
    if os.environ.get("RENDER_ROOT"):
        os.environ["RENDER_ROOT"] = local(Path(os.environ["RENDER_ROOT"]).expanduser().resolve())
    if target.name == "eval_v3.py" and not os.environ.get("GEMINI_API_KEY"):
        raise SystemExit("Set GEMINI_API_KEY in your environment before scoring.")
    if target.name == "eval_v3.py" and os.environ.get("REFERENCE_FRAME"):
        raise_ref = Path(os.environ["REFERENCE_FRAME"]).expanduser().resolve()
        if not raise_ref.is_file():
            raise SystemExit("REFERENCE_FRAME does not exist: " + str(raise_ref))

    sys.path.insert(0, str(SCRIPTS))
    sys.meta_path.insert(0, Finder())
    sys.argv = [str(target)] + rest

    source_code = compiled(target)
    if target.name == "eval_v3.py" and os.environ.get("REFERENCE_FRAME"):
        tree = ast.parse(target.read_text(encoding="utf-8"), filename=str(target))
        tree = Rewrite().visit(tree)
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "REF_PATH" for t in node.targets):
                node.value = ast.copy_location(ast.Constant(value=local(Path(os.environ["REFERENCE_FRAME"]).expanduser().resolve())), node.value)
        source_code = compile(ast.fix_missing_locations(tree), str(target), "exec")

    exec(source_code, {"__name__": "__main__", "__file__": str(target), "_handoff_render": handoff_render})


if __name__ == "__main__":
    main()
