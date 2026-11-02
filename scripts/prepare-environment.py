#!/usr/bin/env python3
import json
import os
from pathlib import Path
import re
import subprocess
from common import BASE, BUILD, SOURCES, CONFIG, preflight, pmb, run, write_json

def channel_matches(status, release):
    # pmbootstrap pode prefixar cada linha com [HH:MM:SS].
    pattern = r'^\s*(?:\[[^\]\n]+\]\s*)?Channel\s*:\s*' + re.escape(release) + r'(?=\s|$)'
    return re.search(pattern, status, re.IGNORECASE | re.MULTILINE) is not None

def main():
    os.umask(0o077)
    report = preflight()
    host = ['git', 'python3', 'openssl', 'ca-certificates', 'e2fsprogs', 'util-linux',
            'qemu-user-static', 'binfmt-support', 'rsync', 'device-tree-compiler', 'openssh-client']
    if any(not report['programs'][x] for x in ['rsync','qemu-aarch64-static','dtc']):
        run(['sudo','apt-get','update'])
        run(['sudo','apt-get','install','-y',*host])
    SOURCES.mkdir(exist_ok=True); BUILD.mkdir(exist_ok=True)
    lockpath = BASE/'sources.lock.json'
    if lockpath.exists():
        lock = json.loads(lockpath.read_text())
    else:
        remote='https://gitlab.postmarketos.org/postmarketOS/pmbootstrap.git'
        listing=run(['git','ls-remote','--tags','--refs',remote],capture_output=True,text=True).stdout
        releases=[]
        for line in listing.splitlines():
            digest,ref=line.split()
            tag=ref.removeprefix('refs/tags/')
            if re.fullmatch(r'v?\d+\.\d+\.\d+',tag):releases.append((tag,digest))
        if not releases: raise RuntimeError('Nao foi possivel confirmar uma release estavel do pmbootstrap.')
        tag,tag_digest=max(releases,key=lambda x:tuple(map(int,x[0].lstrip('v').split('.'))))
        lock = {'pmbootstrap_tag':tag, 'pmbootstrap_tag_object_sha':tag_digest, 'channel':CONFIG['release']}
    for name, ref in [('pmbootstrap',lock['pmbootstrap_tag']),('pmaports',CONFIG['release'])]:
        path = SOURCES/name
        if not path.exists():
            run(['git','clone','--branch',ref,'--single-branch','https://gitlab.postmarketos.org/postmarketOS/'+name+'.git',path])

        if subprocess.check_output(['git','-C',str(path),'status','--porcelain'],text=True).strip():
            raise RuntimeError(name+': checkout contem alteracoes; nao sera modificado.')
        if lock.get(name+'_commit'):
            run(['git','-C',path,'checkout','--detach',lock[name+'_commit']])
        commit = subprocess.check_output(['git','-C',str(path),'rev-parse','HEAD'],text=True).strip()
        if name=='pmbootstrap':
            tag_object=subprocess.check_output(['git','-C',str(path),'rev-parse',lock['pmbootstrap_tag']],text=True).strip()
            if tag_object!=lock['pmbootstrap_tag_object_sha']:raise RuntimeError('Tag pmbootstrap mudou na origem.')
        if lock.get(name+'_commit') not in [None,commit]:
            raise RuntimeError(name+': checkout diverge do lock; nao atualizo silenciosamente.')
        if subprocess.check_output(['git','-C',str(path),'status','--porcelain'],text=True).strip():
            raise RuntimeError(name+': checkout contem alteracoes nao revisadas.')
        lock[name+'_commit'] = commit
    write_json(lockpath,lock)
    # O init real cria/migra o formato de config da versao instalada. Sem CFG inventado.
    if not (BUILD/'pmbootstrap.cfg').exists():
        print('Primeira configuracao oficial: selecione v26.06, qcom/msm8953, none, OpenRC, victor.')
        pmb('init')
    for key,value in [('device',CONFIG['device']),('ui','none'),('service_manager','openrc'),
                      ('user','victor'),('hostname','moto-g5-server'),('timezone','America/Sao_Paulo')]:
        pmb('config',key,value)
    status = pmb('status',capture_output=True,text=True).stdout
    (BUILD/'pmbootstrap-status.txt').write_text(status)
    if not channel_matches(status,CONFIG['release']):
        raise RuntimeError('Canal pmbootstrap nao confirmado como '+CONFIG['release']+'; revise build/pmbootstrap-status.txt.')
    pmb('--version')
    print('Ferramentas e fontes prontas. O lock registra os commits efetivamente obtidos.')

if __name__ == '__main__':
    try: main()
    except Exception as exc:
        write_json(BASE/'evidence/prepare-status.json',{'status':'blocked','error':str(exc)})
        print('BLOQUEADO:',exc)
        raise SystemExit(2)
