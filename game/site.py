"""Build a public, script-free arcade index and two self-contained games."""
from pathlib import Path
import argparse, hashlib, json, shutil, subprocess, sys

ROOT=Path(__file__).resolve().parents[1]
GAME=ROOT/'game'

def build(dest,film):
    proof=GAME/'proof'
    screening=json.loads((proof/'screening.json').read_text())
    with film.open('rb') as file:
        if hashlib.file_digest(file,'sha256').hexdigest()!=screening['sha256']:
            raise ValueError('Use the reviewed Sunwake screening copy.')
    dest.mkdir(parents=True,exist_ok=False)
    for name,builder in [('sunwake',GAME/'build.py'),('lumen',GAME/'lumen/build.py')]:
        target=dest/name/'index.html'
        target.parent.mkdir()
        subprocess.run([sys.executable,str(builder),str(target)],check=True)
    fonts=ROOT/'media/fonts'
    for src,name in [(GAME/'arcade.html','index.html'),(proof/'Sunwake.jpg','sunwake.jpg'),
                     (proof/'lumen.jpg','lumen.jpg'),(proof/'replay.jpg','replay.jpg'),
                     (fonts/'anton-400.woff2','anton.woff2'),(fonts/'space-grotesk-700.woff2','space.woff2'),
                     (fonts/'anton-LICENSE.txt','anton-LICENSE.txt'),(fonts/'space-grotesk-LICENSE.txt','space-LICENSE.txt'),
                     (film,'Sunwake-preview.mp4'),(ROOT/'LICENSE','LICENSE')]:
        shutil.copyfile(src,dest/name)
    (dest/'.nojekyll').touch()
    names=sorted(p for p in dest.rglob('*') if p.is_file())
    (dest/'SHA256SUMS').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(dest).as_posix()+'\n' for p in names))

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('dest',type=Path)
    cli.add_argument('film',type=Path)
    args=cli.parse_args()
    build(args.dest,args.film)
