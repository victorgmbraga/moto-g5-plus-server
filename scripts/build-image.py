#!/usr/bin/env python3
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
from common import BASE, BUILD, CONFIG, PRIVATE, SOURCES, WORK, mounted_root, pmb, preflight, run, write_json

def help_check(action, flags):
    result = pmb(action,'--help',capture_output=True,text=True)
    (BUILD/(action+'-help.txt')).write_text(result.stdout)
    for flag in flags:
        if flag not in result.stdout: raise RuntimeError('Opcao nao confirmada nesta versao: '+flag)

def stage_overlay(authorized_keys):
    overlay=PRIVATE/'root-overlay'
    overlay.mkdir(parents=True,exist_ok=True)
    (overlay/'.headless-image-build').write_text('Build-only regular-file image\n')
    files=[(overlay/'.headless-image-build',Path('.headless-image-build'),0o600)]
    def put(src,destination,mode=0o644):
        target=overlay/destination;target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,target);target.chmod(mode)
        files.append((target,Path(destination),mode))
    put(authorized_keys,'home/victor/.ssh/authorized_keys',0o600)
    put(BASE/'config/00-moto-headless.conf','etc/ssh/sshd_config.d/00-moto-headless.conf')
    put(BASE/'config/10-headless-network.conf','etc/NetworkManager/conf.d/10-headless-network.conf')
    put(BASE/'config/moto-headless.initd','etc/init.d/moto-headless',0o755)
    put(BASE/'scripts/configure-rootfs.sh','tmp/configure-headless.sh',0o700)
    return files

def main():
    os.umask(0o077); BUILD.mkdir(exist_ok=True)
    preflight()
    if not (BASE/'sources.lock.json').exists(): raise RuntimeError('Execute prepare-environment.py antes.')
    lock=json.loads((BASE/'sources.lock.json').read_text())
    for name in ['pmbootstrap','pmaports']:
        commit=subprocess.check_output(['git','-C',str(SOURCES/name),'rev-parse','HEAD'],text=True).strip()
        if commit != lock[name+'_commit']: raise RuntimeError('Revisao nao fixada: '+name)
    authorized_keys = PRIVATE/'authorized_keys'
    if not authorized_keys.is_file():
        raise RuntimeError('Coloque apenas sua chave publica em .private/authorized_keys.')
    lines = [line for line in authorized_keys.read_text().splitlines() if line.strip()]
    accepted = ('ssh-ed25519', 'ssh-rsa', 'ecdsa-sha2-', 'sk-ssh-ed25519@', 'sk-ecdsa-sha2-')
    if len(lines) != 1 or len(lines[0].split()) < 2 or not lines[0].split()[0].startswith(accepted):
        raise RuntimeError('Forneca exatamente uma chave publica OpenSSH, sem chave privada.')
    fingerprint=run(['ssh-keygen','-lf',authorized_keys,'-E','sha256'],capture_output=True,text=True).stdout.strip()
    print('Chave publica usada:',fingerprint)
    help_check('install',['--no-recommends','--no-sparse','--filesystem','--add','--no-split'])
    help_check('export',['--no-install'])
    for config_key,expected in [('device',CONFIG['device']),('ui','none'),('service_manager','openrc'),
                         ('user','victor'),('hostname','moto-g5-server'),('timezone','America/Sao_Paulo')]:
        # Use the real config writer, then verify the resulting config through the CLI.
        pmb('config',config_key,expected)
        value=pmb('config',config_key,capture_output=True,text=True).stdout.strip()
        if expected not in value: raise RuntimeError('Configuracao nao confirmada: '+config_key)
    info=pmb('deviceinfo_parse',CONFIG['device'],capture_output=True,text=True).stdout
    (BUILD/'deviceinfo.txt').write_text(info)
    recipes=pmb('apkbuild_parse','device-qcom-msm8953','postmarketos-base','postmarketos-base-openrc',capture_output=True,text=True).stdout
    (BUILD/'selected-apkbuilds.txt').write_text(recipes)
    if 'aarch64' not in info: raise RuntimeError('Arquitetura do port nao confirmada.')
    version=pmb('--version',capture_output=True,text=True).stdout.strip()
    # All package names are checked by the selected repositories' actual resolver.
    # No graphics/meta-UI packages are added here. A resolver failure blocks the build.
    print('O instalador oficial pode solicitar uma senha local para victor. Nao use --password: ele pode registrar texto claro.')
    pmb('install','--no-recommends','--no-sparse','--no-split','--filesystem','ext4',
        '--add',','.join(CONFIG['packages']))
    export=BUILD/'pmbootstrap-export';export.mkdir(exist_ok=True)
    pmb('export','--no-install',str(export))
    source=(export/(CONFIG['device']+'.img')).resolve(strict=True)
    if not source.is_relative_to(WORK): raise RuntimeError('Imagem exportada nao pertence ao work isolado.')
    image=BUILD/'moto-g5-server.img'
    if image.exists(): raise RuntimeError('Imagem ja existe em build/: remova ou renomeie a copia antes de reconstruir.')
    run(['cp','--sparse=always','--reflink=auto',source,image])
    image.chmod(0o600)
    files=stage_overlay(authorized_keys)
    with mounted_root(image) as root:
        # Real ARM execution must work through binfmt/QEMU; never label it hardware validation.
        run(['sudo','chroot',root,'/bin/true'])
        # Copy only listed files. Do not overwrite ownership/modes of /home,
        # /home/victor or /tmp with the host's overlay directory metadata.
        for source,destination,mode in files:
            run(['sudo','install','-D','-m',format(mode,'o'),source,root/destination])
        run(['sudo','chroot',root,'/bin/sh','/tmp/configure-headless.sh'])
        run(['sudo','rm',root/'tmp/configure-headless.sh'])
    write_json(BUILD/'build-state.json',{'image':str(image),'pmbootstrap_version':version,
        'built_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'source_lock':json.loads((BASE/'sources.lock.json').read_text()),'configured':True})
    print('Imagem construida; execute validate-image.py e export-artifacts.py antes de considera-la pronta.')

if __name__=='__main__':
    try: main()
    except Exception as exc:
        write_json(BASE/'evidence/build-attempt.json',{'status':'blocked','error':str(exc),
            'image_built':False,'phone_modified':False})
        print('CONSTRUCAO BLOQUEADA:',exc)
        raise SystemExit(2)
