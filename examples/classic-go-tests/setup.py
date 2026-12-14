"""Install a separate Classic launch using the worker from the reviewed Core commit."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import yaml


CORE = "86e54bfac963aa64be2a0eb851b8c4b88a001a43"
NAME = "classic-go-tests"
SOURCE = Path(__file__).resolve().parent / NAME


def classic_heavy(repository, source):
    # Core replaces each named resource as a whole. The outer extension wins
    # over its layers, and the last layer wins over earlier ones.
    if not isinstance(source, str) or not source or Path(source).is_absolute():
        raise ValueError("Expected a relative packages.aif-classic.source")
    folder = (repository / source).resolve()
    if not folder.is_relative_to((repository / ".prifly").resolve()) or not folder.is_dir():
        raise ValueError(f"Expected a Classic folder inside .prifly: {source}")
    extension = folder / "extend.yaml"
    if not extension.exists():
        return None
    base = yaml.safe_load(extension.read_bytes()) or {}
    heavy = base.get("resources", {}).get("heavy")
    if heavy is not None:
        return heavy
    for name in reversed(base.get("layers", [])):
        path = (folder / name).resolve()
        if Path(name).is_absolute() or not path.is_relative_to(repository.resolve()):
            raise ValueError(f"Layer outside the project: {name}")
        layer = yaml.safe_load(path.read_bytes())
        heavy = layer.get("resources", {}).get("heavy")
        if heavy is not None:
            return heavy
    return None


def setup(binary, repository, core):
    capabilities = json.loads(subprocess.check_output([binary, "capabilities", "--json"]))
    if not any("test_offload_admission" in p.get("capabilities", []) for p in capabilities.get("profiles", [])):
        print("No test_offload_admission. Use the existing aif-classic launch.")
        return
    project = repository / ".prifly/project.yaml"
    text = project.read_text()
    profile = yaml.safe_load(text)
    if "aif-classic" not in profile["packages"]:
        raise ValueError("Install aif-classic first")
    folder = project.parent / "workflows" / NAME
    if folder.exists() or NAME in profile["packages"] or NAME in profile["launches"]:
        raise ValueError(f"Refusing to overwrite {NAME}")
    # Preserve existing project declarations and comments.
    entries = {
        "packages": {"source": f".prifly/workflows/{NAME}"},
        "launches": {"kind": "workflow", "title": "Classic with Core Go tests",
                     "description": "Test an approved public Core snapshot before verify.",
                     "workflow": f".prifly/workflows/{NAME}/workflow.yaml"},
    }
    lines = text.splitlines(keepends=True)
    for key, mapping in yaml.compose(text, Loader=yaml.SafeLoader).value:
        if key.value in entries:
            if mapping.flow_style:
                raise ValueError(f"Expected a block mapping for {key.value} in project.yaml")
            entry = entries[key.value]
            profile[key.value][NAME] = entry
            mark = mapping.start_mark
            lines[mark.line] = " " * mark.column + f"{NAME}: {json.dumps(entry)}\n" + lines[mark.line]
    text = "".join(lines)
    if yaml.safe_load(text) != profile:
        raise ValueError("Could not preserve the existing project profile")

    heavy = classic_heavy(repository, profile["packages"]["aif-classic"].get("source"))
    folder.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        target = Path(temp) / NAME
        shutil.copytree(SOURCE, target, ignore=shutil.ignore_patterns("__pycache__"))
        if heavy:
            extension = target / "extend.yaml"
            options = yaml.safe_load(extension.read_text())
            merged = {**heavy}
            for key in ("stages", "offload_stages"):
                merged[key] = list(dict.fromkeys([*heavy.get(key, []), "tests"]))
            options["resources"]["heavy"] = merged
            extension.write_text(yaml.safe_dump(options, sort_keys=False))
        for module in ("worker", "remote", "snapshot"):
            name = f"prifly_colab_{module}.py"
            data = subprocess.check_output(["git", "--no-replace-objects", "-C", core,
                                            "show", f"{CORE}:scripts/{name}"])
            (target / "project/files" / name).write_bytes(data)
        staged = Path(temp) / "project.yaml"
        staged.write_text(text)
        shutil.copymode(project, staged)
        target.rename(folder)
        try:
            staged.replace(project)
        except OSError:
            folder.rename(target)
            raise
    print(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--core", required=True, type=Path)
    setup(**vars(parser.parse_args()))
