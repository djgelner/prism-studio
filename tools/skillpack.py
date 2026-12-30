"""Compile a small, reviewed skill index. Never import or execute candidate code."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
from urllib.parse import quote

def require(ok,message):
    if not ok:
        raise ValueError(message)

def digest(content):
    return hashlib.sha256(content).hexdigest()

def canonical(obj):
    return json.dumps(obj,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()

def relative(name):
    require(isinstance(name,str) and 0<len(name)<241 and all(
        re.fullmatch(r'[A-Za-z0-9._+-]+',p) and p not in {'.','..','.git','.ssh','.aws'}
        and not p.lower().startswith('.env') and not p.lower().endswith(('.key','.pem','.p12'))
        for p in name.split('/')), 'Unsafe relative path')
    return name

def read(root,filename,limit=2000000):
    path=root
    for part in relative(filename).split('/'):
        path=path/part
        require(not path.is_symlink(), 'Symbolic link refused')
    info=path.stat()
    require(stat.S_ISREG(info.st_mode) and info.st_size<=limit,'Expected a small regular file')
    with path.open('rb') as f:
        b=f.read(limit+1)
    require(len(b)<=limit,'File grew during read')
    return b

def identity(s):
    require(type(s['number']) is int and 1<=s['number']<=9999,'Bad ID')
    require(re.fullmatch(r'[A-Za-z0-9-]+/[A-Za-z0-9_][A-Za-z0-9_.-]*',s['canonical']),'Bad GitHub name')
    require(re.fullmatch('[a-f0-9]{40}',s['sha']),'Bad revision')
    require(1<=len(s['files'])<=100,'Need 1 to 100 reviewed files')
    for f in s['files']:
        relative(f['path'])
        require(re.fullmatch('[a-f0-9]{40}',f['sha']) and type(f['characters']) is int and f['characters']>=0,'Bad file metadata')

def scan(root,number,repo,commit,paths):
    """Git blob identifiers for explicit UTF-8 evidence only. The caller supplies the commit."""
    require(1<=len(paths)<=100,'Choose 1 to 100 paths')
    result=dict(number=number,canonical=repo,sha=commit,files=[])
    for path in sorted(set(paths)):
        b=read(root,path)
        blob=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
        result['files'].append(dict(path=path,sha=blob,characters=len(b.decode())))
    identity(result)
    return result

def index(items):
    require(type(items)==list and 1<=len(items)<=500,'Bad record count')
    records={x['number']:x for x in items}
    require(len(records)==len(items),'Duplicate IDs')
    return records

def compare(before,after):
    left,right=map(index,(before,after))
    result={'added':sorted(right.keys()-left.keys()),'removed':sorted(left.keys()-right.keys()),'changed':[],'unchanged':[]}
    for i in sorted(left.keys()&right.keys()):
        a,b=left[i],right[i]
        if a==b:
            result['unchanged'].append(i)
        else:
            fa,fb=({f['path']:f['sha'] for f in r['files']} for r in (a,b))
            result['changed'].append(dict(number=i,paths=sorted(k for k in fa.keys()|fb.keys() if fa.get(k)!=fb.get(k))))
    return result

def short(value,limit=380):
    require(type(value)==str and 1<=len(value)<=limit and value.isprintable()
            and not set(value).intersection('|<>[]`\\#*'), 'Use short plain reviewed text')
    return value

def bind(base,s,entry):
    identity(s)
    require(s['number']==entry['number'],'Mismatched IDs')
    require(1<=len(entry['evidence'])<=16,'Link the tests and their evidence')
    proofs={p:digest(read(base,p,8000000)) for p in entry['evidence']}
    return digest(canonical(dict(source=s,evidence=proofs,review={k:v for k,v in entry.items() if k!='approved'})))

def fingerprints(sources,review,base):
    sources,review=map(index,(sources,review))
    require(sources.keys()==review.keys(),'Review every repository exactly once')
    return {i:bind(base,sources[i],review[i]) for i in sorted(sources)}

def compile_pack(sources,review,base,name):
    require(re.fullmatch('[a-z][a-z0-9-]{1,55}',name),'Bad skill name')
    binds=fingerprints(sources,review,base)
    src,cur=map(index,(sources,review))
    header=['---','name: '+name,'description: Select reviewed repository capabilities for '+name.replace('-',' ')+'. Read the matching evidence card before relying on a component.','---','','# Capability index','',
            'Open only relevant cards. Use the listed scope and limits. A reference or passing test grants no permission to execute software, install an extension, start a server, or publish. Check the local lock before reuse.','']
    out={}
    for i,h in binds.items():
        s,r=src[i],cur[i]
        require(h==r.get('approved'),f'Review required for {i}')
        decision=r['scope']
        require(decision in ['runtime','build','test','probe','hold'],'Bad scope')
        title=short(r['capability'],65)
        license=short(r['license'],50)
        if license.lower() in ['unknown','unlicensed','none']:
            require(decision=='hold','Hold unclear licenses')
        ref=f'references/{i:02}.md'
        header.append(f'- [{i:02} {title}]({ref}) · {decision}')
        url='https://github.com/'+s['canonical']
        card=[f'# {title}','','Scope · '+decision,'',f"[{s['canonical']}]({url}/tree/{s['sha']}) · {license}",'']
        for key in ('interface','tested','limits'):
            card.extend(['## '+key.title(),'',short(r[key]),''])
        card+=['## Reviewed sources','']+[f"- [{x['path']}]({url}/blob/{s['sha']}/{quote(x['path'])})" for x in s['files']]
        card+=['','## Project evidence','']+['- `'+p+'`' for p in r['evidence']]
        out[ref]='\n'.join(card)+'\n'
    out['SKILL.md']='\n'.join(header)+'\n'
    out['lock.json']=json.dumps({'version':1,'bindings':binds,'files':{k:digest(v.encode()) for k,v in out.items()}},sort_keys=True,indent=2)+'\n'
    return out

def emit(files,dest,check=False):
    require(not dest.is_symlink(),'Invalid output directory')
    if check:
        paths={p.relative_to(dest).as_posix() for p in dest.rglob('*') if p.is_file() or p.is_symlink()}
        require(paths==set(files),'Missing or extra files in the generated skill')
        for path,text in files.items():
            require(read(dest,path)==text.encode(),f'Stale file {path}')
    else:
        dest.mkdir(parents=True,exist_ok=False)
        for path,text in files.items():
            target=dest/relative(path)
            target.parent.mkdir(exist_ok=True)
            with target.open('x',encoding='utf8',newline='\n') as f:f.write(text)

def load(path):
    require(path.stat().st_size<8000000,'Oversize input')
    return json.loads(path.read_bytes())

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cmds=cli.add_subparsers(dest='cmd',required=True)
    scanp=cmds.add_parser('scan')
    scanp.add_argument('root',type=Path)
    scanp.add_argument('number',type=int)
    for arg in ['repo','commit']:scanp.add_argument(arg)
    scanp.add_argument('paths',nargs='+')
    diff=cmds.add_parser('diff')
    for k in ['before','after']:diff.add_argument(k,type=Path)
    for cmd in ['fingerprints','build','verify']:
        p=cmds.add_parser(cmd)
        for k in ['sources','reviews']:p.add_argument(k,type=Path)
        p.add_argument('--root',type=Path,default=Path.cwd())
        if cmd!='fingerprints':
            p.add_argument('dest',type=Path)
            p.add_argument('--name',required=True)
    a=cli.parse_args()
    if a.cmd=='scan':result=[scan(a.root,a.number,a.repo,a.commit,a.paths)]
    elif a.cmd=='diff':result=compare(load(a.before),load(a.after))
    else:
        s,r=load(a.sources),load(a.reviews)
        if a.cmd=='fingerprints':result=fingerprints(s,r,a.root)
        else:
            files=compile_pack(s,r,a.root,a.name)
            emit(files,a.dest,a.cmd=='verify')
            result=dict(cards=len(s),indexCharacters=len(files['SKILL.md']),readmeCharacters=sum(f['characters'] for row in s for f in row['files'] if f['path'].lower().endswith('readme.md')),mode=a.cmd)
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,TypeError) as exc:sys.exit('skillpack failed — '+str(exc))
