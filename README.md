# postmarketOS headless no Moto G5 Plus

Projeto para reproduzir a instalação do postmarketOS em um Moto G5 Plus XT1683 (`potter_nt`) como servidor SSH. Documenta o caso real e recupera os scripts da construção original, adaptados para `sudo` e primeiro acesso por USB. Não contém nem publica imagens, backups, senhas, chaves privadas ou configurações de Wi-Fi.

**Estado:** a instalação anterior foi testada no XT1683, com boot, SSH por USB e Wi-Fi. A imagem preservada de revisão posterior foi validada estaticamente e em ARM emulado, mas não instalada. Os scripts de reconstrução deste repositório foram recuperados e adaptados; **a reconstrução integral ainda não foi executada nem testada no aparelho**. Não confunda essas validações.

Gravar o sistema apaga `userdata`; instalar o lk2nd sobrescreve `boot`. Os scripts deste repositório **não executam flash** nem reiniciam o telefone. Leia [instalação](docs/INSTALL.md) e [recuperação](docs/RECOVERY.md) antes de operações físicas.

## Caminho A — reutilizar a imagem preservada

No computador original a imagem e o loader estão em `~/moto-g5-headless/`, fora do Git:

```sh
./scripts/verificar-preservada.sh
cd ~/moto-g5-headless
# Leia antes de agir: ../moto-g5-postmarketos-reproducivel/docs/INSTALL.md
```

Essa imagem **é pessoal**: tem o hash da senha administrativa e a chave pública autorizada na época. Não a publique e não a distribua como imagem genérica. O script confere os hashes dos dois artefatos reais; ele não modifica nenhum deles. Se os arquivos não estiverem disponíveis, este repositório sozinho não os recupera.

## Caminho B — reconstruir a partir das fontes

Use Linux com espaço livre (recomenda-se pelo menos 20 GiB), rede para os repositórios oficiais e `sudo` para chroots, loop mounts e emulação ARM. Os scripts de preparação foram escritos para Debian/Ubuntu/Mint; leia-os antes de usar em outra distribuição. O pmbootstrap e o pmaports ficam isolados em `sources/`, o workdir em `work/` e as imagens em `build/`, todos ignorados pelo Git. A instalação de dependências pelo apt, quando necessária, modifica os pacotes do computador.

1. Exporte sua própria **chave pública** para `.private/authorized_keys`. No computador original já há uma cópia local dessa chave pública; para usar outra, substitua-a. Confirme com `ssh-keygen -lf .private/authorized_keys`. Nunca copie uma chave privada para esse arquivo.
2. Rode `python3 scripts/prepare-environment.py`. O primeiro `pmbootstrap init` é interativo: canal `v26.06`, fabricante `qcom`, dispositivo `msm8953`, interface `none`, OpenRC, usuário `victor`, hostname `moto-g5-server` e fuso `America/Sao_Paulo`. No momento apropriado o instalador solicitará uma senha administrativa; não a coloque em argumentos ou arquivos do Git.
3. Rode `python3 scripts/build-image.py`. A saída será `build/moto-g5-server.img`, privada. O script consulta o `--help` da versão selecionada, instala os pacotes, injeta a chave pública e configura serviços na cópia do rootfs. Não configura Wi-Fi.
4. Rode `python3 scripts/validate-image.py` para inspeção estática, e depois `python3 scripts/validate-image.py --emulated` para executar os testes ARM/sshd/sudo. O segundo requer montagem, sudo e QEMU/binfmt funcionando. A validação só cobre a imagem; boot e rede reais precisam de teste no aparelho.
5. Coloque o `lk2nd-msm8953-22.0.img` verificado em `artifacts/` e execute `python3 scripts/export-artifacts.py`. A exportação exige validação estática e emulada da mesma imagem e confere o hash do loader. Ela gera `SHA256SUMS` e manifesto locais. Leia [instalação](docs/INSTALL.md) e use os arquivos recém-exportados, não os hashes da imagem antiga.

Também é possível chamar `scripts/build-all.sh` depois de preparar a chave e colocar o loader em `artifacts/`. O processo pode falhar se versões, repositórios, pacotes, permissões ou binfmt não estiverem disponíveis; não foi testado integralmente após a recuperação. `sources.lock.json` registra os commits originais, mas os índices/pacotes binários e o canal baixado pelo pmbootstrap podem mudar ou deixar de estar disponíveis; não se promete reconstrução byte a byte. Confira `build/pmbootstrap.log`, o arquivo de configuração e os hashes resultantes. **Não grave uma imagem que não passe na validação.**

A saída guarda hash de senha e chave pública, mesmo sem Wi-Fi: mantenha `build/` e `artifacts/` privados. Sem perfis de rede, o primeiro acesso depende de USB networking; foi testado somente neste XT1683 e na base anterior. Nunca presuma compatibilidade de outro SKU.

## Projeto e validação

- [Histórico, versões, pacotes, serviços e hashes da imagem preservada](docs/BUILD-MANIFEST.md).
- [Características, variantes e decisões](docs/HARDWARE.md).
- [Instalação e primeiro acesso](docs/INSTALL.md); [recuperação Android](docs/RECOVERY.md).
- `config/`: configuração de SSH, NetworkManager e serviço de tela.
- `scripts/`: preparação, construção, auditoria e exportação sem flash.
- `python3 -m unittest discover -s tests -v`: testes locais dos filtros e verificações de segurança.

Fontes: [guia postmarketOS para MSM8953](https://wiki.postmarketos.org/wiki/Generic_MSM8953_(qcom-msm8953)), [Moto G5 Plus](https://wiki.nura.eco/wiki/Motorola_Moto_G5_Plus_(motorola-potter)), [pmbootstrap](https://docs.postmarketos.org/pmbootstrap/installation.html), [lk2nd](https://github.com/msm8916-mainline/lk2nd). A disponibilidade e as versões dessas fontes devem ser revistas antes de uma nova construção.
