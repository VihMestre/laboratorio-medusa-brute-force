# Medusa no laboratório

O Medusa trabalha com módulos, então primeiro vale conferir quais estão disponíveis na instalação:

```bash
medusa -d
```

Para ver as opções de um módulo específico:

```bash
medusa -M smbnt -q
medusa -M web-form -q
```

## FTP local

Com o serviço FTP do laboratório em execução, o teste de referência fica assim:

```bash
medusa -h 127.0.0.1 -u ftp_audit -P wordlists/ftp_senhas.txt -M ftp -n 2121 -t 1
```

## Formulário Web

O módulo `web-form` permite configurar o caminho, os campos enviados e o texto que indica falha. A configuração precisa corresponder ao formulário que estiver sendo auditado. Para o formulário local deste pacote, a referência é:

```bash
medusa -h 127.0.0.1 -u web_demo -P wordlists/web_senhas.txt -M web-form -n 8088 -m FORM:/login -m 'FORM-DATA:POST?username=&password=' -m 'DENY-SIGNAL:invalid credentials' -t 1
```

## Password spraying em SMB

Com um serviço Samba/Windows de laboratório ativo e contas de teste criadas, uma senha pode ser verificada contra a lista de usuários:

```bash
medusa -h 127.0.0.1 -U wordlists/smb_usuarios.txt -p 'Welcome-2026!' -M smbnt -t 1
```

Os comandos acima são referências de configuração para um alvo local autorizado. A saída produzida pelo script Python está em `resultados/ultima_execucao.txt`; ela não é uma saída do Medusa.

## Documentação

- Medusa: https://jmk-foofus.github.io/medusa/medusa.html
- Módulo FTP: https://jmk-foofus.github.io/medusa/medusa-ftp.html
- Módulo Web-Form: https://jmk-foofus.github.io/medusa/medusa-web-form.html
- Módulo SMBNT: https://jmk-foofus.github.io/medusa/medusa-smbnt.html
