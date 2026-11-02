# Do Android stock ao servidor headless

Este é o percurso pretendido para um **Moto G5 Plus XT1683 compatível**. Ele ainda não foi demonstrado de ponta a ponta com uma construção nova deste repositório. O aparelho da experiência original já tinha sido identificado, desbloqueado e preparado antes do build headless documentado aqui.

## 1. Android stock e identificação

1. No Android, registre modelo/SKU, canal de software, versão do sistema, número de compilação e dados de recuperação disponíveis. Confira se é realmente um Moto G5 Plus `potter`/`potter_nt`; XT1686 não substitui uma verificação do XT1683. Guarde identificadores privados fora do Git.
2. Faça backup dos dados pessoais **antes** de desbloquear. Confirme que o backup pode ser lido. A restauração oficial da Motorola depende da disponibilidade de firmware adequado ao exemplar; os backups parciais de `boot`, `recovery`, `persist`, `modemst1/2` e `fsg` obtidos no caso original não formam uma imagem Android completa e não pertencem a outro aparelho. Veja [recuperação](RECOVERY.md).
3. Prepare um computador Linux com cabo de dados confiável, `adb` e `fastboot`. Identifique o aparelho conectado. Antes de qualquer escrita, compare informações do Android com consultas de leitura do Fastboot Motorola (`product`, `sku`, estado de bloqueio). Pare se houver divergência.

## 2. Desbloqueio do bootloader

Verifique se **aquele exemplar** é elegível no [portal oficial de desbloqueio da Motorola](https://en-us.support.motorola.com/app/standalone/bootloader/unlock-your-device-a). Siga o procedimento e o comando que o próprio portal apresentar para o aparelho; a elegibilidade e o método não são inferidos do nome comercial. O desbloqueio apaga os dados do usuário. Registre previamente a confirmação explícita do usuário para essa perda, realize o desbloqueio pelo método oficial e confirme o novo estado no Fastboot. Se o portal recusar o aparelho, não tente bypass, chave de outro dispositivo ou serviço não oficial.

O unlock é uma etapa separada do flash do sistema: depois dele, reconfirme SKU, serial e capacidade. O usuário pode precisar reativar as opções de desenvolvedor se voltar ao Android. Não grave `persist`, `modemst`, `fsg`, `gpt` ou firmware de rádio para realizar o unlock.

## 3. Construção e instalação

Na raiz do repositório, prepare a chave pública, execute os scripts de [construção e auditoria](../README.md#reconstrução-a-partir-das-fontes), obtenha o lk2nd com origem/hash verificados e exporte os artefatos privados. A reconstrução completa ainda precisa ser testada. Não use a imagem histórica como prova de que uma nova imagem funciona.

Com o build aprovado e o aparelho desbloqueado, siga [INSTALL.md](INSTALL.md): instale o lk2nd em `boot` apenas se necessário, identifique o Fastboot do lk2nd e grave a imagem raw em `userdata`. Cada alvo e a perda de dados devem estar autorizados. Depois, valide o boot e acesse por SSH via USB. Configure o Wi-Fi pelo prompt `nmcli --ask`, teste DHCP/SSH e reinicie para testar persistência. Só amplie o filesystem após confirmar o layout real de loop e da partição. O estado final exige SSH acessível pela rede, serviços OpenRC ativos, nenhuma interface gráfica e logs/tempo/armazenamento funcionais.

## O que significa “Nura” neste repositório

Os scripts atuais fazem checkout do **pmbootstrap e pmaports oficiais do postmarketOS** e selecionam o canal `v26.06`; a documentação da Nura foi usada para o port `potter`. Isso **não comprova** uma imagem de distribuição Nura separada, nem instala uma interface Nura. Se “Nura final” significar uma distribuição, repositório ou marca específica além dessa base, o agente deve identificar a fonte oficial e a diferença de pacotes/configuração, adaptar o build e validá-lo antes de afirmar que o objetivo foi alcançado. A configuração já definida neste projeto é postmarketOS headless com SSH.

## Critério de conclusão

O percurso só está concluído quando o novo build passa na auditoria estática e emulada, o exemplar é identificado e desbloqueado, os flashes autorizados terminam com sucesso, o telefone reinicia, o SSH por USB e Wi-Fi funciona, e a conexão persiste após outro reinício. Registre o que foi testado no telefone real e o que permanece incerto.
