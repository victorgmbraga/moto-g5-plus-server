# Moto G5 Plus XT1683 — instalação da imagem headless

As imagens ficam fora do Git; uma construção é exportada em `artifacts/`. Não há scripts automáticos de flash. Se o aparelho ainda estiver em Android stock ou com bootloader bloqueado, comece por [STOCK-TO-HEADLESS.md](STOCK-TO-HEADLESS.md). Os comandos abaixo pressupõem o exemplar identificado, com backups verificados e bootloader desbloqueado.
**Gravar userdata apaga todo o conteúdo atual dessa partição.**

## Conteúdo e compatibilidade

- `moto-g5-server.img`: imagem raw com boot ext2 e rootfs ext4 internos.
- `lk2nd-msm8953-22.0.img`: loader upstream com QCDT, reconhecido neste aparelho.
- `SHA256SUMS`, `BUILD-MANIFEST.md`, este guia e `RECOVERY.md`.

Destino: Motorola Moto G5 Plus brasileiro XT1683, potter/potter_nt, identificado
anteriormente com revisão P3B/0x83B0 e DTB board-id 0x46/0x83a0. RETBR deve ser
confirmado antes de selecionar firmware Android. Não presumir equivalência com
XT1686. Esta revisão final foi validada estaticamente e em ARM emulado; não foi
gravada no telefone durante a limpeza. A base e os mesmos componentes de boot
já iniciaram neste XT1683, inclusive SSH USB/Wi-Fi.

postmarketOS v26.06, kernel 7.0.9, ARM64, OpenRC, sem interface gráfica.
Hostname `moto-g5-server`, usuário `victor`, somente `sudo`.
Nenhuma rede ou senha Wi-Fi está pré-configurada.

## Preparar o computador

Use Linux com `fastboot`, cabo de dados confiável e alimentação estável.
No Mint/Ubuntu, se necessário:

```sh
sudo apt install fastboot
cd /caminho/para/moto-g5-plus-nura-headless/artifacts
sha256sum -c SHA256SUMS
```

Todos os arquivos devem retornar `OK`. Preserve fora do Git os backups exclusivos
do aparelho e confirme sua integridade. Backups parciais não são um Android completo.
O bootloader deve estar desbloqueado. Se estiver bloqueado, siga o procedimento
oficial e as condições descritas em `STOCK-TO-HEADLESS.md` antes de continuar.

## Identificar o modo Fastboot

```sh
fastboot devices
```

Substitua `SERIAL` nos comandos pelo identificador exibido. No Fastboot original
Motorola, consulte produto e SKU e exija potter/potter_nt e XT1683:

```sh
fastboot -s SERIAL getvar product
fastboot -s SERIAL getvar sku
fastboot -s SERIAL getvar securestate
```

Se o aparelho já estiver no lk2nd, consulte:

```sh
fastboot -s SERIAL getvar product
fastboot -s SERIAL getvar lk2nd:compatible
fastboot -s SERIAL getvar lk2nd:version
fastboot -s SERIAL getvar partition-size:userdata
```

Exija `lk2nd-msm8953`, `motorola,potter` e o loader compatível. O número de série
pode mudar entre o Fastboot Motorola e o lk2nd: rode `fastboot devices` novamente.
O tamanho de userdata precisa comportar a imagem selecionada; a imagem preservada ocupa 1.372.585.984 bytes. Confira com `stat -c %s moto-g5-server.img`.

## lk2nd: somente se ainda não estiver instalado corretamente

Se o lk2nd 22.0 já reconhece `motorola,potter`, mantenha-o e vá para o flash do
sistema. No Fastboot **original Motorola**, a preparação do loader é:

```sh
# Escreve boot e substitui o boot Android. Confirme modelo/desbloqueio primeiro.
fastboot -s SERIAL flash boot lk2nd-msm8953-22.0.img
fastboot -s SERIAL reboot
```

Entre no Fastboot do lk2nd usando Volume− quando ele começar a iniciar. Consulte
novamente compatible/version antes de continuar. O loader preserva o bootloader
original Motorola. Sua interface virtual `lk2nd` é diferente de `boot`.
Se uma atualização do loader for realmente necessária **já dentro do lk2nd**:

```sh
fastboot -s SERIAL flash lk2nd lk2nd-msm8953-22.0.img
```

Use apenas o binário incluído e seu hash. Não trocar pelo lk2nd genérico sem QCDT.
Referência do procedimento: [README oficial do lk2nd 22.0](https://github.com/msm8916-mainline/lk2nd/blob/22.0/README.md).

## Gravar o sistema

Execute no Fastboot **do lk2nd**, após identificação e conferência dos hashes:

```sh
# DESTRUTIVO: substitui totalmente userdata.
fastboot -s SERIAL -S 128M flash userdata moto-g5-server.img
```

Aguarde todos os envios e gravações terminarem com `OKAY`, sem desconectar o
cabo. Não executar erase/format e não gravar persist, modemst1/2, fsg, gpt, modem,
tz ou outros firmwares. Kernel, initramfs e DTB já estão dentro da imagem; não
há um boot.img extra para gravar no fluxo do sistema.

Depois de confirmar a transferência:

```sh
fastboot -s SERIAL reboot
```

Aguarde alguns minutos. A tela deve apagar; isso é esperado no sistema headless.

## Primeiro acesso por USB

Mantenha o cabo ligado ao PC. O mesmo XT1683 apresentou rede USB com telefone
em `172.16.42.1` e PC em `172.16.42.2`. No computador:

```sh
ip -4 addr show
ping -c 3 172.16.42.1
```

Se a interface USB aparecer, mas não receber endereço, configure nela
`172.16.42.2/24` pelo NetworkManager do PC, sem gateway e sem rota padrão.
Não aplique isso à interface Wi-Fi. Identifique a interface USB real primeiro.

Com a chave privada correspondente à chave pública provisionada disponível no agente SSH:

```sh
ssh victor@172.16.42.1
```

O servidor gera suas próprias host keys no primeiro boot. A conexão física USB
identificada serve para estabelecer a confiança inicial; não desative a checagem
de host keys. Após reinstalação, uma chave diferente é esperada: confirme a nova
identidade antes de substituir uma entrada antiga de known_hosts.

A chave pública autorizada é a fornecida em `.private/authorized_keys` durante a construção. Nenhuma chave privada de cliente é copiada.
`sudo` usa a senha administrativa definida no provisionamento inicial da imagem.
Não há senha padrão escrita no pacote. Alterações de senha ou shell feitas
posteriormente no telefone em execução não foram incorporadas a esta imagem.
Senha SSH inicial continua permitida; login remoto direto de root está proibido.

## Configurar Wi-Fi pelo SSH USB

Dentro do telefone, liste as redes:

```sh
nmcli device wifi list
```

Conecte trocando `NOME_DA_REDE` pelo SSID exato. A senha será solicitada
interativamente, sem aparecer como argumento nem no histórico:

```sh
sudo nmcli --ask device wifi connect "NOME_DA_REDE" ifname wlan0 name wifi-servidor
sudo nmcli connection modify wifi-servidor connection.autoconnect yes connection.autoconnect-retries 0 ipv4.method auto
nmcli device status
ip -4 addr show wlan0
```

O sudo pede a senha de victor; o NetworkManager pede a senha Wi-Fi. O perfil é
persistente. WPA2 foi usado neste aparelho. WPA3-only/SAE não foi validado;
prefira uma rede WPA2 compatível ou modo de transição que aceite WPA2.

Em outro terminal do PC, teste o endereço recebido por DHCP:

```sh
ssh -o IdentityAgent="$HOME/.1password/agent.sock" victor@IP_DO_WIFI
```

O hostname é enviado ao DHCP, mas o roteador pode não resolver nomes.
Não se presume disponibilidade de `moto-g5-server.local`.

## Conferir a instalação

No telefone:

```sh
hostname
uname -r
sudo id -u
sudo rc-status
nmcli device status
chronyc tracking
df -h / /boot
free -m
cat /sys/class/power_supply/qcom-battery/capacity
cat /sys/class/backlight/backlight/brightness
```

O sudo deve mostrar UID 0, SSH/rede/chrony/syslog devem estar iniciados e o brilho
ser 0. O relógio pode estar errado antes da sincronização de rede.
O rootfs desta imagem tem cerca de 778 MiB, com aproximadamente 518 MiB livres
antes de novos pacotes; expansão automática para toda a eMMC não foi observada.
Em uma verificação posterior neste aparelho, a partição interna `/dev/loop0p2`
já havia crescido para cerca de 24 GiB, mas o ext4 continuava pequeno. Nesse
caso específico, o filesystem foi ampliado online com `sudo resize2fs
/dev/loop0p2`, sem alterar a tabela de partições. Após outra instalação,
confira novamente a montagem, o dispositivo de backing e o tamanho da partição
antes de repetir. Se a partição ainda estiver pequena, sua expansão exige
revisão separada do layout.

Depois de testar acesso pelo Wi-Fi, reinicie e confira novamente:

```sh
sudo reboot
```

Confirme SSH, autoconexão Wi-Fi, logs persistentes e tela apagada. Teste também
a reconexão após desligar/religar o AP. Esses testes pós-instalação desta revisão
final ainda não foram realizados. Em falha, siga `RECOVERY.md`.
