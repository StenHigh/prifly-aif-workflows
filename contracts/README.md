# Shared composition contracts

`aif:package/composition-contracts@2.0.0` contains the 17 current shared schemas. It has no package dependencies, programs or effects.

Install it once in each project authority before compiling Classic, Profiled, Fix or UI/UX. Use the installer from the same checkout as the workflow packages.

```sh
python3 -B tools/install_composition_contracts.py \
  --binary /absolute/path/to/prifly-v0.13.98 \
  --project /absolute/path/to/authority
```

The installer checks the bundle against `lock.json`, then imports it with Pri-Fly. Use `--check` to check the bytes without accessing a project authority. Prepare and start expect the exact dependency to be present.

Each provider declares shared schemas through `contract_schema_*` references in its `workflow.yaml`. The generator reads the matching definitions from the provider's `schemas/` directory and checks their IDs and versions. A consumer can reference a schema another provider supplies. Other local schemas stay in their workflow package.

Use PyYAML 6.0.1 and run `python3 -B tools/build_composition_contracts.py --check` to verify the bundle and lock. Change a published schema's version when its definition changes.

Classic, Profiled and Fix keep their own task schema with a project-selected description limit. Public UI/UX uses the shared `aif-product:schema/review-task@1.0.0`. The [Fix example](../examples/fix-uiux/README.md) transfers the original task bytes into that type and preserves the task digest.
