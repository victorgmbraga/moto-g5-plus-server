#!/usr/bin/env python3
import json
import os
from pathlib import Path
import shutil
import tempfile
from common import BASE, BUILD, CONFIG, extract_partition, partitions, regular_project_file, run, sha256
from imageaudit import Ext4

def main():
    os.umask(0o077)
    validation=json.loads((BUILD/'validation.json').read_text())
    build=json.loads((BUILD/'build-state.json').read_text())
    image=regular_project_file(build['image'])
    if not validation.get('passed') or not validation.get('emulated_sshd_test'):
        raise RuntimeError('Exportacao exige filesystem aprovado e teste ARM de sshd realizado.')
    if str(image)!=validation['image'] or sha256(image)!=validation['sha256']:
        raise RuntimeError('Imagem mudou depois da validacao.')
    out=BASE/'artifacts';out.mkdir(exist_ok=True,mode=0o700);out.chmod(0o700)
    target=out/'moto-g5-server.img'
    loader=out/'lk2nd-msm8953-22.0.img'
    if not loader.exists() or sha256(loader)!=CONFIG['lk2nd_sha256']:
        raise RuntimeError('Coloque antes em artifacts/ o lk2nd revisado com hash correto.')
    if target.exists(): raise RuntimeError('Artefato ja existe; mova-o antes de exportar.')
    run(['cp','--sparse=always','--reflink=auto',image,target]);target.chmod(0o600)
    with tempfile.TemporaryDirectory(prefix='potter-export-') as tmp:
        boot=Path(tmp)/'boot.img'
        extract_partition(image,partitions(image)[0],boot)
        fs=Ext4(boot)
        for name in ['vmlinuz','initramfs','msm8953-motorola-potter.dtb']:
            destination=out/name;destination.write_bytes(fs.read('/'+name));destination.chmod(0o600)
    assets=[out/x for x in ['moto-g5-server.img','lk2nd-msm8953-22.0.img','vmlinuz','initramfs','msm8953-motorola-potter.dtb']]
    hashes=''.join(sha256(path)+'  '+path.name+'\n' for path in assets)
    (out/'SHA256SUMS').write_text(hashes)
    lines=['# BUILD-MANIFEST','', '**CONSTRUIDA E VALIDADA ESTATICAMENTE/EMULACAO; NAO INSTALADA NO TELEFONE.**','',
           'Imagem privada: contem hash de senha e chave publica autorizada. Nao publicar.', '',
           '- Data: '+build['built_at'], '- Canal: '+CONFIG['release'],
           '- pmbootstrap: '+build['pmbootstrap_version'], '- Port: qcom-msm8953 / motorola,potter / XT1683',
           '- Arquitetura: aarch64', '- UI: none; OpenRC', '- Kernel instalado: '+str(validation['kernel']),
           '- Tamanho raw: '+str(target.stat().st_size)+' bytes',
           '- SSH: victor, chave publica confirmada; root remoto proibido; senha inicial conservada.',
           '- Servicos: '+', '.join(validation['services']),
           '- Hardware desta imagem: boot/Wi-Fi/SSH NAO testados.', '', '## Revisoes', '',
           '```json',json.dumps(build['source_lock'],indent=2),'```','', '## Artefatos SHA-256','','```',hashes.strip(),'```','',
           '## Pacotes efetivamente instalados','','| Pacote | Versao | Arquitetura |','|---|---|---|']
    lines += ['| '+x['P']+' | '+x.get('V','?')+' | '+x.get('A','?')+' |' for x in sorted(validation['packages'],key=lambda x:x['P'])]
    (out/'BUILD-MANIFEST.md').write_text('\n'.join(lines)+'\n')
    for name in ['INSTALL.md','RECOVERY.md']:
        shutil.copyfile(BASE/'docs'/name,out/name)
    (out/'README-NOT-READY.md').unlink(missing_ok=True)
    print('Artefatos exportados em',out,'(privados; nenhum procedimento de instalacao executado).')

if __name__=='__main__':
    try:main()
    except Exception as exc:
        print('EXPORTACAO BLOQUEADA:',exc)
        raise SystemExit(2)
