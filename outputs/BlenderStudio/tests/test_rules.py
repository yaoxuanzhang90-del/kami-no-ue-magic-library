"""Standard-library policy and storage regression tests. No Blender or downloads needed."""
from pathlib import Path
import os
import struct
import sys
import tempfile
import unittest
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from core import (ROOT, WORK, comparison, estimate, file_hash, file_record, frame_ok,
                  gate, identity, parse_frames, png_ok, read, write)
from host import single_job
from vault import blob, changed, local_target, new_bytes, recover, snapshot

cfg = read(ROOT/'settings.json')
WORK.mkdir(exist_ok=True,parents=True)


def make_png():
    def chunk(k,b):
        return struct.pack('>I',len(b)) + k + b + struct.pack('>I', zlib.crc32(k+b))
    header = struct.pack('>IIBBBBB',1,1,8,2,0,0,0)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR',header) + chunk(b'IDAT',zlib.compress(bytes([0,8,24,76])))
            + chunk(b'IEND',b''))


class Policy(unittest.TestCase):
    def setUp(self):
        self.h = dict(ram_free_mib=6000, commit_free_mib=15000, gpu_free_mib=5000)
        self.sample = estimate({},960,640)
        self.disk = 80000

    def test_safe_budget(self):
        self.assertFalse(gate(self.h,self.sample,cfg,self.disk))

    def test_independent_limits(self):
        for kind in ('ram','gpu','disk','commit'):
            host = self.h | {kind + '_free_mib':10}
            result = gate(host,self.sample,cfg,10 if kind == 'disk' else self.disk)
            self.assertEqual(len(result),1)
            self.assertIn(kind.upper()+'_BUDGET',result[0])

    def test_no_hidden_gpu_fallback(self):
        self.h.pop('gpu_free_mib')
        self.assertIn('GPU_UNKNOWN',gate(self.h,self.sample,cfg,self.disk)[0])
        self.assertFalse(gate(self.h,estimate({},640,427,device='CPU'),cfg,self.disk))

    def test_busy(self):
        for extra in ({'other_blender_pids':[123]}, {'cpu_busy_percent':93}, {'gpu_busy_percent':93}):
            self.assertTrue(gate(self.h|extra,self.sample,cfg,self.disk))

    def test_batch_reservation(self):
        cost=estimate({},3840,2160,2400,cache_mib=4500,output_bpp=16,sim_ram_mib=800)
        self.assertGreater(cost['disk_mib'],380000)
        self.assertGreater(cost['ram_mib'], self.sample['ram_mib'])
        self.assertEqual(cost['concurrent_jobs'],1)

    def test_use_measured_peaks(self):
        cost=estimate({},640,320,previous={'rss_peak_mib':2000,'private_commit_peak_mib':4700,'board_delta_mib':3000})
        self.assertGreaterEqual(cost['ram_mib'],2500)
        self.assertGreaterEqual(cost['gpu_mib'],3900)
        self.assertGreaterEqual(cost['commit_mib'],5875)

    def test_preview_cap(self):
        self.assertEqual(parse_frames('3,1,1,2',3),[3,1,2])
        for text in ('1,2,3,4','0-1000','-1','1,', '2000000',''):
            with self.assertRaises(ValueError):
                parse_frames(text,999999)

    def test_growth_vs_noise(self):
        old=dict(objects=100,load_s=0.01,render_s=1)
        delta,risk=comparison(old,dict(objects=160,load_s=.03,render_s=1.8),1.35)
        self.assertEqual(len(risk),2)
        self.assertEqual(delta['objects']['delta'],60)
        self.assertFalse(comparison(old,old,1.35)[1])

    def test_exclusion(self):
        with single_job():
            with self.assertRaisesRegex(RuntimeError,'BUSY'),single_job():
                self.fail('two locks')
        with single_job():
            pass


class Storage(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(dir=WORK)
        self.root=Path(self.temp.name).resolve()
        self.a,self.b=self.root/'test.blend', self.root/'lib.blend'
        self.a.write_bytes(b'active')
        self.b.write_bytes(b'library')
        self.records=[file_record(p,self.root) for p in (self.a,self.b)]

    def tearDown(self):
        self.temp.cleanup()

    def test_changed_same_size_and_mtime(self):
        stamp=self.b.stat().st_mtime_ns
        self.b.write_bytes(b'changed')
        os.utime(self.b,ns=(stamp,stamp))
        self.assertEqual(changed(self.records,self.root),['lib.blend'])
        self.assertNotEqual(identity(self.records),identity([self.records[0],file_record(self.b,self.root)]))

    def test_dedup_and_restore(self):
        before = snapshot(self.records,self.root)
        self.assertEqual(snapshot(self.records,self.root),before)
        self.assertEqual(new_bytes(self.records,self.root),0)
        self.a.write_bytes(b'v2')
        newer=[file_record(self.a,self.root),self.records[1]]
        self.assertEqual(new_bytes(newer,self.root),2)
        self.assertNotEqual(before,snapshot(newer,self.root))
        dest=recover(before[:16],0,self.root)
        self.assertEqual(dest.read_bytes(),b'active')
        self.assertEqual((dest.parent/self.b.name).read_bytes(),b'library')
        self.assertEqual(self.a.read_bytes(),b'v2')
        with self.assertRaisesRegex(RuntimeError,'RECOVERY_EXISTS'):
            recover(before,0,self.root)

    def test_corrupt_version(self):
        ver=snapshot(self.records,self.root)
        blob(self.root,self.records[0]['sha256']).write_bytes(b'broken')
        with self.assertRaisesRegex(RuntimeError,'CORRUPT_VERSION'):
            recover(ver,0,self.root)
        self.assertEqual(self.a.read_bytes(),b'active')

    def test_paths(self):
        for unsafe in ('../test.blend',str(self.root.parent/'elsewhere.blend')):
            with self.assertRaises(ValueError):
                local_target(self.root,unsafe)

    def test_png_and_recipe(self):
        frame=self.root/'000002.png'
        raw=make_png()
        frame.write_bytes(raw)
        self.assertTrue(png_ok(frame,1,1))
        self.assertFalse(png_ok(frame,2,1))
        metadata=frame.with_suffix('.json')
        write(metadata,{'key':'abcd','frame':2,'sha256':file_hash(frame)})
        self.assertTrue(frame_ok(frame,'abcd',1,1))
        self.assertFalse(frame_ok(frame,'other',1,1))
        write(metadata,{'key':'abcd','frame':2,'sha256':file_hash(frame),'rejected':True})
        self.assertFalse(frame_ok(frame,'abcd',1,1))
        for broken in (raw[:-3],raw+b'garbage',raw[:43]+bytes([raw[43]^2])+raw[44:]):
            frame.write_bytes(broken)
            self.assertFalse(png_ok(frame,1,1))
            self.assertFalse(frame_ok(frame,'abcd',1,1))
        frame.write_bytes(raw)
        metadata.write_text('{bad')
        self.assertFalse(frame_ok(frame,'abcd',1,1))

    def test_metadata_cannot_change_an_image(self):
        frame=self.root/'000002.png'
        frame.write_bytes(make_png())
        write(frame.with_suffix('.json'),{'key':'v','frame':2,'sha256':'0'*64})
        self.assertFalse(frame_ok(frame,'v',1,1))
        self.assertTrue(png_ok(frame,1,1))


if __name__=='__main__':
    unittest.main(verbosity=2)
