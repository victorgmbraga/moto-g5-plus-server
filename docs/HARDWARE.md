# Hardware e decisões

O aparelho identificado foi um Motorola Moto G5 Plus XT1683 brasileiro, `potter_nt`, revisão P3B/0x83B0. O port utilizado é `device-qcom-msm8953`, ARM64, com kernel 7.0.9 e DTB `msm8953-motorola-potter.dtb`. O DTB da imagem preservada continha `motorola,potter` e board-id 0x46/0x83a0. O lk2nd 22.0 com QCDT detectou o aparelho; é carregado pelo bootloader Motorola a partir de `boot` e fornece a interface de boot/fastboot secundária.

A imagem gravada na experiência anterior é um disco raw dentro de `userdata`, com tabela de partições interna: boot ext2 e raiz ext4. Não confundir a tabela interna com a tabela de partições física da eMMC. A raiz começou com cerca de 778 MiB utilizáveis. Depois, a partição interna já estava grande e o ext4 foi ampliado online para cerca de 23,4 GiB no aparelho; não foi necessário alterar a tabela. A expansão prévia da partição não foi observada e não pode ser atribuída a um mecanismo específico. Para uma nova instalação verifique `df`, `/proc/mounts`, `/proc/partitions` e o backing do loop antes de decidir como expandir.

No hardware houve boot, SSH via USB 172.16.42.1, Wi-Fi WPA2, sudo e tela apagada. WPA3, outro SKU e a revisão final da imagem não foram testados. O XT1686 indiano não comprova compatibilidade de hardware, DTB, USB ou firmware do XT1683. RETBR deve ser confirmado no dispositivo antes da recuperação Android. O modem/persist contém dados individuais; nunca os copie de outro aparelho.

Sem GUI, OpenRC inicia SSH, NetworkManager, D-Bus, chrony, syslog e o serviço local `moto-headless`, que coloca o brilho em zero. Não há ajustes agressivos de clocks, reguladores ou térmica. A configuração deixa zram desativado, mesmo que a base instale seus pacotes. Logs em `/var/log/messages` usam rotação limitada. O SSH permite chave e senha inicialmente, proíbe root direto e usa sudo com senha. O Wi-Fi é configurado no primeiro acesso e mantido no aparelho, não no Git.

As revisões dos fontes foram registradas no manifesto e em `sources.lock.json`. As dependências de firmware/modem permanecem pois podem ser necessárias ao hardware, mesmo em um servidor sem interface gráfica.
