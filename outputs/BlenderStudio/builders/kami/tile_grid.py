"""A single still, camera-accurate render regions. Coordinates use a top-left EXR origin."""
from pathlib import Path
from core import digest,file_hash,frame_ok,read
PAD=64
D=Path(__file__).parent

def regions(w,h,cap=512):
    # Small comparison stills may use one region as the full-frame reference.
    if cap not in (384,512,640,768) or w<320 or h<180:
        raise ValueError('Unsupported detail plate dimensions')
    nx=(w+cap-1)//cap
    ny=(h+cap-1)//cap
    for j in range(ny):
        for i in range(nx):
            l=i*w//nx;r=(i+1)*w//nx
            t=j*h//ny;b=(j+1)*h//ny
            yield [max(0,l-PAD),max(0,t-PAD),min(w,r+PAD),min(h,b+PAD),l,t,r,b]

def identity(req):
    return digest([req['fingerprint'],req['engine'],req['frames'][0],req['width'],req['spp'],
        req['tile'],file_hash(D/'tile_grid.py'),file_hash(D/'tile_expose.py')])

def finished_key(req):
    return digest([identity(req),file_hash(D/'tile_print.py'),file_hash(D/'stage.py')])

def already_finished(spec):
    w=spec['width']
    return frame_ok(Path(spec['output'])/('%04d.png'%spec['frames'][0]),finished_key(spec),w,w*9//16)

def cached(path,signature):
    try:
        manifest=read(path.with_suffix('.json'),{})
        return (manifest.get('key')==signature and path.exists() and path.stat().st_size>32
            and file_hash(path)==manifest.get('sha256'))
    except (ValueError,AttributeError,OSError):
        return False

def box_path(folder,n):
    return folder/f'crop_{n:02d}.exr'

def region_key(base_key,region):
    return digest([base_key,region])
