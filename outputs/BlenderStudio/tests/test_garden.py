"""Portable negative checks for asset revisions, measured rehearsal budgets and tiled stills."""
import sys, unittest, json, tempfile
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'tools'),str(root/'builders/kami')]
from core import read,write,file_hash,rehearsal_envelope,estimate,gate
from tile_grid import cached,regions,region_key,PAD

class TestLibrary(unittest.TestCase):
    def test_chapter_boundaries(self):
        cfg=read(root/'post/garden_cues.json')
        self.assertEqual((cfg['frames'],cfg['fps'],cfg['audio']),(2040,24,'none'))
        beats=cfg['beats']
        self.assertEqual(len(beats),8)
        self.assertGreaterEqual(beats[0]['start'],3)
        self.assertIn('西侧阅览角',beats[3]['zh'])
        self.assertIn('夜子的房间',beats[4]['zh'])
        self.assertTrue(beats[-1]['endcard'])
        prev=0
        for n,cue in enumerate(beats,1):
            self.assertEqual(n,cue['n'])
            self.assertTrue(prev<cue['start']<cue['end']<=85)
            self.assertTrue(all(cue[l] for l in ('zh','ja','en','note')))
            prev=cue['end']
    def test_regions_cover_once_and_overlap(self):
        for w in [688,704,1008,1280,2560]:
            h=w*9//16
            for cap in (384,512,640,768):
                boxes=list(regions(w,h,cap))
                area=0
                for left,top,right,bottom,x,y,X,Y in boxes:
                    self.assertTrue(0<=left<=x<X<=right<=w and 0<=top<=y<Y<=bottom<=h)
                    self.assertLessEqual(max(right-left,bottom-top),cap+2*PAD)
                    if x:self.assertEqual(x-left,PAD)
                    if y:self.assertEqual(y-top,PAD)
                    area+=(X-x)*(Y-y)
                self.assertEqual(area,w*h)
                for i,(*_,x,y,X,Y) in enumerate(boxes):
                    for *_,xx,yy,XX,YY in boxes[:i]:
                        self.assertFalse(min(X,XX)>max(x,xx) and min(Y,YY)>max(y,yy))
    def test_corrupt_and_stale_crop(self):
        with tempfile.TemporaryDirectory() as name:
            p=Path(name)/'crop_01.exr'
            key=region_key('editionA',[0,0,1,1])
            self.assertFalse(cached(p,key))
            p.write_bytes(b'fixture'*45)
            write(p.with_suffix('.json'),dict(key=key,sha256=file_hash(p)))
            self.assertTrue(cached(p,key))
            self.assertFalse(cached(p,region_key('editionB',[0,0,1,1])))
            p.write_bytes(b'something else'*36)
            self.assertFalse(cached(p,key))
    def test_measured_cost_must_be_current_and_safe(self):
        cfg=read(root/'settings.json')
        cost=estimate({},1280,720,2040)
        host=dict(blender='B',gpu='RTX',driver='A',ram_free_mib=5065)
        target=dict(host=host,fingerprint='source')
        spec=dict(engine='WORKBENCH',mode='inspect',edition='garden',frames=[1,620,1715],
            width=1280,spp=5,fingerprint='source',output='test',no_atmos=False)
        run=dict(returncode=0,rss_peak_mib=1700,board_delta_mib=850,
            min_ram_free_mib=3300,min_gpu_free_mib=4020,private_commit_peak_mib=2560)
        data=dict(host=host,spec=spec,runtime=run)
        with patch('core.frame_ok',return_value=True):
            v=rehearsal_envelope(cost,data,target,cfg)
            self.assertGreater(v['ram_mib'],1700*1.35)
            self.assertEqual(v['disk_mib'],cost['disk_mib'])
            self.assertEqual(v['concurrent_jobs'],1)
            self.assertEqual(v['batch_max'],240)
            for change in [dict(fingerprint='old'),dict(width=960),dict(edition='original'),
                    dict(frames=[1,2,3]),dict(frames=[1,1,2000]),dict(engine='CYCLES')]:
                with self.assertRaises(ValueError):
                    rehearsal_envelope(cost,data|dict(spec=spec|change),target,cfg)
            for change in [dict(returncode=1),dict(min_ram_free_mib=1200),dict(min_gpu_free_mib=324)]:
                with self.assertRaises(ValueError):
                    rehearsal_envelope(cost,data|dict(runtime=run|change),target,cfg)
            with self.assertRaises(ValueError):
                rehearsal_envelope(cost,data|dict(host=host|dict(driver='B')),target,cfg)
        with patch('core.frame_ok',return_value=False):
            with self.assertRaises(ValueError):
                rehearsal_envelope(cost,data,target,cfg)

if __name__=='__main__':unittest.main()
