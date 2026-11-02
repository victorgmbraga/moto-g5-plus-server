# Recuperação do XT1683 brasileiro — somente planejamento

Este pacote não executa restauração nem download de firmware Android. Recuperação de Android é uma operação separada, destrutiva,
que exige autorização e firmware correto.

## Backups necessários e suas limitações

Cada instalação deve identificar quais backups **daquele próprio aparelho** existem,
onde foram guardados e se os hashes conferem. No caso original foram salvas cópias
de boot, recovery, persist, modemst1, modemst2 e fsg, mas elas não estão neste
repositório e não servem para outro exemplar. Essas partições não equivalem a um
backup completo de system/vendor/userdata/firmware assinado. Sem firmware Android
compatível, não prometa uma restauração integral apenas com esses arquivos.

Não exportar persist/modemst/fsg: contêm identificadores e calibrações exclusivos.
Não restaurar esses dados de outro telefone, inclusive outro potter/XT1686.
Não apagá-los para resolver problema de boot ou de rede.

## Caminho oficial preferido

A Motorola descreve o [Software Fix / Rescue](https://en-us.support.motorola.com/app/answers/detail/a_id/167770/~/how-to-run-a-rescue-software-update):
ele identifica o aparelho por IMEI para selecionar o software e apaga os dados.
O [resumo oficial](https://en-us.support.motorola.com/app/answers/detail/a_id/178862/~/software-fix-feature-summary)
indica Windows, internet e USB. A disponibilidade concreta de um pacote para
este XT1683 antigo ainda precisa ser confirmada na ferramenta oficial; não foi
prometida nem testada aqui. A conta Google/FRP anterior poderá ser necessária.

Em PC apropriado, obter a ferramenta exclusivamente da Motorola e identificar
SKU/canal/CID/versão do bootloader antes de aceitar o firmware. Confirmar RETBR
ou o canal realmente identificado, não apenas o nome comercial Moto G5 Plus.
Não baixar firmware de espelhos informais como substituto silencioso se o
software oficial não oferecer este modelo.

## Se for necessária restauração manual

Exigir pacote assinado/autêntico e compatível com XT1683, canal e versão do
bootloader. Registrar origem e hash; um SHA obtido do mesmo espelho desconhecido
não comprova autenticidade Motorola. Examinar o XML/roteiro do pacote e a tabela
de partições do aparelho. Não copiar uma sequência genérica de outro SKU.

Restaurar boot original substitui lk2nd; pode ser necessário restaurar o sistema
Android correspondente e recriar userdata pelo mecanismo oficial de recuperação.
Só devolver boot/recovery não garante que Android iniciará depois de userdata
ter sido substituída por uma imagem Linux com tabela de partições própria.

Não fazer downgrade de bootloader, gpt, tz ou outros firmwares sujeitos a
anti-rollback. Não relocar imagens `boot_a`/`boot_b` de guias A/B: o procedimento
anterior deste potter usou boot/userdata e deve ser conferido diretamente.
Não relockar o bootloader com sistema modificado ou mistura de imagens: risco
de perda total de boot. Não executar erase indiscriminado de modemst/persist.

## Se o Linux não iniciar, mas o bootloader funcionar

Entrar no Fastboot original por Power + Volume− é um procedimento físico futuro,
sem execução nesta tarefa. Primeiro fazer consultas de leitura e conferir o
modelo/serial. Recuperar boot/loader/rootfs conhecido ou firmware oficial apenas
após avaliar o estado e autorizar os alvos precisos. Caso o bootloader também
não responda, não iniciar Qualcomm EDL/test points/firehose de origem desconhecida;
recorrer ao suporte/serviço competente com os registros e backups exclusivos.

## Critério de recuperação validada

Só considerar restaurado depois de boot Android real, identidade correta,
funcionamento de Wi-Fi/carga/térmica e, quando aplicável, rádio/calibração.
Nenhum desses resultados foi validado nesta tarefa de construção.
