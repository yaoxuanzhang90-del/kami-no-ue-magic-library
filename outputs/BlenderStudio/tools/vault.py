"""Immutable manifests, copy-on-change storage and a non-overwriting recovery branch."""
import os
from pathlib import Path
import shutil
import uuid

from core import ROOT, file_hash, file_record, identity, now, read, write


def blob(root, sha):
    return root / 'versions/objects' / sha[:2] / sha[2:]


def local_target(root, name):
    p = (root / name).resolve()
    if Path(name).is_absolute() or not p.is_relative_to(root) or '..' in Path(name).parts:
        raise ValueError('UNSAFE_PATH · ' + name)
    return p


def changed(records, root=ROOT):
    found = []
    for record in records:
        path = root / record['path']
        if not path.is_file() or path.stat().st_size != record['size'] or file_hash(path) != record['sha256']:
            found.append(record['path'])
    return found


def new_bytes(records, root=ROOT):
    return sum({r['sha256']: r['size'] for r in records if not Path(r['path']).is_absolute()
                and not blob(root, r['sha256']).exists()}.values())


def snapshot(records, root=ROOT):
    key = identity(records)
    manifest = root / 'versions/manifests' / (key + '.json')
    for r in records:
        if Path(r['path']).is_absolute():
            continue  # Out-of-project dependencies are tracked, never copied silently.
        src = local_target(root, r['path'])
        obj = blob(root, r['sha256'])
        if obj.exists():
            if obj.stat().st_size != r['size'] or file_hash(obj) != r['sha256']:
                raise RuntimeError('CORRUPT_VERSION · 已存版本校验失败，保留原状 ' + str(obj))
            continue
        obj.parent.mkdir(exist_ok=True, parents=True)
        tmp = obj.with_suffix('.' + uuid.uuid4().hex + '.partial')
        shutil.copyfile(src, tmp)
        if file_hash(tmp) != r['sha256']:
            raise RuntimeError('SOURCE_CHANGED · 源文件发生变化，取消归档')
        os.replace(tmp, obj)
    if not manifest.exists():
        write(manifest, {'id': key, 'created': now(), 'entry': records[0]['path'], 'files': records})
    elif identity(read(manifest)['files']) != key:
        raise RuntimeError('CORRUPT_MANIFEST · 版本清单损坏')
    return key


def recover(key, reserve_mib, root=ROOT):
    if len(key) < 8 or any(c not in '0123456789abcdef' for c in key):
        raise ValueError('请输入至少 8 位的版本 ID')
    matches = list((root / 'versions/manifests').glob(key + '*.json'))
    if len(matches) != 1:
        raise ValueError('没有匹配的版本，或前缀不唯一')
    info = read(matches[0])
    records = info['files']
    if identity(records) != matches[0].stem or info['entry'] != records[0]['path']:
        raise RuntimeError('CORRUPT_MANIFEST · 版本清单校验失败')
    targets = []
    name = root / 'recovery' / matches[0].stem[:16]
    target = local_target(root, name.relative_to(root).as_posix())
    if target.exists():
        raise RuntimeError('RECOVERY_EXISTS · 回退目录已存在，保留所有文件')
    for r in records:
        if Path(r['path']).is_absolute():
            if changed([r], root):
                raise RuntimeError('EXTERNAL_CHANGED · 外部原件缺失或已变动，不能保证恢复')
            continue
        src = blob(root, r['sha256'])
        if not src.is_file() or file_hash(src) != r['sha256']:
            raise RuntimeError('CORRUPT_VERSION · 备份数据校验失败')
        targets.append((src, local_target(target, r['path'])))
    if (shutil.disk_usage(root).free - sum(s.stat().st_size for s, _ in targets)) < reserve_mib * (1 << 20):
        raise RuntimeError('DISK_BUDGET · 回退空间不足')
    target.mkdir(parents=True)
    for src, dest in targets:
        dest.parent.mkdir(exist_ok=True, parents=True)
        with src.open('rb') as inp, dest.open('xb') as out:
            shutil.copyfileobj(inp, out)
        if file_hash(dest) != file_hash(src):
            raise RuntimeError('RESTORE_VERIFY · 恢复后校验失败')
    return local_target(target, info['entry'])
