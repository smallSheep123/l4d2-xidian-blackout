"""Generate a network dictionary from engine precache names. No client filenames."""
import io,zipfile
from pathlib import Path

def pak(s,path,textures,models=None):
    stream=io.BytesIO()
    seed=Path(__file__).resolve().parents[1]/'build/engine-names.zip'
    if not seed.is_file():seed=seed.with_name('engine.bsp')
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_STORED) as archive:
        if models:
            for name,data in sorted(models.items()):
                archive.writestr(zipfile.ZipInfo(name),data)
        if not seed.is_file():
            if models:raise FileNotFoundError('Missing build/engine-names.zip for embedded models')
            return b'PK\x05\x06'+bytes(18)
        names=[('maps/'+path.name).encode(),('maps/'+path.stem+'.nav').encode()]
        allowed=set(b'player npc music physics weapons ambient animation level doors ui vehicles buttons plats common items triggers'.split())
        with zipfile.ZipFile(seed) as source:
            for value in source.read('stringtable_dictionary.dct').split(b'\0'):
                if not value.isascii() or b':' in value or b'..' in value:continue
                key=value.lower().replace(b'\\',b'/').lstrip(b'@#()^*>')
                if key.startswith(b'scenes/') and key.endswith(b'.vcd'):names.append(value)
                if key.endswith((b'.wav',b'.mp3')) and key.split(b'/')[0] in allowed:names.append(value)
                if key.startswith(b'models/') and key.endswith(b'.mdl'):names.append(value)
        if len(names)<34000:
            if models:raise ValueError('Incomplete dictionary for embedded models')
            return b'PK\x05\x06'+bytes(18)
        names.extend(sorted({p['model'].encode() for p in s.props}))
        names.extend(sorted(m.encode() for m in (ent.get('model','') for ent in s.entities) if m))
        names.extend(sorted(('materials/'+m+'.vmt').encode() for m in textures))
        if models:names.extend(k.encode() for k in sorted(models) if k.endswith(('.mdl','.vmt')))
        archive.writestr(zipfile.ZipInfo('stringtable_dictionary.dct'),b'\0'.join(dict.fromkeys(names))+b'\0')
    return stream.getvalue()

