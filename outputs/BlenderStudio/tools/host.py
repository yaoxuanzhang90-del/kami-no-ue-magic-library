"""Windows-only measurements. No pip, administrator rights, WMI or global preference changes."""
import ctypes as c
from ctypes import wintypes as w
import os
import platform
from pathlib import Path
import re
import shutil
import struct
import subprocess
import time
import winreg
from contextlib import contextmanager

MiB = 1 << 20
k = c.WinDLL("kernel32", use_last_error=True)
k.CloseHandle.argtypes = [w.HANDLE]
k.CreateMutexW.restype = w.HANDLE
k.CreateToolhelp32Snapshot.restype = w.HANDLE
k.GetDriveTypeW.argtypes = [w.LPCWSTR]
k.GetDriveTypeW.restype = w.UINT
k.ReleaseMutex.argtypes = [w.HANDLE]


def ram():
    buf = (c.c_uint64 * 8)()
    buf[0] = c.sizeof(buf)
    if not k.GlobalMemoryStatusEx(c.byref(buf)):
        raise c.WinError(c.get_last_error())
    return dict(zip(('ram_total_mib', 'ram_free_mib', 'commit_limit_mib', 'commit_free_mib'),
                    [i // MiB for i in buf[1:5]]))


def cpu_info():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as key:
        model = winreg.QueryValueEx(key, 'ProcessorNameString')[0].strip()
    length = w.DWORD()
    k.GetLogicalProcessorInformationEx(0, None, c.byref(length))
    buf = c.create_string_buffer(length.value)
    count = 0
    if k.GetLogicalProcessorInformationEx(0, buf, c.byref(length)):
        pos = 0
        while pos < length.value:
            _, n = struct.unpack_from('II', buf, pos)
            if n < 8:
                break
            pos += n
            count += 1
    return {'model': model, 'physical_cores': count or None, 'logical_processors': os.cpu_count()}


def cpu_ticks():
    values = [c.c_uint64() for _ in range(3)]
    if not k.GetSystemTimes(*(c.byref(i) for i in values)):
        return None
    return values[0].value, values[1].value + values[2].value


def cpu_load():
    start = cpu_ticks()
    time.sleep(.25)
    end = cpu_ticks()
    if start and end and end[1] > start[1]:
        return round(100 * (1 - (end[0] - start[0]) / (end[1] - start[1])), 1)


def disks():
    drives = {}
    for letter in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
        root = letter + ':\\'
        if k.GetDriveTypeW(root) != 3:
            continue
        try:
            d = shutil.disk_usage(root)
            drives[letter + ':'] = {'total_mib': d.total // MiB, 'free_mib': d.free // MiB}
        except OSError:
            continue
    return drives


class GPU:
    """NVML v2 memory includes reserved MiB separately. Statistics are for the whole board."""
    def __init__(self):
        self.name = self.driver = self.dev = self.error = None
        try:
            self.lib = c.WinDLL(str(Path(os.environ['SystemRoot']) / 'System32/nvml.dll'))
            self.call('Init_v2')
            self.dev = c.c_void_p()
            self.call('DeviceGetHandleByIndex_v2', 0, c.byref(self.dev))
            buf = c.create_string_buffer(128)
            self.call('DeviceGetName', self.dev, buf, len(buf))
            self.name = buf.value.decode()
            self.call('SystemGetDriverVersion', buf, len(buf))
            self.driver = buf.value.decode()
            self.read()
        except (OSError, AttributeError, RuntimeError) as exc:
            self.dev, self.error = None, str(exc)

    def call(self, func, *args):
        status = getattr(self.lib, 'nvml' + func)(*args)
        if status:
            raise RuntimeError(f'NVML {func} returned {status}')

    def read(self):
        if not self.dev:
            return {}
        buf = (c.c_uint64 * 5)()
        buf[0] = c.sizeof(buf) | (2 << 24)
        self.call('DeviceGetMemoryInfo_v2', self.dev, c.byref(buf))
        result = dict(zip(('gpu_total_mib', 'gpu_driver_reserved_mib', 'gpu_free_mib', 'gpu_used_mib'),
                          [i // MiB for i in buf[1:]]))
        util = (c.c_uint * 2)()
        if not self.lib.nvmlDeviceGetUtilizationRates(self.dev, c.byref(util)):
            result['gpu_busy_percent'] = util[0]
        return result


def blender_pids():
    class Entry(c.Structure):
        _fields_ = [('size', w.DWORD), ('usage', w.DWORD), ('pid', w.DWORD), ('heap', c.c_size_t),
                    ('module', w.DWORD), ('threads', w.DWORD), ('parent', w.DWORD),
                    ('priority', w.LONG), ('flags', w.DWORD), ('exe', w.WCHAR * 260)]
    snap = k.CreateToolhelp32Snapshot(2, 0)
    if snap == c.c_void_p(-1).value:
        raise c.WinError(c.get_last_error())
    item = Entry()
    item.size = c.sizeof(item)
    pids = []
    try:
        ok = k.Process32FirstW(w.HANDLE(snap), c.byref(item))
        while ok:
            if item.exe.lower() == 'blender.exe':
                pids.append(item.pid)
            ok = k.Process32NextW(w.HANDLE(snap), c.byref(item))
    finally:
        k.CloseHandle(snap)
    return pids


@contextmanager
def single_job():
    # Shared by project copies for this Windows login session. Automatically released on exit.
    c.set_last_error(0)
    mutex = k.CreateMutexW(None, True, r"Local\BlenderStudio_one_background_job_v1")
    if not mutex:
        raise c.WinError(c.get_last_error())
    if c.get_last_error() == 183:
        k.CloseHandle(mutex)
        raise RuntimeError('BUSY · 已有工作流任务运行，请等它完成。')
    try:
        yield
    finally:
        k.ReleaseMutex(mutex)
        k.CloseHandle(mutex)


def find_blender(config):
    override = os.environ.get('BLENDER_EXE') or config.get('blender')
    if override:
        path = Path(override).resolve()
        if path.is_file() and path.name.lower() == 'blender.exe':
            return path
        raise RuntimeError('BLENDER_EXE 或 settings.json 的 blender 路径无效')
    options = []
    if shutil.which('blender'):
        options.append(Path(shutil.which('blender')))
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        for suffix in (r'SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Steam App 365670',
                       r'SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Steam App 365670'):
            try:
                with winreg.OpenKey(hive, suffix) as key:
                    options.append(Path(winreg.QueryValueEx(key, 'InstallLocation')[0]) / 'blender.exe')
            except OSError:
                pass
    for drive in disks():
        main = Path(drive + '\\')
        options.extend(sorted((main / 'Program Files/Blender Foundation').glob('Blender */blender.exe'), reverse=True))
        options.append(main / 'SteamLibrary/steamapps/common/Blender/blender.exe')
    for path in options:
        if path.is_file():
            return path.resolve()
    raise RuntimeError('未找到 Blender，请配置 settings.json 的 blender 路径。')


def system_info(gpu, exe):
    physical = c.c_uint64()
    installed = physical.value // 1024 if k.GetPhysicallyInstalledSystemMemory(c.byref(physical)) else None
    return {'windows': platform.version(), 'cpu': cpu_info(), 'cpu_busy_percent': cpu_load(),
            'gpu': gpu.name, 'driver': gpu.driver, 'gpu_query_error': gpu.error, 'disks': disks(),
            'ram_installed_mib':installed,
            'blender': str(exe), 'other_blender_pids': blender_pids(), **ram(), **gpu.read()}


def peak_rss(process):
    class Memory(c.Structure):
        _fields_ = [('size', w.DWORD), ('faults', w.DWORD)] + [
            (n, c.c_size_t) for n in ('peak', 'rss', 'p1', 'p2', 'p3', 'p4', 'commit', 'peak_commit')]
    buf = Memory()
    buf.size = c.sizeof(buf)
    if not k.K32GetProcessMemoryInfo(w.HANDLE(int(process._handle)), c.byref(buf), buf.size):
        raise c.WinError(c.get_last_error())
    return (buf.peak + MiB - 1) // MiB, (buf.peak_commit + MiB - 1) // MiB


def run_job(cmd, job, gpu, config, start, disk, track_gpu=True, prefs=None):
    """Only terminate the subprocess created here. Never terminate an interactive Blender."""
    home = job / 'sandbox'
    home.mkdir(exist_ok=True)
    env = dict(os.environ, HOME=str(home), USERPROFILE=str(home), TEMP=str(home), TMP=str(home),
               PYTHONDONTWRITEBYTECODE='1', OMP_NUM_THREADS=str(config['threads']),
               OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1')
    for name in ('BLENDER_USER_CONFIG', 'BLENDER_USER_SCRIPTS', 'BLENDER_USER_DATAFILES', 'BLENDER_USER_EXTENSIONS'):
        env[name] = str(home / name)
    if prefs:
        prefcopy = home / 'BLENDER_USER_CONFIG/userpref.blend'
        prefcopy.parent.mkdir(exist_ok=True)
        shutil.copyfile(prefs, prefcopy)
    monitor = {'samples': 0, 'interval_s': 0.2, 'rss_peak_mib': 0, 'private_commit_peak_mib': 0,
               'min_ram_free_mib': start['ram_free_mib'], 'min_commit_free_mib': start['commit_free_mib'],
               'board_peak_used_mib': start.get('gpu_used_mib'), 'min_gpu_free_mib': start.get('gpu_free_mib')}
    began = time.perf_counter()
    tight = 0
    soft = 0
    with (job / 'blender.log').open('wb') as log:
        proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env, cwd=job,
                                creationflags=subprocess.BELOW_NORMAL_PRIORITY_CLASS | subprocess.CREATE_NO_WINDOW)
        try:
            while True:
                m = ram()
                v = gpu.read()
                rss, commit = peak_rss(proc)
                monitor['rss_peak_mib'] = max(monitor['rss_peak_mib'], rss)
                monitor['private_commit_peak_mib'] = max(monitor['private_commit_peak_mib'], commit)
                monitor['samples'] += 1
                for key in ('ram_free_mib', 'commit_free_mib', 'gpu_free_mib'):
                    value = {**m, **v}.get(key)
                    if value is not None:
                        monitor['min_' + key] = min(monitor['min_' + key], value)
                if v:
                    monitor['board_peak_used_mib'] = max(monitor['board_peak_used_mib'], v['gpu_used_mib'])
                check_commit = not (config.get('film_batch') and config.get('direct_grandtour'))
                very_low = (m['ram_free_mib'] < config['emergency_ram_mib'] or (check_commit and m['commit_free_mib'] < 1024)
                            or (track_gpu and v.get('gpu_free_mib', 99999) < config['emergency_gpu_mib']))
                tight = tight + 1 if very_low else 0
                if config.get('film_batch'):
                    # A less severe shortage yields cleanly as soon as the current frame is written.
                    scarce = (m['ram_free_mib'] < config['ram_reserve_mib'] or
                              (check_commit and m['commit_free_mib'] < config['commit_reserve_mib']) or
                              v.get('gpu_free_mib', 0) < config['gpu_reserve_mib'] or
                              (monitor['samples'] % 50 == 0 and any(pid != proc.pid for pid in blender_pids())))
                    soft = soft + 1 if scarce else 0
                    if (soft == 6 or (monitor['samples'] % 50 == 0 and scarce)) and not (job / 'hold').exists():
                        (job / 'hold').touch()
                        monitor['yield_reason'] = 'RESERVE · 保留当前帧，到帧边界释放资源'
                if proc.poll() is not None:
                    break
                if tight >= 3 or shutil.disk_usage(disk).free < config['disk_reserve_gib'] * 1024 * MiB:
                    monitor['stop'] = 'RESOURCE_STOP · 资源跌破安全线，已停止本次后台任务'
                    break
                if time.perf_counter() - began > config['timeout_seconds']:
                    monitor['stop'] = 'TIMEOUT · 超过小样时限，已停止本次后台任务'
                    break
                time.sleep(monitor['interval_s'])
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait()
            if prefs:
                prefcopy.unlink(missing_ok=True)
    monitor.update(wall_s=round(time.perf_counter() - began, 3), returncode=proc.returncode)
    if gpu.dev:
        monitor['board_delta_mib'] = monitor['board_peak_used_mib'] - start['gpu_used_mib']
    logtext = (job / 'blender.log').read_text(encoding='utf-8', errors='replace')
    devices = re.findall(r'Path tracing on: ([^\r\n\[]+)', logtext)
    if devices:
        monitor['trace_devices'] = sorted(set(s.strip() for s in devices))
    monitor['cycles_time_s'] = [float(i) for i in re.findall(r'Total render time:\s+([0-9.]+)', logtext)]
    return monitor
