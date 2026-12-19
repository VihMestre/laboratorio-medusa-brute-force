# Laboratório de autenticação: FTP, Web e SMB

Montei esse laboratório para entender melhor como funcionam as tentativas repetidas de autenticação, a enumeração de usuários e o password spraying. A ideia é acompanhar o que acontece em cada serviço e depois relacionar os resultados com formas de proteção.

## O que foi usado

- Python 3
- Serviços locais de teste para FTP e formulário HTTP
- Um conjunto controlado de contas para o cenário de password spraying SMB
- Listas pequenas de usuários e senhas para os testes

## Estrutura

```text
laboratorio-medusa-brute-force/
├── README.md
├── scripts/
│   └── executar_laboratorio.py
├── wordlists/
│   ├── ftp_senhas.txt
│   ├── web_senhas.txt
│   ├── smb_usuarios.txt
│   └── smb_spray.txt
├── resultados/
│   └── ultima_execucao.txt
└── documentacao/
    └── relatorio.md
```

## Como executar

É necessário ter Python 3 instalado. Não precisa instalar bibliotecas adicionais.

```bash
python3 scripts/executar_laboratorio.py
```

O script sobe os serviços locais, executa os testes e grava a saída em `resultados/ultima_execucao.txt`. Os serviços FTP e HTTP escutam somente em `127.0.0.1`, então não ficam disponíveis para outros computadores da rede.

## Testes feitos

### FTP

O script conecta ao serviço FTP local, envia o usuário de laboratório e testa as senhas da lista `ftp_senhas.txt` até receber uma resposta de autenticação aceita ou terminar a lista.

### Formulário Web

O formulário HTTP recebe usuário e senha por POST. O script envia as combinações de `web_senhas.txt` e registra se o servidor aceitou ou recusou cada tentativa.

### SMB: enumeração e password spraying

O cenário usa uma lista fixa de contas e uma senha por rodada para demonstrar a lógica do password spraying. A enumeração mostra quais nomes de usuário fazem parte do conjunto de teste; depois, a mesma senha é verificada contra cada conta. Essa etapa não abre uma sessão SMB nem substitui um teste contra Samba/Windows.

## Resultado observado

Na execução incluída neste repositório, o serviço FTP aceitou a credencial de laboratório na quarta tentativa e o formulário Web aceitou a credencial na quinta. No cenário SMB, a senha usada no spraying correspondeu a uma das contas de teste.

A saída completa está em `resultados/ultima_execucao.txt`.

## O que dá para concluir

- Senhas curtas, previsíveis ou reutilizadas facilitam tentativas automatizadas.
- Uma lista pequena já pode encontrar uma senha fraca quando não existe limitação de tentativas.
- Password spraying usa uma senha contra várias contas, em vez de testar muitas senhas contra uma única conta.
- Mensagens de erro genéricas ajudam a não revelar se um nome de usuário existe.

## Medidas de proteção

- Usar senhas longas, únicas e armazenadas em um gerenciador.
- Ativar MFA sempre que disponível.
- Aplicar limitação de tentativas, atrasos progressivos e bloqueio temporário com cuidado para evitar abuso de bloqueio.
- Monitorar falhas de autenticação e tentativas distribuídas entre várias contas.
- Desativar serviços que não são necessários e restringir FTP/SMB às redes que realmente precisam deles.
- Preferir SFTP ou FTPS no lugar de FTP sem criptografia.
- Revisar permissões e remover contas antigas ou sem uso.

## Sobre o Medusa

O Medusa é uma ferramenta modular de auditoria de autenticação. Os comandos de referência para FTP, formulário Web e SMB estão em `documentacao/medusa.md`. A execução registrada neste pacote foi feita pelo script Python; os comandos Medusa estão documentados para uso em uma instalação Kali com os módulos necessários.

## Limites do laboratório

O serviço FTP implementa somente os comandos necessários para o exercício de autenticação, e o formulário Web é uma aplicação mínima criada para o teste. O cenário SMB é um modelo local de contas e senhas, não um servidor Samba real. Isso deixa o exercício reproduzível sem expor serviços vulneráveis na rede.
