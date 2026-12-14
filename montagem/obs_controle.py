"""Liga e desliga a gravação do OBS pelo controle remoto do próprio OBS (WebSocket 5, que já vem no OBS 28 ou mais novo).

Uso:  python montagem/obs_controle.py iniciar | parar | estado

- Fala só com o OBS deste computador (127.0.0.1, porta 4455).
- A senha fica na variável do Windows OBS_WS_SENHA, que você mesmo cria (docs/09, seção 5). Este script lê a variável e
  nunca a mostra nem grava em arquivo.
- "parar" mostra o caminho do arquivo gravado (é o que vai para o montar_short.py).
Só a biblioteca padrão do Python: nenhum pacote de fora.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import struct
import sys
import uuid

HOST, PORTA = "127.0.0.1", 4455


def autenticacao(senha: str, sal: str, desafio: str) -> str:
    """Resposta do desafio do obs-websocket 5: base64(sha256(base64(sha256(senha + sal)) + desafio))."""
    segredo = base64.b64encode(hashlib.sha256((senha + sal).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((segredo + desafio).encode()).digest()).decode()


def quadro(texto: str) -> bytes:
    """Quadro de texto WebSocket, mascarado (cliente sempre mascara)."""
    dados = texto.encode()
    mascara = os.urandom(4)
    cab = bytearray([0x81])
    n = len(dados)
    if n < 126:
        cab.append(0x80 | n)
    elif n < 65536:
        cab.append(0x80 | 126)
        cab += struct.pack(">H", n)
    else:
        cab.append(0x80 | 127)
        cab += struct.pack(">Q", n)
    return bytes(cab) + mascara + bytes(b ^ mascara[i % 4] for i, b in enumerate(dados))


class Conexao:
    def __init__(self, host: str = HOST, porta: int = PORTA, tempo: float = 5.0):
        self.s = socket.create_connection((host, porta), timeout=tempo)
        chave = base64.b64encode(os.urandom(16)).decode()
        pedido = (f"GET / HTTP/1.1\r\nHost: {host}:{porta}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                  f"Sec-WebSocket-Key: {chave}\r\nSec-WebSocket-Version: 13\r\nSec-WebSocket-Protocol: obswebsocket.json\r\n\r\n")
        self.s.sendall(pedido.encode())
        resposta = b""
        while b"\r\n\r\n" not in resposta:
            parte = self.s.recv(1024)
            if not parte:
                raise ConnectionError("o OBS fechou a conexão")
            resposta += parte
        if b" 101 " not in resposta.split(b"\r\n", 1)[0]:
            raise ConnectionError("o OBS recusou a conexão (o controle remoto está ligado? Ferramentas > Configurações do WebSocket)")
        self.sobra = resposta.split(b"\r\n\r\n", 1)[1]

    def _ler(self, n: int) -> bytes:
        while len(self.sobra) < n:
            parte = self.s.recv(65536)
            if not parte:
                raise ConnectionError("o OBS fechou a conexão")
            self.sobra += parte
        dados, self.sobra = self.sobra[:n], self.sobra[n:]
        return dados

    def receber(self) -> dict:
        while True:
            b1, b2 = self._ler(2)
            op, n = b1 & 0x0F, b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._ler(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._ler(8))[0]
            dados = self._ler(n)
            if op == 0x1:
                return json.loads(dados)
            if op == 0x8:
                raise ConnectionError("o OBS fechou a conexão (senha errada?)")
            if op == 0x9:  # ping -> pong
                self.s.sendall(bytes([0x8A, 0x80]) + os.urandom(4))

    def enviar(self, msg: dict) -> None:
        self.s.sendall(quadro(json.dumps(msg)))

    def identificar(self, senha: str | None) -> None:
        ola = self.receber()
        ident = {"rpcVersion": 1, "eventSubscriptions": 0}
        auth = ola.get("d", {}).get("authentication")
        if auth:
            if not senha:
                raise SystemExit("O OBS pede senha: crie a variável OBS_WS_SENHA (docs/09, seção 5).")
            ident["authentication"] = autenticacao(senha, auth["salt"], auth["challenge"])
        self.enviar({"op": 1, "d": ident})
        if self.receber().get("op") != 2:
            raise ConnectionError("o OBS não aceitou a identificação")

    def pedir(self, tipo: str, dados: dict | None = None) -> dict:
        rid = str(uuid.uuid4())
        self.enviar({"op": 6, "d": {"requestType": tipo, "requestId": rid, "requestData": dados or {}}})
        while True:
            m = self.receber()
            if m.get("op") == 7 and m["d"].get("requestId") == rid:
                st = m["d"]["requestStatus"]
                if not st.get("result"):
                    raise RuntimeError(f"{tipo}: {st.get('comment') or st.get('code')}")
                return m["d"].get("responseData") or {}

    def fechar(self) -> None:
        try:
            self.s.close()
        except OSError:
            pass


def executar(comando: str) -> dict:
    c = Conexao()
    try:
        c.identificar(os.environ.get("OBS_WS_SENHA"))
        if comando == "iniciar":
            c.pedir("StartRecord")
            return {"gravando": True}
        if comando == "parar":
            r = c.pedir("StopRecord")
            return {"gravando": False, "arquivo": r.get("outputPath")}
        r = c.pedir("GetRecordStatus")
        return {"gravando": r.get("outputActive"), "tempo": r.get("outputTimecode")}
    finally:
        c.fechar()


def main() -> None:
    if len(sys.argv) != 2 or sys.argv[1] not in ("iniciar", "parar", "estado"):
        raise SystemExit(__doc__)
    try:
        print(json.dumps(executar(sys.argv[1]), ensure_ascii=False))
    except (OSError, ConnectionError) as e:
        raise SystemExit(f"Não falei com o OBS: {e}. O OBS está aberto e com o controle remoto ligado na porta {PORTA}?")


if __name__ == "__main__":
    main()
