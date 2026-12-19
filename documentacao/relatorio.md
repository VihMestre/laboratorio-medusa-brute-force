# Relatório dos testes

## Objetivo

Verificar como tentativas repetidas de autenticação funcionam em um serviço FTP e em um formulário Web, além de demonstrar enumeração de contas e password spraying em um conjunto de usuários de teste.

## Procedimento

1. Executei o script `scripts/executar_laboratorio.py`.
2. O script iniciou o serviço FTP local na porta 2121 e o formulário HTTP na porta 8088, ambos vinculados ao endereço 127.0.0.1.
3. Foram enviadas as senhas listadas nos arquivos de wordlist.
4. No cenário SMB, foi enumerada a lista de contas de teste e uma mesma senha foi comparada com cada conta.
5. A saída foi salva em `resultados/ultima_execucao.txt`.

## Resultado

O FTP aceitou a credencial de laboratório na quarta tentativa. O formulário Web aceitou a credencial na quinta tentativa. No cenário de password spraying, uma conta do conjunto local correspondeu à senha utilizada.

## Análise

Os testes mostram como uma política de senha fraca e a ausência de controles de tentativas podem facilitar a descoberta de credenciais. Também mostram por que o password spraying merece atenção: uma única senha pode ser testada contra várias contas sem concentrar muitas falhas em apenas um usuário.

## Recomendações

Recomendo MFA, senhas únicas e fortes, limitação de tentativas, monitoramento de autenticação, mensagens de erro genéricas e restrição de serviços às redes necessárias. Para compartilhamento de arquivos, SMB deve ficar restrito à rede interna e protegido por políticas de autenticação adequadas.
