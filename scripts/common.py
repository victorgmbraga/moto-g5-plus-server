"""Build-only helpers. No physical-device command is provided here."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import stat
import struct
import subprocess

BASE = Path(__file__).resolve().parents[1]
CONFIG = json.loads((BASE / 'config/project.json').read_text())
WORK = BASE / 'work'
SOURCES = BASE / 'sources'
BUILD = BASE / 'build'
PRIVATE = BASE / '.private'

def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')
    path.chmod(0o600)

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(4*1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()

def run(args, **kwargs):
    # No run() call accepts physical flashing, disk installs or device mounts.
    words = [str(x) for x in args]
    forbidden = {'fastboot', 'adb', 'flasher', '--disk', '--sdcard', '--usb', '--fde'}
    if any(Path(x).name in forbidden or x.split('=')[0] in forbidden for x in words):
        raise RuntimeError('Operacao de dispositivo fisico proibida neste projeto.')
    return subprocess.run(words, check=True, **kwargs)

def environment():
    programs = ['python3', 'git', 'openssl', 'sudo', 'e2fsck', 'debugfs', 'mount', 'umount', 'losetup', 'rsync', 'qemu-aarch64-static', 'dtc', 'ssh-keygen']
    report = {'architecture': os.uname().machine, 'os_release': Path('/etc/os-release').read_text(),
              'free_bytes': shutil.disk_usage(BASE).free,
              'programs': {p: shutil.which(p) for p in programs}, 'blockers': []}
    report['no_new_privileges'] = bool(re.search(r'^NoNewPrivs:\s+1$', Path('/proc/self/status').read_text(), re.M))
    try:
        s = socket.socket(); s.close()
        report['socket_creation'] = True
    except OSError as exc:
        report['socket_creation'] = False
        report['blockers'].append('Socket bloqueado: ' + str(exc))
    p = subprocess.run(['sudo', '-n', 'true'], capture_output=True, text=True)
    report['sudo_available_noninteractive'] = p.returncode == 0
    report['sudo_diagnostic'] = p.stderr.strip()
    if report['no_new_privileges']:
        report['blockers'].append('no_new_privs impede sudo/root e os chroots/mounts do pmbootstrap.')
    return report

def preflight():
    report = environment()
    write_json(BASE / 'evidence/environment.json', report)
    if report['blockers']:
        raise RuntimeError('; '.join(report['blockers']))
    if os.geteuid() == 0:
        raise RuntimeError('Execute como usuario normal, com sudo disponivel para os chroots.')
    return report

def pmb(*args, **kwargs):
    allowed = {'init', 'config', 'install', 'export', 'deviceinfo_parse', 'apkbuild_parse', 'chroot', 'status', 'shutdown', '--version'}
    if not args or args[0] not in allowed:
        raise RuntimeError('Acao pmbootstrap fora da lista de construcao.')
    executable = SOURCES / 'pmbootstrap/pmbootstrap.py'
    if not executable.exists():
        raise RuntimeError('pmbootstrap oficial ainda nao foi obtido.')
    return run(['python3', executable, '-c', BASE/'build/pmbootstrap.cfg', '-w', WORK,
                '-p', SOURCES/'pmaports', '-l', BUILD/'pmbootstrap.log', *args], **kwargs)

def regular_project_file(path):
    path = Path(path).resolve(strict=True)
    if not path.is_relative_to(BASE) or not stat.S_ISREG(path.stat().st_mode):
        raise RuntimeError('Somente arquivo regular dentro do projeto e permitido: '+str(path))
    return path

def partitions(path):
    path = regular_project_file(path)
    with path.open('rb') as f:
        header = f.read(512)
    if header[:4] == bytes.fromhex('3aff26ed'):
        raise RuntimeError('Esperada imagem raw (--no-sparse), nao Android sparse.')
    if len(header) != 512 or header[510:] != b'\x55\xaa':
        raise RuntimeError('MBR ausente; layout deve ser revisado antes de continuar.')
    result = []
    for i in range(4):
        off = 446 + i*16
        kind = header[off+4]
        start, size = struct.unpack_from('<II', header, off+8)
        if kind:
            if kind != 0x83 or not size or not start or (start+size)*512 > path.stat().st_size:
                raise RuntimeError('Particao inesperada ou fora dos limites.')
            result.append({'offset': start*512, 'bytes': size*512})
    if len(result) != 2 or result[0]['offset']+result[0]['bytes'] > result[1]['offset']:
        raise RuntimeError('Esperadas particoes separadas de boot/rootfs, sem sobreposicao.')
    return result

def extract_partition(image, part, destination):
    with regular_project_file(image).open('rb') as src, Path(destination).open('wb') as dst:
        src.seek(part['offset']); remaining = part['bytes']
        while remaining:
            block = src.read(min(1024*1024, remaining))
            if not block:
                raise RuntimeError('Imagem truncada.')
            if block.count(0) == len(block): dst.seek(len(block), 1)
            else: dst.write(block)
            remaining -= len(block)
        dst.truncate(part['bytes'])

@contextlib.contextmanager
def mounted_root(image, readonly=False):
    image = regular_project_file(image)
    if not image.is_relative_to(BUILD):
        raise RuntimeError('Somente uma copia em build/ pode ser montada para alteracao.')
    part = partitions(image)[1]
    target = BUILD/'mount-root'
    if target.is_symlink(): raise RuntimeError('Mountpoint nao pode ser symlink.')
    target.mkdir(exist_ok=True)
    if any(target.iterdir()): raise RuntimeError('Mountpoint nao vazio: pare para revisar.')
    options=f'loop,offset={part["offset"]},sizelimit={part["bytes"]}'
    if readonly: options += ',ro,noload'
    run(['sudo', 'mount', '-t', 'ext4', '-o', options, image, target])
    try:
        if not (target/'etc/apk').is_dir(): raise RuntimeError('Rootfs nao reconhecido.')
        yield target
    finally:
        run(['sudo', 'umount', target])
