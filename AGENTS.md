# Instruções para agentes: construir e instalar no Moto G5 Plus

Objetivo: partir de um Moto G5 Plus em Android stock, produzir uma imagem nova de postmarketOS sem interface gráfica, validá-la, instalá-la no exemplar compatível e comprovar SSH após reiniciar. Trabalhe até concluir ou relatar um bloqueio concreto. Este arquivo descreve o fluxo; lê-lo não autoriza gravar um telefone. A autorização para instalação deve vir do pedido do usuário na sessão em curso. Confira a distinção entre postmarketOS e uma eventual distribuição Nura separada em `docs/STOCK-TO-HEADLESS.md`.

## Contexto e limites

- Leia `README.md`, `docs/STOCK-TO-HEADLESS.md`, `docs/INSTALL.md`, `docs/RECOVERY.md`, `docs/HARDWARE.md` e `config/project.json` antes de começar. Os scripts e o manifesto foram recuperados de uma construção anterior. **A reconstrução completa com estes scripts ainda não foi validada**. Não apresente a imagem histórica como resultado de um build novo.
- O alvo observado foi `potter_nt`/XT1683, revisão P3B/0x83B0, com DTB `motorola,potter` e board-id 0x46/0x83a0. Não transfira conclusões para XT1686 ou outro SKU. Confirme produto, SKU, estado de desbloqueio, loader e capacidade reais no aparelho antes de gravar.
- `sources.lock.json` registra as revisões originais; confira disponibilidade e integridade das fontes e os parâmetros aceitos pelo pmbootstrap instalado. Se o canal ou dependências mudaram, investigue e registre a diferença antes de alterar o lock. Não invente parâmetros nem afrouxe a auditoria para passar.
- Nunca versione `.private/`, `build/`, `artifacts/`, senhas, chaves privadas, perfis Wi-Fi, backups ou imagens. Não envie esses arquivos ao GitHub. Não exiba segredos em comandos, logs ou conversa. Mantenha as saídas privadas.
- Os scripts de construção não conversam com o telefone. Não acrescente flash automático ao `build-all.sh`.

## 0. Do Android stock ao Fastboot desbloqueado

Siga `docs/STOCK-TO-HEADLESS.md`: identifique e documente a variante/canal originais, faça backup legível dos dados pessoais, confirme a rota de recuperação e verifique a elegibilidade no portal oficial da Motorola. O unlock apaga os dados. Só o execute após autorização explícita para a perda, usando as instruções atuais da Motorola para aquele exemplar; reconfirme o estado desbloqueado. Se o aparelho já estiver desbloqueado, registre essa evidência e avance. Não presuma que o backup parcial do caso original restaurará Android.

## 1. Pré-voo e credenciais

1. Verifique a distribuição do computador, espaço livre, rede, `sudo`, `fastboot`, Python, Git, QEMU/binfmt e e2fsprogs. Os scripts de instalação de dependências usam apt: em outra distribuição, adapte apenas essa preparação e documente a mudança.
2. Confira `git status --short`. Preserve trabalho preexistente. Use o diretório do repositório para os scripts e os diretórios ignorados para saídas. Evite usar a imagem antiga como entrada do novo build.
3. Obtenha do usuário uma chave **pública** OpenSSH e grave uma única linha em `.private/authorized_keys`, com `.private` modo `0700` e o arquivo `0600`. Confirme o fingerprint com `ssh-keygen -lf .private/authorized_keys`. Nunca copie a chave privada; se ela estiver no 1Password, use somente a chave pública e o agente SSH para o acesso posterior.
4. Defina a senha administrativa de `victor` somente no prompt interativo do pmbootstrap. O usuário deve fornecê-la por canal local seguro. Não armazene a senha no repositório ou em argumentos. Garanta um método de recuperação antes de considerar desativar autenticação SSH por senha; a configuração inicial a mantém habilitada.
5. Identifique uma fonte confiável para `lk2nd-msm8953-22.0.img` com QCDT. Compare o SHA-256 com `config/project.json`. Deixe-o em `artifacts/`. Se não conseguir confirmar origem e hash, bloqueie a instalação.

## 2. Construção e auditoria

Execute como usuário normal na raiz do projeto, atendendo aos prompts do pmbootstrap. A primeira inicialização precisa selecionar canal `v26.06`, `qcom/msm8953`, UI `none`, OpenRC, usuário `victor`, hostname `moto-g5-server` e fuso `America/Sao_Paulo`. Os scripts tentam fixar e conferir esses valores.

```sh
python3 scripts/prepare-environment.py
python3 scripts/build-image.py
python3 scripts/validate-image.py
python3 scripts/validate-image.py --emulated
python3 scripts/export-artifacts.py
cd artifacts
sha256sum -c SHA256SUMS
```

O `build-all.sh` executa as mesmas etapas após preparar a chave e o lk2nd. Se houver erro, examine a mensagem, `build/pmbootstrap.log`, versões e `build/validation.json`; corrija a causa e repita somente as etapas necessárias. Imagens parciais precisam ser movidas ou descartadas conscientemente antes de reconstruir, pois o script evita sobrescrevê-las. Não trate testes estáticos ou em QEMU como prova de boot no telefone.

Antes de instalar, registre no relatório: revisões das fontes, versão do pmbootstrap, arquitetura `aarch64`, kernel/DTB potter, layout da imagem raw, lista real de pacotes, OpenRC/serviços, política SSH efetiva, chave pública autorizada, ausência de GUI e perfis Wi-Fi, integridade ext2/ext4, hashes e tamanho dos artefatos. A exportação deve conter imagem raw e lk2nd verificados. Se a validação falhar, pare antes do flash.

## 3. Diagnóstico do aparelho e decisão de instalação

Faça apenas consultas ADB/Fastboot de leitura até confirmar o alvo. Anote serial sem publicá-lo. No Fastboot Motorola, confira `product`, `sku` e `securestate` como em `docs/INSTALL.md`; no lk2nd, confira `lk2nd:compatible`, `lk2nd:version` e `partition-size:userdata`. O número de série pode mudar ao trocar de interface. Só use o DTB/loader se a compatibilidade com este exemplar for demonstrada. Compare o tamanho raw da imagem (`stat -c %s artifacts/moto-g5-server.img`) com `userdata`.

Antes da primeira gravação, informe ao usuário de forma concreta: `boot` será sobrescrita por lk2nd **somente se necessário**, e `userdata` será totalmente substituída pela imagem, apagando o sistema e os dados atuais. Explique o estado dos backups e a rota de recuperação em `docs/RECOVERY.md`. Obtenha autorização explícita para esses alvos e para a perda de dados; não interprete a leitura deste arquivo ou um pedido genérico de ajuda como autorização de flash. Se o usuário já autorizou esses alvos e a perda de dados na sessão, prossiga sem pedir novamente.

Após essa autorização, siga exatamente a sequência revisada em `docs/INSTALL.md`, escolhendo a interface Fastboot correta. No Fastboot Motorola, `fastboot -s SERIAL flash boot lk2nd-msm8953-22.0.img` apenas se o loader correto ainda não estiver instalado. No Fastboot **do lk2nd**, após reconfirmar `motorola,potter`, `fastboot -s SERIAL -S 128M flash userdata moto-g5-server.img`. Execute no diretório `artifacts/` e substitua `SERIAL` pelo serial atual. Não grave `persist`, `modemst1/2`, `fsg`, `gpt` ou outros firmwares; não execute erase/format ou comandos equivalentes. Confirme `OKAY` e somente então reinicie conforme a autorização do usuário. Em caso de falha, interrompa e diagnostique antes de repetir.

## 4. Primeiro acesso e validação no hardware

O build não inclui credenciais Wi-Fi. O primeiro acesso planejado é pela rede USB, observada em **um** XT1683 com telefone `172.16.42.1` e computador `172.16.42.2`; não a presuma em outro aparelho ou kernel. Descubra a interface USB real no computador, faça ping e conecte por `ssh victor@172.16.42.1` com a chave privada correspondente no agente. Verifique a nova host key por conexão física confiável; nunca desative sua validação para contornar erro.

No telefone, com `sudo`, confira `hostname`, `uname -r`, `rc-status`, `nmcli device status`, `chronyc tracking`, `df -h / /boot`, bateria e brilho, conforme `docs/INSTALL.md`. Configure Wi-Fi por `sudo nmcli --ask ...`, digitando a senha apenas no prompt local; confirme DHCP, autoconexão e uma segunda sessão SSH pela rede. Não registre a PSK. A expansão do ext4 é separada: só execute `resize2fs` após confirmar que `/` está em `/dev/loop0p2`, que o loop usa a `userdata` esperada e que a partição interna já foi expandida; nunca altere a tabela às cegas. Depois, reinicie com autorização e teste novamente SSH USB/Wi-Fi, serviços, espaço, logs e reconexão. Se falhar, use `docs/RECOVERY.md` e relate o ponto exato.

## Entrega

Informe o caminho dos artefatos privados, hashes, tamanho da imagem, commits usados, serviços/pacotes principais, resultado dos testes estáticos, emulados e no aparelho, e limitações que restaram. Não declare instalação concluída antes de observar boot e SSH no telefone real após reinício. Não publique segredos ou imagens pessoais ao enviar mudanças deste repositório.
