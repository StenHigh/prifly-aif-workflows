"""The explicit schema dependency refuses altered, undeclared and linked bytes."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_composition_contracts as generator
import install_composition_contracts as installer
class PinnedContractsTest(unittest.TestCase):
 def test_every_manifest_component_and_payload_is_pinned(self):
  lock=installer.verify_bundle();manifest=json.loads((ROOT/'contracts/bundle/prifly.package.json').read_text())
  self.assertEqual(manifest['dependencies'],[])
  self.assertEqual(manifest['requested_capabilities'],[])
  exported={component['ref']['id']+'@'+component['ref']['version'] for component in manifest['components']}
  self.assertEqual(exported, {ref for package in lock['bindings'].values() for ref in package.values()})
  self.assertNotIn('aif:schema/task@1.1.0',exported)
  for c in manifest['components']:
   self.assertEqual(c['kind'],'schema');self.assertEqual(c['ref']['digest'],lock['files'][c['path']])
 def mutated(self,change):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory);shutil.copytree(ROOT/'contracts',root/'contracts');change(root/'contracts/bundle')
   with self.assertRaises(ValueError):installer.verify_bundle(root)
 def test_changed_schema_is_rejected(self):
  def change(root):
   p=next((root/'schemas').glob('*.json'));p.write_bytes(p.read_bytes()+b' ')
  self.mutated(change)
 def test_undeclared_file_is_rejected(self):self.mutated(lambda root:(root/'extra').write_text('unexpected'))
 def test_symlink_is_rejected(self):self.mutated(lambda root:(root/'linked').symlink_to('prifly.package.json'))


class GeneratedContractsTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for package in generator.PACKAGES:
            source = ROOT / package
            target = self.root / package
            shutil.copytree(source / "schemas", target / "schemas")
            shutil.copy(source / "workflow.yaml", target)
            if (source / "compile-parameters.yaml").exists():
                shutil.copy(source / "compile-parameters.yaml", target)

    def test_private_schema_does_not_change_the_bundle_or_lock(self):
        private = self.root / "aif-fix/schemas/test-private.yaml"
        private.write_text("id: fixture:schema/private\nversion: 1.0.0\ntype: object\n")
        files, lock = generator.build(self.root)
        published = ROOT / "contracts/bundle"
        self.assertEqual(files, {p.relative_to(published).as_posix(): p.read_bytes()
                                 for p in published.rglob("*") if p.is_file()})
        self.assertEqual(lock, (ROOT / "contracts/lock.json").read_bytes())

    def test_local_definition_must_match_the_declared_version(self):
        schema = self.root / "aif-classic/schemas/challenge-findings.yaml"
        schema.write_text("id: aif:schema/challenge-findings\nversion: 99.0.0\ntype: object\n")
        with self.assertRaisesRegex(ValueError, "challenge-findings"):
            generator.build(self.root)

    def test_reference_with_no_remaining_provider_is_rejected(self):
        (self.root / "aif-classic/schemas/challenge-findings.yaml").unlink()
        with self.assertRaisesRegex(ValueError, "challenge-findings"):
            generator.build(self.root)

    def test_compile_parameterized_schema_cannot_be_shared(self):
        manifest = self.root / "aif-classic/workflow.yaml"
        manifest.write_text(json.dumps({"package": {"references": {"contract_schema_task": "aif:schema/task@1.2.0"}}}))
        with self.assertRaisesRegex(ValueError, "compile-parameterized"):
            generator.build(self.root)


if __name__=='__main__':unittest.main()
