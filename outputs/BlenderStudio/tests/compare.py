"""Read-only image comparison, using the Python bundled with Blender 5.3. Writes JSON to stdout."""
import json
from pathlib import Path
import sys
import numpy as np
import OpenImageIO as oiio

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'tools'))
from core import ROOT, file_hash, label, read


def get(name):
    folder=ROOT/'reports'/label('validation/'+name+'.blend')
    report=read(folder/read(folder/'render-proof.json')['report'])
    frame=next(f for f in report['frames'] if f['frame']==1 and f['state']=='rendered')
    path=ROOT/frame['path']
    if (report['errors'] or file_hash(path)!=frame['sha256']
            or not any('(OptiX)' in v for v in report['runtime']['trace_devices'])):
        raise RuntimeError('Missing, changed or non-OptiX proof')
    pixels=oiio.ImageBuf(str(path)).get_pixels(oiio.UINT8)
    return report,frame,pixels


def stats(report,frame):
    m=report['metrics']
    return dict(id=report['id'],scene=report['file'],image=frame['path'],image_sha256=frame['sha256'],
                source_bytes=sum(i['size'] for i in report['files']),
                source_meshes=m['meshes'],unique_triangles=m['unique_triangles'],
                evaluated_visible_triangles=m['evaluated_visible_triangles'],
                duplicate_meshes=m['duplicate_meshes'],load_s=m['load_s'],render_with_write_s=frame['seconds'],
                process_peak_mib=m['rss_peak_mib'],gpu_board_delta_mib=m['board_delta_mib'])


if __name__=='__main__':
    a,fa,x=get('independent')
    b,fb,y=get('shared')
    if x.shape!=y.shape or x.shape!=(640,960,3) or not all(a[k]==b[k] for k in ('settings','build','dimensions')):
        raise RuntimeError('Mismatched presets, versions or sizes')
    d=np.abs(x.astype(np.int16)-y.astype(np.int16))
    s1,s2=stats(a,fa),stats(b,fb)
    out=dict(before=s1,after=s2,settings=a['settings'],blender=a['blender'],
             pixel_count=x.shape[0]*x.shape[1],different_pixels=int((d>0).any(axis=2).sum()),
             max_code_difference=int(d.max()),mean_absolute_code_difference=float(d.mean()),
             unique_triangle_reduction_pct=round(100*(1-s2['unique_triangles']/s1['unique_triangles']),3),
             bundle_reduction_pct=round(100*(1-s2['source_bytes']/s1['source_bytes']),3))
    print(json.dumps(out,ensure_ascii=False,indent=2))
    if (s2['unique_triangles']>=s1['unique_triangles'] or s2['duplicate_meshes']!=0 or
            s2['evaluated_visible_triangles']!=s1['evaluated_visible_triangles'] or x.std()<12 or d.max()>2):
        sys.exit(2)
