# Shared composition contracts

Current `aif:package/composition-contracts@1.3.0` exports
`aif:schema/gate-result@1.3.0` and pins `composition-contracts@1.2.0`.
The gate requires `blocking: true` when `blocking_owner_only` is true.
Version `1.2.0` exports applicability and pins `1.0.0`, which exports
16 shared schemas. The three exact packages coexist and export 18 schemas.
They declare no programs, effects or capabilities.

`lock.json` pins the current package bytes and the first dependency lock.
Each historical lock pins its own payload and dependencies. The installer
imports the closure in dependency order. Old gate `1.2.0` remains available
for saved Runs and packages using the prior contracts.

Classic, Profiled and Fix in this checkout use `1.3.0`. Public UI/UX can
still use `1.2.0`. The same installer makes both available in one authority.
Run the following command once for each authority before compiling these packages:

```sh
python3 tools/install_composition_contracts.py \
  --binary /absolute/path/to/prifly-v0.13.96 \
  --project /absolute/path/to/authority
```

The installer first checks the pinned bytes, then imports the exact dependency closure through native `package import`.
`--check` checks bytes without authority access. Repeated imports are native
idempotent operations. Compile, questionnaire prepare and start never install
this dependency silently. An unavailable dependency remains a refusal.

Private schemas compiled independently in two owners have different exact refs.
Identical schema text does not make these refs equal. Shared external refs give
public component callers and providers one exact type. Copying private schemas
into a consumer is not the supported migration.

The YAML under each package's `schemas/` remains the editable source. Most unused
local aliases do not define public ports in these packages. The
`contract_schema_*` references bind those ports to the native dependency.
`tools/build_composition_contracts.py` regenerates the bundle and lock from these
sources; authoring requires PyYAML 6.0.1. CI checks reproducibility. A changed
published schema requires a new schema version and a new contract package version;
never replace already published bytes under an existing version.

Saved Runs keep their old sealed schemas. Updating the package source does not
migrate a saved Run. New Run preparation exposes the new dependency and build.

Classic/profiled/fix3.0.0 own their parameterised task1.2.0 schema.
It is excluded from this inert export; `contract_schema_task` no longer binds their ports.
Project-owned consumers use `{{schema_task}}` from the installing source owner.
The frozen task1.1.0 export remains available for UI/UX and existing public imports.
Its bytes, manifest digest and dependency closure remain unchanged.
`lock.json.bindings` describes the current external aliases; baseline locks stay frozen.
