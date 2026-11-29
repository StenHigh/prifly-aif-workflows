# Shared composition contracts

`aif:package/composition-contracts@2.0.0` contains the 17 current shared schemas. It has no package dependencies, programs or effects.

Install it once in each project authority before compiling Classic, Profiled, Fix or UI/UX. Use the installer from the same checkout as the workflow packages.

```sh
python3 -B tools/install_composition_contracts.py \
  --binary /absolute/path/to/prifly-v0.13.98 \
  --project /absolute/path/to/authority
```

The installer checks the bundle against `lock.json`, then imports it with Pri-Fly. Use `--check` to check the bytes without accessing a project authority. Prepare and start expect the exact dependency to be present.

Each provider's `schemas/` directory contains the editable definitions. `tools/build_composition_contracts.py` builds the bundle and its lock from the current schema sources. Use PyYAML 6.0.1 and run with `--check` to verify the generated files. Change a published schema's version when its definition changes.

Classic, Profiled and Fix keep their own task schema with a project-selected description limit. Public UI/UX uses the shared `aif-product:schema/review-task@1.0.0`. The [Fix example](../examples/fix-uiux/README.md) transfers the original task bytes into that type and preserves the task digest.
