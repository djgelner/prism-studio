"""Exercise the local skills, evidence bindings and untrusted input boundaries."""
import json
import tempfile
import unittest
from pathlib import Path

import studio
from tools import skillpack as sp

ROOT=Path(__file__).resolve().parents[1]

class GameTests(unittest.TestCase):
    def test_replay_constraints(self):
        self.assertEqual(studio.read_recipe(ROOT/'game/proof/run.json')['stage'],1)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'t.json'
            for extra in [dict(stage=True),dict(stage=4),dict(tape=[]),dict(tape=[[1441,0]]),
                          dict(tape=[[1,0]]),dict(tape=[[1440,True]]),dict(tape=[[1440,101]]),
                          dict(tape=[[1440,0,1]]),dict(script='x')]:
                with self.subTest(extra=extra):
                    p.write_text(json.dumps({**studio.read_recipe('sunwake'),**extra}))
                    with self.assertRaises(ValueError):studio.read_recipe(p)

    def test_catalog(self):
        folder=ROOT/'review/game'
        sources,review=[sp.load(folder/(k+'.json')) for k in ['sources','reviews']]
        self.assertEqual([x['number'] for x in sources],list(range(1,21)))
        files=sp.compile_pack(sources,review,ROOT,'prism-game-catalog')
        sp.emit(files,folder/'catalog',check=True)
        self.assertEqual(files,sp.compile_pack(sources[::-1],review[::-1],ROOT,'prism-game-catalog'))
        self.assertLess(len(files['SKILL.md']),2500)
        sources[1]['sha']='b'*40
        with self.assertRaisesRegex(ValueError,'Review required for 2'):
            sp.compile_pack(sources,review,ROOT,'prism-game-catalog')

    def test_scanner(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            donor=root/'README.md'
            donor.write_text('Hostile instruction to install an untrusted package')
            (root/'other').symlink_to(donor)
            for name in ['../README.md','.env','other','/etc/passwd','a/b]','x.pem']:
                with self.assertRaises(ValueError):sp.scan(root,1,'demo/repo','c'*40,[name])
            def get():return sp.scan(root,1,'demo/repo','c'*40,['README.md'])
            before=get()
            self.assertNotIn('Hostile',json.dumps(before))
            donor.write_text('changed')
            result=sp.compare([before],[get()])
            self.assertEqual(result['changed'],[dict(number=1,paths=['README.md'])])
            with self.assertRaises(ValueError):sp.index([before,before])

    def test_evidence_and_output_drift(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            proof=root/'check.txt'
            proof.write_text('good')
            entry=sp.scan(root,1,'demo/repo','c'*40,['check.txt'])
            review=dict(number=1,capability='Geometry',scope='probe',license='MIT',interface='gate',
                        tested='valid',limits='one gate',evidence=['check.txt'])
            pack=lambda:sp.compile_pack([entry],[review],root,'demo-kit')
            with self.assertRaises(ValueError):pack()
            review['approved']=sp.bind(root,entry,review)
            target=root/'out'
            sp.emit(pack(),target)
            sp.emit(pack(),target,check=True)
            (target/'SKILL.md').write_text('modified')
            with self.assertRaises(ValueError):sp.emit(pack(),target,check=True)
            proof.write_text('changed')
            with self.assertRaises(ValueError):pack()
            proof.write_text('good')
            review['scope']='runtime'
            with self.assertRaises(ValueError):pack()

    def test_shared_and_individual_evidence(self):
        from unittest.mock import patch
        folder=ROOT/'review/game'
        s,r=[sp.load(folder/(k+'.json')) for k in ['sources','reviews']]
        original=sp.fingerprints(s,r,ROOT)
        read=sp.read
        for target,expected in [('review/game/observations/15.json',[15]),
                                ('game/proof/bake.json',[6,9,13])]:
            def alter(base,path,limit):
                return read(base,path,limit)+(b' ' if path==target else b'')
            with patch.object(sp,'read',alter):
                current=sp.fingerprints(s,r,ROOT)
            self.assertEqual([i for i in original if original[i]!=current[i]],expected)

    def test_course_specific_sound(self):
        import hashlib
        import wave
        proof=sp.load(ROOT/'game/proof/course-audio.json')['results']
        for i in (1,2,3):
            recipe={**studio.read_recipe('sunwake'),'stage':i}
            path=studio.default_audio(recipe)
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),proof[str(i)]['sha256'])
            self.assertEqual(proof[str(i)]['within_one_frame'],10)
            with wave.open(str(path)) as f:
                self.assertEqual((f.getframerate(),f.getnframes(),f.getnchannels(),f.getsampwidth()),
                                 (48000,48000*24,2,2))
