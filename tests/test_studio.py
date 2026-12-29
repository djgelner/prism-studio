"""Offline checkout checks. No Chromium, external packages or network required."""
import hashlib
import json
import re
import tempfile
import unittest
import wave
from pathlib import Path

import studio

ROOT = Path(__file__).resolve().parents[1]


class StudioTests(unittest.TestCase):
    def test_sample_assets(self):
        for name, (seconds, _) in studio.SCENES.items():
            with self.subTest(name=name):
                self.assertEqual(studio.read_recipe(name)['scene'], name)
                self.assertTrue((ROOT / 'src' / (name + '.js')).is_file())
                with wave.open(str(ROOT / 'media' / (name + '.wav'))) as audio:
                    self.assertEqual(audio.getnframes(), seconds * audio.getframerate())
                    self.assertEqual(audio.getsampwidth(), 2)
                    self.assertEqual(audio.getnchannels(), 2)
        self.assertEqual(studio.read_recipe(ROOT / 'production/wild-light.json')['petals'], 9)

    def test_reject_invalid_recipe(self):
        with tempfile.TemporaryDirectory() as folder:
            p = Path(folder) / 'brief.json'
            for bad in [{'scene':'../other'}, {'seed':True}, {'accent':'red'},
                        {'title':'text\nwith control'}, {'petals':6}, {'source':'other'}]:
                with self.subTest(bad=bad):
                    p.write_text(json.dumps({**studio.read_recipe('bloom'), **bad}))
                    with self.assertRaises(ValueError):
                        studio.read_recipe(p)

    def test_registry_and_skill(self):
        rows = json.loads((ROOT / 'review/registry.json').read_text())
        self.assertEqual([row['id'] for row in rows], list(range(1, 21)))
        self.assertEqual(sum(row['decision'] == 'worker' for row in rows), 6)
        skill = (ROOT / '.agents/skills/prism-studio/SKILL.md').read_text()
        self.assertIn('name: prism-studio', skill)

    def test_vendor_snapshots(self):
        for name in ('rea', 'manim'):
            source = ROOT / 'workers/vision' / name
            for entry in json.loads((source / 'sources.json').read_text()):
                data = (source / 'vendor' / entry['stored']).read_bytes()
                self.assertEqual(hashlib.sha256(data).hexdigest(), entry['stored_sha256'])

    def test_local_doc_links(self):
        roots = ['*.md', 'docs/*.md', 'workers/*/README.md', 'review/*/*.md', '.agents/skills/*/SKILL.md']
        for path in (p for pattern in roots for p in ROOT.glob(pattern)):
            name = path.relative_to(ROOT)
            for link in re.findall(r'\]\(([^)\s]+)\)', path.read_text()):
                if link.startswith(('#', 'https:', 'http:', 'mailto:')):
                    continue
                target = path.parent / link.split('#')[0]
                self.assertTrue(target.exists(), f'{name} links to missing {link}')
