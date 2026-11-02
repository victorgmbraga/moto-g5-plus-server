"""Read-only inspection of real ext4 root/boot filesystems; never mounts devices."""
import base64
import hashlib
from pathlib import Path
import re
import struct
import subprocess
import tempfile
from common import BASE, CONFIG, PRIVATE, extract_partition, partitions

FORBIDDEN = re.compile(r'^(?:postmarketos-ui-(?!none$)|phosh(?:-|$)|phoc$|plasma(?:-|$)|gnome-shell|gdm$|sddm$|greetd(?:-|$)|tinydm(?:-|$)|weston(?:-|$)|sway(?:-|$)|sxmo(?:-|$)|xorg-server|xwayland$|firefox(?:-|$)|chromium(?:-|$)|modemmanager(?:-|$)|geoclue(?:-|$)|mmsd(?:-|$)|vvmd(?:-|$)|megapixels$|chatty$|calls$|pulseaudio(?:-|$)|pipewire(?:-|$))')

def installed_packages(text):
    result=[]
    for block in text.split('\n\n'):
        row={}
        for line in block.splitlines():
            if len(line)>1 and line[1]==':' and line[0] in ['P','V','A','D']:
                row[line[0]]=line[2:]
        if 'P' in row: result.append(row)
    return result

def fdt_properties(data):
    if len(data)<40: raise ValueError('DTB truncado.')
    values=struct.unpack_from('>10I',data)
    magic,total,structure,strings,_,_,_,_,strings_size,structure_size=values
    if magic!=0xd00dfeed or total>len(data) or strings+strings_size>total or structure+structure_size>total:
        raise ValueError('DTB invalido.')
    cursor=structure;end=structure+structure_size;stack=[];nodes={}
    while cursor<end:
        token=struct.unpack_from('>I',data,cursor)[0];cursor+=4
        if token==1:
            stop=data.index(b'\0',cursor,end)
            stack.append(data[cursor:stop].decode());cursor=(stop+4)&~3
            nodes['/'+('/'.join(x for x in stack if x))]={}
        elif token==2:
            stack.pop()
        elif token==3:
            length,nameoff=struct.unpack_from('>II',data,cursor);cursor+=8
            if cursor+length>end or nameoff>=strings_size:raise ValueError('Propriedade DTB fora dos limites.')
            stop=data.index(b'\0',strings+nameoff,strings+strings_size)
            name=data[strings+nameoff:stop].decode()
            nodes['/'+('/'.join(x for x in stack if x))][name]=data[cursor:cursor+length]
            cursor=(cursor+length+3)&~3
        elif token==4: pass
        elif token==9: return nodes
        else: raise ValueError('Token DTB invalido.')
    raise ValueError('DTB sem token final.')

class Ext4:
    def __init__(self,path): self.path=Path(path)
    def call(self,command):
        p=subprocess.run(['debugfs','-R',command,str(self.path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if p.returncode or any(x in p.stderr for x in [b'File not found',b'not found by',b'short read',b'not a directory']):
            raise FileNotFoundError(command.split(' ',1)[-1])
        return p.stdout
    def read(self,path):
        # Follow final short symlinks safely inside the filesystem.
        for _ in range(12):
            info=self.call('stat '+path).decode(errors='replace')
            m=re.search(r'Fast link dest: "([^"]+)"',info)
            if not m: return self.call('cat '+path)
            destination=m.group(1)
            if destination.startswith('/'):path=destination
            else:
                import posixpath
                path=posixpath.normpath(posixpath.join(str(Path(path).parent),destination))
        raise ValueError('Ciclo de symlinks.')
    def text(self,path): return self.read(path).decode('utf-8')
    def stat(self,path):
        raw=self.call('stat '+path).decode()
        mode=re.search(r'Mode:\s+([0-7]+)',raw)
        uid=re.search(r'User:\s+(\d+)',raw);gid=re.search(r'Group:\s+(\d+)',raw)
        return {'mode':int(mode.group(1),8),'uid':int(uid.group(1)),'gid':int(gid.group(1))}
    def exists(self,path):
        try:self.call('stat '+path);return True
        except FileNotFoundError:return False

def audit(image):
    result={'scope':'static image only','hardware_tested':False,'errors':[]}
    def check(condition,message):
        if not condition: result['errors'].append(message)
    with tempfile.TemporaryDirectory(prefix='potter-image-audit-') as tmp:
        slices=[];result['filesystems']=[]
        for number,part in enumerate(partitions(image)):
            path=Path(tmp)/f'partition-{number}.img'
            extract_partition(image,part,path)
            fsck=subprocess.run(['e2fsck','-fn',str(path)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            check(fsck.returncode==0,'Integridade ext4 falhou na particao '+str(number))
            result['filesystems'].append({'partition':number,'e2fsck_exit_code':fsck.returncode,'read_only':True})
            slices.append(Ext4(path))
        boot,root=slices
        try:
            db=root.text('/lib/apk/db/installed')
        except FileNotFoundError:
            db=root.text('/usr/lib/sysimage/apk/installed')
        packages=installed_packages(db)
        result['packages']=packages
        names={x['P'] for x in packages}
        rejected=sorted(p for p in names if FORBIDDEN.search(p))
        check(not rejected,'Pacotes graficos/aplicacoes desnecessarias presentes: '+', '.join(rejected))
        check('postmarketos-base-systemd' not in names and 'openrc' in names,'Init nao e OpenRC.')
        check(root.exists('/etc/inittab') and 'openrc' in root.text('/etc/inittab'),'inittab nao inicializa OpenRC.')
        check(not root.exists('/.headless-image-build'),'Provisionamento da imagem nao terminou.')
        for required in ['device-qcom-msm8953','linux-postmarketos-qcom-msm8953','networkmanager','networkmanager-wifi','wpa_supplicant','chrony']:
            check(required in names,'Pacote obrigatorio ausente: '+required)
        check(any(p.startswith('openssh-server') for p in names),'OpenSSH server ausente.')
        try: elf=root.read('/bin/busybox')
        except FileNotFoundError:elf=root.read('/usr/bin/busybox')
        is_arm=elf[:4]==b'\x7fELF' and elf[4:6]==b'\x02\x01' and struct.unpack_from('<H',elf,18)[0]==183
        check(is_arm,'ELF nao e AArch64 little endian.')
        result['architecture']='aarch64' if is_arm else 'unknown'
        dtb=boot.read('/msm8953-motorola-potter.dtb')
        nodes=fdt_properties(dtb)
        check(b'motorola,potter\0' in nodes['/'].get('compatible',b''),'DTB nao e potter.')
        check(nodes['/'].get('qcom,board-id')==struct.pack('>II',0x46,0x83a0),'Board-id nao corresponde ao XT1683 P3B previamente medido.')
        kernel_config=boot.text('/config') if boot.exists('/config') else ''
        usb_enabled=any('usb@' in name and x.get('status',b'okay\0')==b'okay\0' for name,x in nodes.items())
        check(usb_enabled and re.search(r'^CONFIG_USB_GADGET=[ym]$',kernel_config,re.M) is not None,'Suporte estatico a USB gadget nao confirmado.')
        result['usb_mode_properties']=[x['dr_mode'].decode().strip('\0') for x in nodes.values() if 'dr_mode' in x]
        result['usb_network_hardware_tested']=False
        result['dtb_sha256']=hashlib.sha256(dtb).hexdigest()
        check(boot.exists('/vmlinuz') and boot.exists('/initramfs'),'Kernel/initramfs ausentes.')
        for path,expected in [('/etc/hostname','moto-g5-server'),('/etc/timezone','America/Sao_Paulo')]:
            if not root.exists(path):check(False,path+' ausente')
            else:check(root.text(path).strip()==expected,path+' incorreto')
        passwd=root.text('/etc/passwd')
        users=[line.split(':') for line in passwd.splitlines() if line.startswith('victor:')]
        check(len(users)==1 and int(users[0][2])>=1000,'Usuario victor ausente/incorreto.')
        if users:
            uid,gid=int(users[0][2]),int(users[0][3])
            home=root.stat('/home/victor')
            check(home['uid']==uid and home['gid']==gid,'Dono do home de victor incorreto.')
            for path,mode in [('/home/victor/.ssh',0o700),('/home/victor/.ssh/authorized_keys',0o600)]:
                if not root.exists(path):check(False,path+' ausente');continue
                s=root.stat(path);check(s['uid']==uid and s['gid']==gid and s['mode']==mode,'Permissoes incorretas: '+path)
        if root.exists('/home/victor/.ssh/authorized_keys'):
            actual=root.text('/home/victor/.ssh/authorized_keys').split()
            expected=(PRIVATE/'authorized_keys').read_text().split()
            check(len(expected)>=2 and expected[1] in actual,'Chave publica esperada nao provisionada.')
            if len(expected)>=2:
                fingerprint='SHA256:'+base64.b64encode(hashlib.sha256(base64.b64decode(expected[1])).digest()).decode().rstrip('=')
                result['ssh_public_key_fingerprint']=fingerprint
        shadow=root.text('/etc/shadow')
        hashes=[line.split(':')[1] for line in shadow.splitlines() if line.startswith('victor:')]
        check(len(hashes)==1 and hashes[0].startswith('$'),'victor precisa de senha local definida para sudo/recuperacao inicial.')
        check('sudo' in names and 'doas' not in names, 'Pacotes sudo/doas incorretos.')
        check((root.exists('/etc/sudoers') and '%wheel' in root.text('/etc/sudoers')) or (root.exists('/etc/sudoers.d/10-wheel') and '%wheel' in root.text('/etc/sudoers.d/10-wheel')), 'Politica sudo deve autorizar wheel; verificar configuracao.')
        for service in CONFIG['required_services']:
            check(root.exists('/etc/runlevels/default/'+service),'Servico nao habilitado: '+service)
        policy=root.text('/etc/ssh/sshd_config.d/00-moto-headless.conf') if root.exists('/etc/ssh/sshd_config.d/00-moto-headless.conf') else ''
        check('PermitRootLogin no' in policy and 'PasswordAuthentication yes' in policy,'Politica SSH inicial incorreta.')
        profiles = root.call('ls -p /etc/NetworkManager/system-connections').decode(errors='replace') if root.exists('/etc/NetworkManager/system-connections') else ''
        check('.nmconnection/' not in profiles, 'Perfil NetworkManager inesperado; verificar credenciais.')
        result['first_access'] = 'USB; Wi-Fi sera configurado depois'
        check(root.exists('/etc/conf.d/syslog') and '-s 256 -b 3' in root.text('/etc/conf.d/syslog'),'Rotacao persistente de logs nao configurada.')
        if root.exists('/etc/fstab'):
            for line in root.text('/etc/fstab').splitlines():
                fields=line.split()
                if len(fields)>2 and not line.lstrip().startswith('#'):
                    check(not(fields[1] in ['/var','/var/log'] and fields[2]=='tmpfs'),'Logs em tmpfs nao sao persistentes.')
        # Inspect actual inode paths recorded by apk; exported payloads never include home private keys.
        host_keys=root.call('ls -p /etc/ssh').decode(errors='replace')
        check(re.search(r'/ssh_host_[^/]+_key/',host_keys) is None,'Chave privada de host distribuida na imagem.')
        for path in ['/home/victor/.ssh/id_ed25519','/home/victor/.ssh/id_rsa','/home/victor/.ssh/moto-g5-plus-nura']:
            check(not root.exists(path),'Chave privada de cliente inesperada: '+path)
        private_markers=re.compile(rb'^-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----|^PuTTY-User-Key-File-')
        dump=Path(tmp)/'key-scan';dump.mkdir(mode=0o700)
        for namespace in ['/home','/root','/etc/ssh','/etc/ssl/private']:
            if not root.exists(namespace):continue
            target=dump/namespace.strip('/').replace('/','_');target.mkdir()
            root.call('rdump '+namespace+' '+str(target))
            for file in target.rglob('*'):
                if file.is_file() and not file.is_symlink():
                    with file.open('rb') as f:header=f.read(256)
                    check(private_markers.search(header) is None,'Chave privada encontrada em '+namespace+'/'+file.name)
        result['services']=CONFIG['required_services']
        result['kernel']=next((x['V'] for x in packages if x['P']=='linux-postmarketos-qcom-msm8953'),None)
    result['passed']=not result['errors']
    return result
