from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from socketserver import BaseRequestHandler, ThreadingTCPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode
from urllib.request import Request, urlopen
import socket
import time

BASE = Path(__file__).resolve().parents[1]
FTP_PORT = 2121
HTTP_PORT = 8088
FTP_USER = "ftp_audit"
FTP_PASSWORD = "FTP-Lab!26"
WEB_USER = "web_demo"
WEB_PASSWORD = "Web-Lab!26"
SMB_ACCOUNTS = {
    "operador": "S3guro#2026",
    "suporte": "Welcome-2026!",
    "backup": "C0pia!2026",
    "auditoria": "Audit#2026"
}

class FTPHandler(BaseRequestHandler):
    def handle(self):
        self.request.sendall(b"220 Lab FTP ready\r\n")
        current_user = ""
        stream = self.request.makefile("rwb")
        while True:
            raw = stream.readline()
            if not raw:
                break
            line = raw.decode("utf-8", "replace").strip()
            command, _, value = line.partition(" ")
            command = command.upper()
            if command == "USER":
                current_user = value
                stream.write(b"331 Password required\r\n")
                stream.flush()
            elif command == "PASS":
                if current_user == FTP_USER and value == FTP_PASSWORD:
                    stream.write(b"230 Login successful\r\n")
                else:
                    stream.write(b"530 Login incorrect\r\n")
                stream.flush()
            elif command == "QUIT":
                stream.write(b"221 Goodbye\r\n")
                stream.flush()
                break
            else:
                stream.write(b"502 Command not implemented\r\n")
                stream.flush()
        stream.close()

class FTPServer(ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

class WebHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"<html><body><h1>Lab login</h1><form method='post'><input name='username'><input name='password' type='password'><button>Login</button></form></body></html>"
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        fields = parse_qs(self.rfile.read(length).decode("utf-8", "replace"))
        username = fields.get("username", [""])[0]
        password = fields.get("password", [""])[0]
        success = username == WEB_USER and password == WEB_PASSWORD
        body = b"login accepted" if success else b"invalid credentials"
        self.send_response(200 if success else 401)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        return


def read_candidates(name):
    return [line.strip() for line in (BASE / "wordlists" / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def ftp_login(password):
    with socket.create_connection(("127.0.0.1", FTP_PORT), timeout=3) as client:
        stream = client.makefile("rwb")
        greeting = stream.readline().decode().strip()
        stream.write(f"USER {FTP_USER}\r\n".encode())
        stream.flush()
        user_reply = stream.readline().decode().strip()
        stream.write(f"PASS {password}\r\n".encode())
        stream.flush()
        password_reply = stream.readline().decode().strip()
        stream.write(b"QUIT\r\n")
        stream.flush()
        stream.readline()
        stream.close()
        return greeting, user_reply, password_reply.startswith("230")


def web_login(password):
    data = urlencode({"username": WEB_USER, "password": password}).encode()
    request = Request(f"http://127.0.0.1:{HTTP_PORT}/login", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"})
    try:
        with urlopen(request, timeout=3) as response:
            return response.status == 200
    except HTTPError as error:
        return error.code == 200


def main():
    logs = ["Laboratório local de autenticação", f"FTP: 127.0.0.1:{FTP_PORT}", f"HTTP: http://127.0.0.1:{HTTP_PORT}/login", ""]
    ftp_server = FTPServer(("127.0.0.1", FTP_PORT), FTPHandler)
    web_server = ThreadingHTTPServer(("127.0.0.1", HTTP_PORT), WebHandler)
    threads = [Thread(target=ftp_server.serve_forever, daemon=True), Thread(target=web_server.serve_forever, daemon=True)]
    for thread in threads:
        thread.start()
    time.sleep(0.2)
    try:
        logs.append("[1] Teste FTP")
        ftp_found = False
        for number, password in enumerate(read_candidates("ftp_senhas.txt"), start=1):
            _, _, accepted = ftp_login(password)
            logs.append(f"Tentativa {number}: {'acesso aceito' if accepted else 'senha recusada'}")
            if accepted:
                logs.append(f"Resultado FTP: credencial de laboratório identificada na tentativa {number}.")
                ftp_found = True
                break
        if not ftp_found:
            logs.append("Resultado FTP: nenhuma credencial encontrada.")
        logs.append("")

        logs.append("[2] Teste de formulário web")
        web_found = False
        for number, password in enumerate(read_candidates("web_senhas.txt"), start=1):
            accepted = web_login(password)
            logs.append(f"Tentativa {number}: {'acesso aceito' if accepted else 'senha recusada'}")
            if accepted:
                logs.append(f"Resultado Web: credencial de laboratório identificada na tentativa {number}.")
                web_found = True
                break
        if not web_found:
            logs.append("Resultado Web: nenhuma credencial encontrada.")
        logs.append("")

        logs.append("[3] Enumeração de contas e password spraying - modelo SMB")
        usernames = read_candidates("smb_usuarios.txt")
        passwords = read_candidates("smb_spray.txt")
        logs.append("Contas identificadas: " + ", ".join(usernames))
        for password in passwords:
            matches = [username for username in usernames if SMB_ACCOUNTS.get(username) == password]
            logs.append(f"Senha testada: {password}")
            logs.append("Contas correspondentes: " + (", ".join(matches) if matches else "nenhuma"))
        logs.append("")
        logs.append("[4] Resumo")
        logs.append(f"FTP: {'concluído' if ftp_found else 'sem correspondência'}")
        logs.append(f"Web: {'concluído' if web_found else 'sem correspondência'}")
        logs.append("SMB: enumeração e spraying avaliados sobre conjunto local de contas de teste.")
        logs.append("Todos os endereços de rede usados pelos serviços FTP e HTTP ficaram restritos a 127.0.0.1.")
    finally:
        ftp_server.shutdown()
        web_server.shutdown()
        ftp_server.server_close()
        web_server.server_close()

    output = "\n".join(logs) + "\n"
    destination = BASE / "resultados" / "ultima_execucao.txt"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(output, encoding="utf-8")
    print(output)
    print(f"Arquivo salvo em: {destination.relative_to(BASE)}")

if __name__ == "__main__":
    main()
