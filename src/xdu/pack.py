"""One-file VPK for a campaign. Stream data to disk in tree order to avoid
quadratic file copies. Verify the exact bytes before attempting installation.
"""
from collections import defaultdict
from pathlib import Path
from struct import pack
import os,shutil,hashlib,zlib

def n(s):return s.encode('ascii')+b'\0'
def package(root,path,selection=None):
    files=defaultdict(lambda:defaultdict(dict))
    if selection is None:selection=root.rglob('*')
    for f in sorted(selection):
        if not f.is_file():continue
        rel=f.relative_to(root)
        a=rel.suffix.lstrip('.') or ' '
        b=rel.parent.as_posix() if len(rel.parts)>1 else ' '
        files[a][b][rel.stem]=f
    paths=[]
    tree=bytearray()
    pos=0
    for ext,sub in sorted(files.items()):
        tree.extend(n(ext))
        for directory,byname in sorted(sub.items()):
            tree.extend(n(directory))
            for key,f in sorted(byname.items()):
                paths.append(f)
                crc=zlib.crc32(f.read_bytes())
                size=f.stat().st_size
                tree.extend(n(key))
                tree.extend(pack('<IHHIIH',crc,0,0x7fff,pos,size,0xffff))
                pos+=size
            tree.append(0)
        tree.append(0)
    tree.append(0)
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    staging=path.with_suffix('.pending')
    with open(staging,'wb') as fp:
        fp.write(pack('<III',0x55AA1234,1,len(tree)))
        fp.write(tree)
        for f in paths:
            with open(f,'rb') as reader:shutil.copyfileobj(reader,fp,1024**2)
        assert fp.tell()==pos+12+len(tree)
    os.replace(staging,path)
    return len(paths)

