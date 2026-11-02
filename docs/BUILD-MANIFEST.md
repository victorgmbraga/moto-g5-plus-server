# Manifesto da imagem final

Imagem privada para Motorola Moto G5 Plus XT1683 (potter), somente sudo; primeiro acesso USB.
Não contém perfil/senha Wi-Fi. Preserva o hash da senha administrativa definida anteriormente.

- Finalização: 2026-11-02T00:33:46.032424+00:00
- Base: postmarketOS v26.06 estável; pmbootstrap 3.12.1.
- Dispositivo: qcom-msm8953; aarch64; interface none; OpenRC.
- Hostname: moto-g5-server; usuário: victor.
- Kernel: 7.0.9-r0
- Tamanho raw: 1372585984 bytes (1309 MiB).
- Pacotes: 206; sudo presente, doas ausente; sem ambiente gráfico.
- Integridade: boot ext2 e rootfs ext4 com e2fsck -fn, código 0.
- ARM emulado: sshd.pam -t/-T, visudo e política sudo passaram.
- SSH: chave pública Chave Padrão, root remoto proibido, senha inicial habilitada.
- Fingerprint da chave cliente: SHA256:mz/Lm8TA0woJ2m3AItU/kXrQjQv718liSRgMbqaDQ0c.
- Nenhuma chave privada cliente ou host reutilizável foi distribuída.
- Conteúdo antigo da PSK foi procurado em todos os bytes e removido dos blocos livres.
- Componentes de boot são os mesmos da imagem anteriormente iniciada neste XT1683.
- Esta revisão final não foi gravada/reiniciada no telefone: validação estática/emulada.
- No mesmo aparelho, a base anterior teve boot, SSH USB/Wi-Fi e tela apagada testados.
- Rootfs tem cerca de 778 MiB; expansão automática não foi observada. Não se promete ocupar toda a eMMC.

## Serviços habilitados

bootmisc, chronyd, dbus, devfs, dmesg, hostname, hwclock, killprocs, local, modules, moto-headless, moto-modem-rfs-setup, mount-ro, msm-firmware-loader, msm-firmware-loader-unpack, networkmanager, osclock, q6voiced, savecache, sshd, swclock-offset-boot, swclock-offset-shutdown, sysctl, syslog, tmpfs, udev, udev-postmount, udev-settle, udev-trigger

## Fontes fixadas

```json
{
  "pmbootstrap_tag": "3.12.1",
  "pmbootstrap_tag_object_sha": "0ad3fa31e022f8633cc34ac72bdf09657245b55a",
  "channel": "v26.06",
  "pmbootstrap_commit": "7d23010a125ca7386fec4e390d14128b6c24d266",
  "pmaports_commit": "2a8621d64d91647f7362eac59e7cdc091ff2bba8",
  "channels_commit": "e8461d5c5fd0fe4e542ab7c0411f5d21d2ec7c78"
}
```

## Artefatos SHA-256

```
233c702abdd0d86ded1134b95c39027a0ea0e812aac521cf14102af4b937e0bd  moto-g5-server.img
79dfe0e49238612bd27cde0d0f2b88c7b65d8917b1673df7529d494e93eeeb3c  lk2nd-msm8953-22.0.img
```

## Pacotes efetivamente presentes

| Pacote | Versão | Arquitetura |
|---|---|---|
| alpine-baselayout | 3.7.2-r1 | aarch64 |
| alpine-baselayout-data | 3.7.2-r1 | aarch64 |
| alpine-conf | 3.22.0-r0 | aarch64 |
| alpine-keys | 2.6-r0 | aarch64 |
| alpine-release | 3.24.3-r0 | aarch64 |
| alsa-lib | 1.2.15.3-r0 | aarch64 |
| apk-tools | 3.0.8-r0 | aarch64 |
| beebzzr | 0_git20251214-r0 | aarch64 |
| blkid | 2.42.3-r1 | aarch64 |
| boot-deploy | 0.23.0-r0 | aarch64 |
| bridge | 1.5-r5 | aarch64 |
| brotli-libs | 1.2.1-r0 | aarch64 |
| btrfs-progs | 6.17.1-r1 | aarch64 |
| btrfs-progs-openrc | 6.17.1-r1 | aarch64 |
| btrfs-progs-udev | 6.17.1-r1 | aarch64 |
| buffyboard | 3.2.0-r1 | aarch64 |
| busybox | 1.37.0-r31 | aarch64 |
| busybox-binsh | 1.37.0-r31 | aarch64 |
| busybox-extras | 1.37.0-r31 | aarch64 |
| busybox-mdev-openrc | 1.37.0-r31 | aarch64 |
| busybox-openrc | 1.37.0-r31 | aarch64 |
| bzip2 | 1.0.8-r6 | aarch64 |
| c-ares | 1.34.9-r0 | aarch64 |
| ca-certificates-bundle | 20261020-r0 | aarch64 |
| chrony | 4.8-r7 | aarch64 |
| chrony-common | 4.8-r7 | aarch64 |
| chrony-openrc | 4.8-r7 | aarch64 |
| cryptsetup | 2.8.6-r0 | aarch64 |
| cryptsetup-libs | 2.8.6-r0 | aarch64 |
| cryptsetup-openrc | 2.8.6-r0 | aarch64 |
| curl | 8.23.0-r0 | aarch64 |
| dbus | 1.16.2-r2 | aarch64 |
| dbus-daemon-launch-helper | 1.16.2-r2 | aarch64 |
| dbus-libs | 1.16.2-r2 | aarch64 |
| dbus-openrc | 1.16.2-r2 | aarch64 |
| device-mapper | 2.03.35-r3 | aarch64 |
| device-mapper-libs | 2.03.35-r3 | aarch64 |
| device-mapper-udev | 2.03.35-r3 | aarch64 |
| device-qcom-msm8953 | 13-r0 | aarch64 |
| device-qcom-msm8953-udev | 13-r0 | aarch64 |
| devicepkg-utils | 0.3.2-r0 | aarch64 |
| dosfstools | 4.2-r2 | aarch64 |
| e2fsprogs | 1.47.4-r0 | aarch64 |
| e2fsprogs-extra | 1.47.4-r0 | aarch64 |
| e2fsprogs-libs | 1.47.4-r0 | aarch64 |
| eudev | 3.2.14-r6 | aarch64 |
| eudev-libs | 3.2.14-r6 | aarch64 |
| eudev-openrc | 3.2.14-r6 | aarch64 |
| f2fs-tools | 1.16.0-r4 | aarch64 |
| f2fs-tools-libs | 1.16.0-r4 | aarch64 |
| firmware-qcom-adreno-a530 | 20260110-r1 | aarch64 |
| firmware-qcom-msm8953 | 4-r0 | aarch64 |
| font-terminus | 4.49.1-r4 | aarch64 |
| gdbm | 1.26-r0 | aarch64 |
| generate-kernel-cmdline | 1.0-r0 | aarch64 |
| glib | 2.88.1-r1 | aarch64 |
| htop | 3.5.3-r0 | aarch64 |
| ifupdown-ng | 0.13.0-r0 | aarch64 |
| ifupdown-ng-wifi | 0.13.0-r0 | aarch64 |
| inih | 62-r0 | aarch64 |
| iskey | 1-r2 | aarch64 |
| jansson | 2.15.0-r0 | aarch64 |
| json-c | 0.18-r1 | aarch64 |
| kmod | 34.2-r1 | aarch64 |
| kmod-libs | 34.2-r1 | aarch64 |
| libapk | 3.0.8-r0 | aarch64 |
| libblkid | 2.42.3-r1 | aarch64 |
| libbz2 | 1.0.8-r6 | aarch64 |
| libcap2 | 2.78-r0 | aarch64 |
| libcom_err | 1.47.4-r0 | aarch64 |
| libcrypto3 | 3.5.9-r0 | aarch64 |
| libcurl | 8.23.0-r0 | aarch64 |
| libeconf | 0.8.3-r0 | aarch64 |
| libedit | 20260508.3.1-r1 | aarch64 |
| libelogind | 255.24-r0 | aarch64 |
| libevdev | 1.13.6-r0 | aarch64 |
| libevent | 2.1.13-r0 | aarch64 |
| libexpat | 2.9.0-r0 | aarch64 |
| libfdisk | 2.42.3-r1 | aarch64 |
| libffi | 3.5.2-r1 | aarch64 |
| libgcc | 15.2.0-r5 | aarch64 |
| libgudev | 238-r1 | aarch64 |
| libidn2 | 2.3.8-r0 | aarch64 |
| libinput-libs | 1.31.3-r0 | aarch64 |
| libinput-udev | 1.31.3-r0 | aarch64 |
| libintl | 1.0-r0 | aarch64 |
| liblastlog2 | 2.42.3-r1 | aarch64 |
| libmbim | 1.34.0-r1 | aarch64 |
| libmbim-udev | 1.34.0-r1 | aarch64 |
| libmount | 2.42.3-r1 | aarch64 |
| libncursesw | 6.6_p20260516-r0 | aarch64 |
| libndp | 1.9-r1 | aarch64 |
| libnl3 | 3.11.0-r0 | aarch64 |
| libnm | 1.52.2-r0 | aarch64 |
| libpanelw | 6.6_p20260516-r0 | aarch64 |
| libpsl | 0.21.5-r3 | aarch64 |
| libqmi | 1.38.0_git20260414-r0 | aarch64 |
| libqrtr-glib | 1.4.0-r0 | aarch64 |
| libseccomp | 2.6.1-r0 | aarch64 |
| libsmartcols | 2.42.3-r1 | aarch64 |
| libssl3 | 3.5.9-r0 | aarch64 |
| libstdc++ | 15.2.0-r5 | aarch64 |
| libunistring | 1.4.2-r0 | aarch64 |
| libuuid | 2.42.3-r1 | aarch64 |
| linux-pam | 1.7.1-r2 | aarch64 |
| linux-postmarketos-qcom-msm8953 | 7.0.9-r0 | aarch64 |
| lk2nd-msm8953 | 22.0-r0 | aarch64 |
| logbookd | 0.2.4-r3 | aarch64 |
| logbookd-openrc | 0.2.4-r3 | aarch64 |
| losetup | 2.42.3-r1 | aarch64 |
| lsof | 4.99.6-r0 | aarch64 |
| lz4 | 1.10.0-r1 | aarch64 |
| lzo | 2.10-r5 | aarch64 |
| mdev-conf | 4.10-r0 | aarch64 |
| merge-usr | 1.0.3_git20260218-r0 | aarch64 |
| mkbootimg-osm0sis | 2021.08.06-r1 | aarch64 |
| mount | 2.42.3-r1 | aarch64 |
| mpdecimal | 4.0.1-r0 | aarch64 |
| msm-firmware-loader | 1.8.0-r2 | aarch64 |
| msm-firmware-loader-openrc | 1.8.0-r2 | aarch64 |
| msm-modem-uim-selection | 13-r1 | aarch64 |
| msm-modem-uim-selection-openrc | 13-r1 | aarch64 |
| mtdev | 1.1.7-r0 | aarch64 |
| musl | 1.2.6-r3 | aarch64 |
| musl-utils | 1.2.6-r3 | aarch64 |
| nano | 9.3-r0 | aarch64 |
| ncurses-terminfo-base | 6.6_p20260516-r0 | aarch64 |
| networkmanager | 1.52.2-r0 | aarch64 |
| networkmanager-cli | 1.52.2-r0 | aarch64 |
| networkmanager-openrc | 1.52.2-r0 | aarch64 |
| networkmanager-wifi | 1.52.2-r0 | aarch64 |
| nghttp2-libs | 1.70.0-r0 | aarch64 |
| nspr | 4.38.2-r0 | aarch64 |
| nss | 3.124-r0 | aarch64 |
| openrc | 0.63.2-r0 | aarch64 |
| openrc-user-pam | 0.63.2-r0 | aarch64 |
| openssh-keygen | 10.3_p1-r1 | aarch64 |
| openssh-server-common | 10.3_p1-r1 | aarch64 |
| openssh-server-common-openrc | 10.3_p1-r1 | aarch64 |
| openssh-server-pam | 10.3_p1-r1 | aarch64 |
| parted | 3.7-r0 | aarch64 |
| pcre2 | 10.49-r0 | aarch64 |
| pcsc-lite-libs | 2.4.0-r4 | aarch64 |
| popt | 1.19-r4 | aarch64 |
| postmarketos-base | 62-r0 | aarch64 |
| postmarketos-base-apk | 62-r0 | aarch64 |
| postmarketos-base-nofde | 62-r0 | aarch64 |
| postmarketos-base-openrc | 62-r0 | aarch64 |
| postmarketos-base-ssh | 62-r0 | aarch64 |
| postmarketos-base-sudo | 62-r0 | aarch64 |
| postmarketos-baselayout | 62-r0 | aarch64 |
| postmarketos-initramfs | 3.11.0-r1 | aarch64 |
| postmarketos-keys | 1-r1 | aarch64 |
| postmarketos-mkinitfs | 2.11.0-r0 | aarch64 |
| postmarketos-release | 62-r0 | aarch64 |
| postmarketos-zram | 3-r0 | aarch64 |
| postmarketos-zram-openrc | 3-r0 | aarch64 |
| pyc | 3.14.10-r1 | aarch64 |
| python3 | 3.14.10-r1 | aarch64 |
| python3-pyc | 3.14.10-r1 | aarch64 |
| python3-pycache-pyc0 | 3.14.10-r1 | aarch64 |
| q6voiced | 0.2.1-r0 | aarch64 |
| q6voiced-openrc | 0.2.1-r0 | aarch64 |
| qbootctl | 0.2.2-r1 | aarch64 |
| qbootctl-openrc | 0.2.2-r1 | aarch64 |
| qmi-utils | 1.38.0_git20260414-r0 | aarch64 |
| qrtr | 1.2-r1 | aarch64 |
| qrtr-libs | 1.2-r1 | aarch64 |
| readline | 8.3.3-r1 | aarch64 |
| rmtfs | 1.3-r0 | aarch64 |
| rmtfs-openrc | 1.3-r0 | aarch64 |
| rmtfs-udev | 1.3-r0 | aarch64 |
| runuser | 2.42.3-r1 | aarch64 |
| scanelf | 1.3.9-r1 | aarch64 |
| setarch | 2.42.3-r1 | aarch64 |
| skalibs-libs | 2.15.0.0-r0 | aarch64 |
| soc-qcom-msm8953 | 19-r0 | aarch64 |
| soc-qcom-msm8953-modem | 19-r0 | aarch64 |
| soc-qcom-msm8953-modem-openrc | 19-r0 | aarch64 |
| soc-qcom-msm8953-ucm | 19-r0 | aarch64 |
| sqlite-libs | 3.53.4-r0 | aarch64 |
| ssl_client | 1.37.0-r31 | aarch64 |
| sudo | 1.9.17_p2-r2 | aarch64 |
| swclock-offset | 0.3.0-r0 | aarch64 |
| swclock-offset-openrc | 0.3.0-r0 | aarch64 |
| tmux | 3.7c-r0 | aarch64 |
| tqftpserv | 1.1.1-r0 | aarch64 |
| tqftpserv-openrc | 1.1.1-r0 | aarch64 |
| tzdata | 2026e-r0 | aarch64 |
| udev-init-scripts | 35-r1 | aarch64 |
| udev-init-scripts-openrc | 35-r1 | aarch64 |
| umount | 2.42.3-r1 | aarch64 |
| unudhcpd | 0.3.0-r0 | aarch64 |
| unudhcpd-openrc | 0.3.0-r0 | aarch64 |
| userspace-rcu | 0.15.3-r0 | aarch64 |
| util-linux-login | 2.42.3-r1 | aarch64 |
| util-linux-misc | 2.42.3-r1 | aarch64 |
| utmps-libs | 0.1.3.3-r0 | aarch64 |
| wpa_supplicant | 2.11-r4 | aarch64 |
| wpa_supplicant-openrc | 2.11-r4 | aarch64 |
| xfsprogs | 7.0.1-r0 | aarch64 |
| xfsprogs-extra | 7.0.1-r0 | aarch64 |
| xz | 5.8.4-r0 | aarch64 |
| xz-libs | 5.8.4-r0 | aarch64 |
| zlib | 1.3.2-r1 | aarch64 |
| zstd-libs | 1.5.7-r2 | aarch64 |

## Limpeza local

No equipamento original, em 2026-11-01T21:41:21.949427-03:00, as arvores de construcao e imagens anteriores
foram removidas. Liberacao observada: 17174679552 bytes.
Backups exclusivos do Android preservados em ~/moto-g5-backup-original
com hashes das seis particoes conferidos antes da remocao dos originais.
Esta limpeza nao modificou o telefone.
