"""Read-only Blender inspection. Never call operators to fix or relink a user's data."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import re
import time

import bpy
import numpy as np
import OpenImageIO as oiio

from core import MIB


def triangles(mesh):
    return max(0, len(mesh.loops) - 2 * len(mesh.polygons))


def geometry_key(mesh):
    """Exact ordered positions and topology. This intentionally says nothing about UVs or rigs."""
    result = hashlib.sha256()
    for items, attr, dtype, size in ((mesh.vertices, 'co', 'f4', 3), (mesh.edges, 'vertices', 'i4', 2),
                                     (mesh.loops, 'vertex_index', 'i4', 1), (mesh.polygons, 'loop_start', 'i4', 1)):
        n = len(items) * size
        result.update(n.to_bytes(8, 'little'))
        if not n:
            continue
        if n * 4 > 64 * MIB:
            return None
        buf = np.empty(n, dtype=dtype)
        items.foreach_get(attr, buf)
        if dtype == 'f4' and not np.isfinite(buf).all():
            raise ValueError(mesh.name_full)
        result.update(memoryview(buf))
        del buf
    return result.hexdigest()


def nodes(tree, seen=None):
    if not tree:
        return
    seen = set() if seen is None else seen
    if tree in seen:
        return
    seen.add(tree)
    for node in tree.nodes:
        if not node.mute:
            yield node
            yield from nodes(getattr(node, 'node_tree', None), seen)


def resolved(raw, lib=None):
    return Path(bpy.path.abspath(raw, library=lib)).resolve()


def images_and_files(errors, warnings, flags, limits):
    source, skip, textures, mapped = set(), set(), [], set()

    def require(p, kind):
        if not p.is_file() or p.stat().st_size == 0:
            errors.append(f'MISSING_RESOURCE · {kind} · {p}')
        else:
            source.add(p)

    for lib in bpy.data.libraries:
        if not lib.packed_file:
            require(resolved(lib.filepath, lib.parent), 'library')
    for group in ('meshes', 'materials', 'objects', 'collections', 'actions', 'node_groups', 'images',
                  'curves', 'cameras', 'armatures', 'worlds', 'lights', 'sounds', 'fonts', 'volumes',
                  'movieclips', 'cache_files', 'brushes', 'textures', 'particles', 'pointclouds', 'hair_curves'):
        for block in getattr(bpy.data, group, []):
            # The origin of an appended datablock is not a required input (including bundled brushes).
            weak = block.library_weak_reference
            if weak and weak.filepath:
                skip.add(resolved(weak.filepath, block.library))
            if block.is_missing:
                errors.append(f'MISSING_DATABLOCK · {group} · {block.name_full}')
            if group not in ('sounds', 'fonts', 'volumes', 'movieclips', 'cache_files'):
                continue
            raw = block.filepath
            if raw and raw != '<builtin>' and not getattr(block, 'packed_file', None):
                require(resolved(raw, block.library), group)
                if getattr(block, 'is_sequence', False) or getattr(block, 'source', '') == 'SEQUENCE':
                    flags.add('SEQUENCE')
    for img in bpy.data.images:
        if img.type in ('RENDER_RESULT', 'COMPOSITING') or img.source == 'VIEWER':
            continue
        packed = bool(img.packed_file or img.packed_files)
        paths = []
        if img.source in ('FILE', 'TILED', 'SEQUENCE', 'MOVIE') and not packed:
            if not img.filepath:
                if img.users:
                    errors.append('MISSING_PATH · ' + img.name_full)
                continue
            raw = resolved(img.filepath, img.library)
            if img.source == 'TILED':
                skip.add(raw)
                for tile in img.tiles:
                    uv = f'u{(tile.number - 1001)%10+1}_v{(tile.number - 1001)//10+1}'
                    paths.append(Path(str(raw).replace('<UDIM>', str(tile.number)).replace('<UVTILE>', uv)))
                if len(set(paths)) < len(img.tiles):
                    flags.add('UDIM_UNRESOLVED')
            else:
                paths.append(raw)
            if img.source == 'SEQUENCE':
                flags.add('SEQUENCE')
            for p in paths:
                require(p, img.name_full)
                mapped.add(p)
        for p in paths or [None]:
            if p and not p.is_file():
                continue
            edge_x = edge_y = 0
            is_float = False
            if p and img.source != 'MOVIE':
                with_input = oiio.ImageInput.open(str(p))
                if with_input:
                    try:
                        spec = with_input.spec()
                        edge_x, edge_y = spec.width, spec.height
                        is_float = str(spec.format) not in ('uint8', 'int8', 'uchar')
                    finally:
                        with_input.close()
                elif p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.exr', '.tiff', '.hdr', '.tga', '.bmp'):
                    errors.append(f'INVALID_IMAGE · {p}')
                    continue
            if img.source == 'GENERATED' and not img.has_data:
                edge_x, edge_y, is_float = img.generated_width, img.generated_height, img.use_generated_float
            elif not edge_x:
                if packed and not img.has_data and sum(i.packed_file.size for i in img.packed_files) > 32*MIB:
                    flags.add('LARGE_PACKED_UNREAD')
                    warnings.append('PACKED_IMAGE · 大型内嵌图需单独核对尺寸 ' + img.name_full)
                    continue
                edge_x, edge_y = img.size
                is_float = img.is_float
            if not edge_x or not edge_y:
                warnings.append('SIZE_UNKNOWN · ' + img.name_full)
                flags.add('SIZE_UNKNOWN')
                continue
            copies = len(img.tiles) if packed and img.source == 'TILED' else 1
            size = edge_x * edge_y * (16 if is_float else 4) * 4/3 / MIB * copies
            textures.append(dict(name=img.name_full, tile=p.name if p else None, width=edge_x,
                                 height=edge_y, mip_mib=round(size, 4), packed=packed))
            if max(edge_x, edge_y) > limits['texture_edge']:
                warnings.append(f'LARGE_TEXTURE · {img.name_full} {edge_x}×{edge_y}')
    for s in bpy.data.scenes:
        if s.sequence_editor:
            for strip in s.sequence_editor.strips_all:
                if strip.type == 'IMAGE':
                    for el in strip.elements:
                        require(resolved(strip.directory, s.library) / el.filename, 'VSE')
                if strip.type == 'MOVIE':
                    require(resolved(strip.filepath, s.library), 'VSE')
    for name in bpy.utils.blend_paths(absolute=True, packed=False, local=False):
        if not name or name == '<builtin>':
            continue
        p = Path(name).resolve()
        if p in mapped or p in source or p in skip:
            continue
        if p.is_file():
            require(p, 'external')
        elif p.is_dir() or re.search(r'[#<>%]', p.name):
            flags.add('DYNAMIC_PATH')
        else:
            # Blender's generic path walk can also include a future bake/output path.
            flags.add('UNRESOLVED_PATH')
            warnings.append(f'PATH_REVIEW · 核实缓存或外部路径 {p}')
    return sorted(str(i) for i in source), sorted(textures, key=lambda t: -t['mip_mib'])


def inspect_scene(path, cfg, *, asset=False, fast=False):
    t = time.perf_counter()
    s, limits = bpy.context.scene, cfg['warn']
    errors, warnings, flags = [], [], set()
    heavy, sims, groups, counts, collections = [], [], defaultdict(list), Counter(), Counter()
    refs = Counter(o.data for o in bpy.data.objects if o.type == 'MESH')
    meshes = list(bpy.data.meshes)
    m = dict(objects=len(bpy.data.objects), scene_objects=len(s.objects), meshes=len(meshes),
             materials=len(bpy.data.materials), linked_files=len(bpy.data.libraries),
             collection_instances=sum(o.instance_type == 'COLLECTION' for o in bpy.data.objects),
             shared_meshes=sum(n > 1 for n in refs.values()), shared_placements=sum(n-1 for n in refs.values()),
             shared_materials=sum(mat.users > 1 for mat in bpy.data.materials),
             shared_actions=sum(a.users > 1 for a in bpy.data.actions),
             unique_polygons=sum(len(b.polygons) for b in meshes),
             unique_triangles=sum(triangles(b) for b in meshes),
             expanded_polygons=sum(len(b.polygons)*n for b,n in refs.items()),
             expanded_triangles=sum(triangles(b)*n for b,n in refs.items()),
             vertices=sum(len(b.vertices) for b in meshes),
             blend_mib=round(path.stat().st_size / MIB, 4), hair_points=0, particle_paths=0, modifier_extra_triangles=0)
    if not asset and (not s.camera or s.camera.type != 'CAMERA' or s.camera.name not in s.objects):
        errors.append('NO_CAMERA · 此场景没有有效的活动摄影机')
    if s.frame_start > s.frame_end or s.render.fps <= 0:
        errors.append('INVALID_TIMELINE · 帧范围或帧率无效')
    for b in meshes:
        counts[len(b.vertices), len(b.edges), len(b.polygons), len(b.loops)] += 1
    for b in meshes:
        if not b.vertices:
            warnings.append('EMPTY_MESH · ' + b.name_full)
            continue
        if counts[len(b.vertices), len(b.edges), len(b.polygons), len(b.loops)] < 2:
            continue
        try:
            key = geometry_key(b)
            if key:
                groups[key].append(b.name_full)
            else:
                warnings.append('HASH_LIMIT · 超大网格需分块比对 ' + b.name_full)
        except ValueError:
            errors.append('NONFINITE_MESH · ' + b.name_full)
    duplicates = [g for g in groups.values() if len(g) > 1]
    m['duplicate_meshes'] = sum(len(g)-1 for g in duplicates)
    if duplicates:
        warnings.append(f"DUPLICATE_GEOMETRY · {m['duplicate_meshes']} 份几何相同，复核 UV、权重、形态键和材质再决定是否共享")

    def simulation(name, cache=None, baked=None):
        if cache is not None:
            baked = cache.is_baked and not cache.is_outdated
        state = 'verify' if baked is None else ('baked' if baked else 'uncached')
        sims.append({'name': name, 'state': state})
        flags.add('SIMULATION')
        if state != 'baked':
            warnings.append(('CACHE_UNVERIFIED · ' if baked is None else 'UNCACHED_SIM · ') + name)

    if s.rigidbody_world:
        simulation('Rigid bodies', s.rigidbody_world.point_cache)
    for col in (*bpy.data.collections, s.collection):
        collections[col.name_full] += len(col.objects)
    for ob in bpy.data.objects:
        if not all(np.isfinite(tuple(row)).all() for row in ob.matrix_world):
            errors.append('NONFINITE_TRANSFORM · ' + ob.name_full)
        if ob.type == 'CURVES':
            m['hair_points'] += len(ob.data.points)
        base = triangles(ob.data) if ob.type == 'MESH' else 0
        expanded = base
        for mod in ob.modifiers:
            if not (mod.show_render or mod.show_viewport):
                continue
            kind = mod.type
            desc = f'{ob.name_full} / {mod.name} [{kind}]'
            reason = ''
            if kind in ('SUBSURF', 'MULTIRES'):
                level = max(mod.levels if mod.show_viewport else 0, mod.render_levels if mod.show_render else 0)
                expanded *= 4 ** level
                if level >= 3 or expanded >= 500000:
                    reason = f'L{level}, 约 {expanded} 三角面'
            elif kind == 'ARRAY':
                expanded *= max(1, mod.count)
                if mod.count >= 20 or mod.fit_type != 'FIXED_COUNT':
                    reason = '阵列 ' + str(mod.count)
            elif kind == 'MIRROR':
                expanded *= 2**sum(mod.use_axis)
            elif kind == 'BEVEL' and mod.segments >= 6:
                reason = f'{mod.segments} 段倒角'
            elif kind in ('REMESH', 'OCEAN', 'VOLUME_TO_MESH', 'MESH_TO_VOLUME', 'PARTICLE_SYSTEM',
                          'FLUID', 'CLOTH', 'SOFT_BODY', 'DYNAMIC_PAINT', 'BOOLEAN', 'SKIN', 'EXPLODE'):
                reason = '检查计算时间和渲染密度'
            elif kind == 'NODES':
                types = {n.bl_idname for n in nodes(mod.node_group)}
                if types.intersection({'GeometryNodeRealizeInstances','GeometryNodeDistributePointsOnFaces',
                                       'GeometryNodeSubdivideMesh', 'GeometryNodeSubdivisionSurface',
                                       'GeometryNodeVolumeToMesh', 'GeometryNodeRepeatOutput'}):
                    reason = '检查节点展开与重复计算'
                if 'GeometryNodeSimulationOutput' in types or 'GeometryNodeBake' in types:
                    simulation(desc, baked=False if not len(mod.bakes) else None)
            if reason:
                heavy.append({'name': desc, 'reason': reason, 'viewport': mod.show_viewport, 'render': mod.show_render})
            if kind in ('CLOTH', 'SOFT_BODY'):
                simulation(desc, getattr(mod, 'point_cache', None))
            elif kind == 'FLUID' and mod.domain_settings:
                simulation(desc, baked=mod.domain_settings.has_cache_baked_data)
            elif kind == 'DYNAMIC_PAINT' and mod.canvas_settings:
                for surface in mod.canvas_settings.canvas_surfaces:
                    simulation(desc, surface.point_cache)
        m['modifier_extra_triangles'] += expanded - base
        for ps in ob.particle_systems:
            settings = ps.settings
            if not settings:
                continue
            paths = settings.count * (1 + (settings.rendered_child_count if settings.child_type != 'NONE' else 0))
            m['particle_paths'] += paths
            if settings.type == 'HAIR':
                m['hair_points'] += paths * (2 ** settings.render_step + 1)
            if settings.type != 'HAIR' or ps.use_hair_dynamics:
                simulation(ob.name_full + ' / ' + ps.name, ps.point_cache)
    if heavy:
        warnings.append(f'MODIFIER_COST · {len(heavy)} 个修改器需核对，详见 modifiers')
    m['uncached_simulations'] = sum(sim['state'] == 'uncached' for sim in sims)
    m['unverified_simulations'] = sum(sim['state'] == 'verify' for sim in sims)
    m['orphan_datablocks'] = sum(not d.users and not d.use_fake_user for d in
                                (*meshes, *bpy.data.materials, *bpy.data.images, *bpy.data.actions))
    if m['orphan_datablocks']:
        warnings.append('ORPHANS · 存在未引用数据，保留并复核用途')
    paths, tex = images_and_files(errors, warnings, flags, limits)
    m['texture_mib'] = round(sum(i['mip_mib'] for i in tex), 3)
    m['texture_count'] = len(tex)
    m['max_texture_edge'] = max((max(i['width'],i['height']) for i in tex), default=0)
    m['dependency_mib'] = round(sum(Path(i).stat().st_size for i in paths) / MIB, 4)
    for k, threshold in limits.items():
        if k in m and m[k] > threshold:
            warnings.append(f'REVIEW · {k} {m[k]} > {threshold}')
    if m['modifier_extra_triangles'] > limits['expanded_triangles']:
        warnings.append('MODIFIER_EXPANSION · 细分/阵列展开量较大，先分块测算')
    if not fast and not errors and m['modifier_extra_triangles'] <= limits['expanded_triangles']:
        dg = bpy.context.evaluated_depsgraph_get()
        instances, evaluated, n = 0, 0, 0
        for obj in dg.object_instances:
            n += 1
            if n > 250000:
                warnings.append('INSTANCE_LIMIT · 超过 25 万个可见放置，求值统计为下限')
                flags.add('INSTANCE_LIMIT')
                break
            instances += int(obj.is_instance)
            if obj.object.type == 'MESH':
                evaluated += triangles(obj.object.data)
        m.update(evaluated_instances=instances, evaluated_visible_triangles=evaluated)
        if evaluated > limits['expanded_triangles']:
            warnings.append(f'EVALUATED_HIGH · 视图求值约 {evaluated} 三角面')
    if flags:
        warnings.append('CACHE_REVIEW · 依赖需复核，禁用跨任务跳帧 ' + ', '.join(sorted(flags)))
    m['audit_s'] = round(time.perf_counter() - t, 4)
    return dict(metrics=m, errors=list(dict.fromkeys(errors)), warnings=list(dict.fromkeys(warnings)),
                duplicate_groups=duplicates, modifiers=heavy, simulations=sims, textures=tex,
                collections=collections.most_common(12), dynamic=sorted(flags), paths=paths,
                source_render=dict(engine=s.render.engine, width=s.render.resolution_x, height=s.render.resolution_y,
                                   percent=s.render.resolution_percentage, start=s.frame_start, end=s.frame_end,
                                   fps=s.render.fps / s.render.fps_base))
