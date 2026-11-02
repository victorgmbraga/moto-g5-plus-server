#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
from common import BASE, BUILD, mounted_root, regular_project_file, run, sha256, write_json
from imageaudit import audit

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('image',nargs='?',default=str(BUILD/'moto-g5-server.img'))
    parser.add_argument('--emulated',action='store_true')
    args=parser.parse_args()
    image=regular_project_file(args.image)
    report=audit(image)
    report['image']=str(image)
    report['emulated_sshd_test']=False
    if report['passed'] and args.emulated:
        with tempfile.TemporaryDirectory(prefix='potter-sshd-validation-') as tmp:
            key=Path(tmp)/'key'
            run(['ssh-keygen','-q','-t','ed25519','-N','','-f',key])
            with mounted_root(image,readonly=True) as root:
                target=root/'run/headless-validate'
                if not target.is_dir():raise RuntimeError('Diretorio de validacao nao preparado.')
                run(['sudo','mount','--bind',tmp,target])
                try:
                    command='/usr/sbin/sshd.pam -t -h /run/headless-validate/key && /usr/sbin/sshd.pam -T -h /run/headless-validate/key -C user=victor,host=moto-g5-server,addr=127.0.0.1'
                    effective=run(['sudo','chroot',root,'/bin/sh','-c',command],capture_output=True,text=True).stdout
                    policy=dict(line.split(' ',1) for line in effective.splitlines() if ' ' in line)
                    for name,value in [('permitrootlogin','no'),('pubkeyauthentication','yes'),('passwordauthentication','yes')]:
                        if policy.get(name)!=value:raise RuntimeError('Politica SSH efetiva incorreta: '+name)
                    run(['sudo','chroot',root,'/bin/sh','-c',
                         '/usr/sbin/visudo -cf /etc/sudoers && su -s /bin/sh victor -c "id -u" && if su -s /bin/sh victor -c "sudo -n /bin/true"; then exit 1; else echo SUDO_PASSWORD_REQUIRED; fi'],capture_output=True,text=True)
                    report['emulated_sshd_test']=True
                    report['effective_ssh_policy']={k:policy.get(k) for k in ['permitrootlogin','pubkeyauthentication','passwordauthentication','allowusers']}
                finally:run(['sudo','umount',target])
    report['sha256']=sha256(image)
    report['bytes']=image.stat().st_size
    write_json(BUILD/'validation.json',report)
    if not report['passed']:raise RuntimeError('; '.join(report['errors']))
    print('Validacao estatica passou; teste ARM de sshd:',report['emulated_sshd_test'])
    print('Boot, Wi-Fi e SSH no hardware desta imagem: NAO TESTADOS.')

if __name__=='__main__':
    try:main()
    except Exception as exc:
        write_json(BASE/'evidence/validation-attempt.json',{'passed':False,'error':str(exc)})
        print('VALIDACAO BLOQUEADA/REPROVADA:',exc)
        raise SystemExit(2)
