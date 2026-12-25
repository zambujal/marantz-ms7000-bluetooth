#!/usr/bin/env python3
"""Ecra do Marantz MS7000 em direto numa janela do browser.

Le de um destes dois, o que estiver no USB:
  - ESP32-S3 com o marantz_vivo_s3.bin: tempo real
  - LogicAnalyzer do Gusman (firmware V6): um ecra a cada 2 a 3 segundos. SCL na entrada 1,
    SDA na 2 ou na 3. Fechar primeiro o programa LogicAnalyzer.

    python3 marantz_ao_vivo.py                 procura sozinho (prefere a S3)
    python3 marantz_ao_vivo.py /dev/ttyACM1    usa esta porta

Os ecras ficam guardados em ecras_marantz.txt. Sair: Ctrl+C.
"""
import glob, http.server, json, os, re, select, struct, sys, termios, threading, time, tty, webbrowser

FREQ = 2_500_000          # o SCL anda a ~714 kHz: nao baixar dos 2 MHz
ANTES, DEPOIS = 1000, 300_000
ENDERECO = 0x78           # 0x3C em escrita
SAIDA = "ecras_marantz.txt"


# ---------- aparelhos ----------
def abre(porta, velocidade):
    fd = os.open(porta, os.O_RDWR | os.O_NOCTTY)
    tty.setraw(fd)
    a = termios.tcgetattr(fd)
    a[2] |= termios.CLOCAL | termios.CREAD
    a[4] = a[5] = velocidade
    termios.tcsetattr(fd, termios.TCSANOW, a)
    termios.tcflush(fd, termios.TCIOFLUSH)
    return fd


class S3:
    versao = "ESP32-S3"

    def __init__(self, porta):
        self.fd, self.resto = abre(porta, termios.B921600), b""
        fim, perguntou = time.time() + 4, 0
        while time.time() < fim:
            if time.time() - perguntou > 0.5:       # se acabou de arrancar, a primeira pode perder-se
                perguntou = time.time()
                os.write(self.fd, b"?")
            if any("MARANTZ-S3" in l for l in self.linhas(0.1)):
                return
        os.close(self.fd)
        raise TimeoutError

    def linhas(self, espera):
        if not select.select([self.fd], [], [], espera)[0]:
            return []
        d = os.read(self.fd, 65536)
        if not d:
            raise RuntimeError("a S3 desligou-se")
        *l, self.resto = (self.resto + d).split(b"\n")
        return [x.decode("ascii", "replace").strip() for x in l]

    def fecha(self):
        os.close(self.fd)


class Gusman:
    def __init__(self, porta):
        self.fd = abre(porta, termios.B115200)
        self.resto = b""
        self.ocupado = False
        self.manda(b"\x00")
        self.versao = self.linha(5)
        if "LOGIC_ANALYZER" not in self.versao:
            raise RuntimeError("resposta estranha do aparelho: %r" % self.versao)
        self.memoria = 131072
        for _ in range(4):
            m = re.match(r"BUFFER:(\d+)", self.linha(5))
            if m:
                self.memoria = int(m.group(1))

    def manda(self, corpo):
        s = bytearray(b"\x55\xAA")
        for b in corpo:
            s += bytes([0xF0, b ^ 0xF0]) if b in (0xAA, 0x55, 0xF0) else bytes([b])
        dados = bytes(s + b"\xAA\x55")
        while dados:
            dados = dados[os.write(self.fd, dados):]

    def le(self, n, espera=None):
        while len(self.resto) < n:
            if not select.select([self.fd], [], [], espera)[0]:
                raise TimeoutError
            d = os.read(self.fd, 65536)
            if not d:
                raise RuntimeError("o aparelho desligou-se")
            self.resto += d
        r, self.resto = self.resto[:n], self.resto[n:]
        return r

    def linha(self, espera):
        s = b""
        while not s.endswith(b"\n"):
            s += self.le(1, espera)
        return s.decode("ascii", "replace").strip()

    def captura(self, canais, freq, antes, depois):
        """Dispara na proxima descida do primeiro canal. Um byte por amostra, bit n = canal n da lista."""
        lista = bytes(canais).ljust(24, b"\0")
        self.manda(b"\x01" + struct.pack("<BBBxH24sBxIIIBBBx", 0, canais[0], 1, 0, lista,
                                         len(canais), freq, antes, depois, 0, 0, 0))
        r = self.linha(10)
        if r != "CAPTURE_STARTED":
            raise RuntimeError("o aparelho recusou a captura: " + r)
        self.ocupado = True
        n = struct.unpack("<I", self.le(4))[0]     # fica aqui ate o Marantz falar
        d = self.le(n, 10)
        carimbos = self.le(1, 10)[0]
        if carimbos > 1:
            self.le(carimbos * 4, 10)
        self.ocupado = False
        return d

    def fecha(self):
        try:
            if self.ocupado:
                os.write(self.fd, b"\xFF")
                time.sleep(2.2)
            termios.tcflush(self.fd, termios.TCIOFLUSH)
        finally:
            os.close(self.fd)


# ---------- I2C ----------
def i2c(d, cl, da):
    """Devolve as tramas completas, cada uma uma lista de bytes."""
    tramas, atual, bits, nb = [], None, 0, 0
    ps, pd = d[0] >> cl & 1, d[0] >> da & 1
    anterior = d[0]
    for v in d:
        if v == anterior:
            continue
        anterior = v
        s, x = v >> cl & 1, v >> da & 1
        if ps and s and x != pd:
            if x and atual is not None:
                tramas.append(atual)
            atual, bits, nb = (None if x else []), 0, 0
        elif s and not ps and atual is not None:
            nb += 1
            if nb < 9:
                bits = bits << 1 | x
            else:
                atual.append(bits)
                bits, nb = 0, 0
        ps, pd = s, x
    return tramas


# ---------- ecra SSD1305 ----------
class Ecra:
    def __init__(self):
        self.ram = [[0] * 132 for _ in range(8)]
        self.inicio = 0
        self.ligado = True

    def aplica(self, tramas):
        pag = lo = hi = None        # cada captura pode comecar a meio: so desenha depois de saber onde
        col, n = None, 0
        for t in tramas:
            if len(t) < 3 or t[0] != ENDERECO:
                continue
            n += 1
            if t[1] == 0x00:
                for c in t[2:]:
                    if 0xB0 <= c <= 0xB7: pag = c & 7
                    elif c < 0x10: lo = c
                    elif c < 0x20: hi = c & 15
                    elif 0x40 <= c < 0x80: self.inicio = c & 63
                    elif c in (0xAC, 0xAF): self.ligado = True
                    elif c == 0xAE: self.ligado = False
                if lo is not None and hi is not None:
                    col = hi << 4 | lo
            elif t[1] == 0x40 and pag is not None and col is not None:
                for b in t[2:]:
                    if col < 132:
                        self.ram[pag][col] = b
                        col += 1
                lo, hi = col & 15, col >> 4
        return n

    def pontos(self):
        r = []
        for y in range(22):
            l = (y + self.inicio) & 63
            r.append(tuple(self.ram[l >> 3][c] >> (l & 7) & 1 for c in range(4, 132)))
        return tuple(r)


# ---------- janela ----------
ESTADO = {"n": 0, "hora": "", "linhas": [], "ligado": True, "texto": "A espera do Marantz...", "historico": []}
PAGINA = r"""<!DOCTYPE html><html lang="pt"><meta charset="utf-8"><title>Marantz em direto</title>
<style>body{margin:0;background:#16181d;color:#cfd6e4;font:16px system-ui,sans-serif;padding:24px}
h2{font-size:15px;font-weight:600;margin:26px 0 8px;color:#8f9bb3}canvas{display:block;width:100%;max-width:1150px;background:#000;border-radius:6px;image-rendering:pixelated}
#lcd{max-width:1150px;image-rendering:auto}#h{display:flex;flex-wrap:wrap;gap:10px}#h div{font-size:12px;color:#8f9bb3}#h canvas{width:256px;border-radius:4px}</style>
<div id="t">A ligar...</div><h2>O que o Marantz manda (128 x 22)</h2><canvas id="oled" width="1152" height="198"></canvas>
<h2>No nosso LCD (284 x 76), cada ponto a 2 x 2</h2><canvas id="lcd" width="1136" height="304"></canvas><h2>Ecras anteriores</h2><div id="h"></div>
<script>
let n=-1,ant='';const g=i=>document.getElementById(i);
function oled(c,l,k){const x=c.getContext('2d');x.fillStyle='#02040a';x.fillRect(0,0,c.width,c.height);x.fillStyle='#bfe4ff';
 l.forEach((r,y)=>{for(let i=0;i<r.length;i++)if(r[i]=='#')x.fillRect(i*k,y*k,k>3?k-1:k,k>3?k-1:k)})}
function lcd(c,l){const x=c.getContext('2d'),e=4;x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);x.fillStyle='#eaf6ff';
 l.forEach((r,y)=>{for(let i=0;i<r.length;i++)if(r[i]=='#')x.fillRect((14+i*2)*e,(6+y*2)*e,2*e,2*e)});
 x.fillStyle='#1d6fd8';x.fillRect(14*e,57*e,256*e,e/2);x.fillStyle='#7f8da3';x.font=(10*e)+'px sans-serif';x.fillText('(aqui: musica, artista, barras)',14*e,70*e)}
async function v(){try{const r=await(await fetch('/e')).json();g('t').textContent=r.hora+'  '+r.texto;
 if(r.n!=n){n=r.n;const novo=r.historico.map(q=>q.hora).join();if(r.linhas.length){oled(g('oled'),r.linhas,9);lcd(g('lcd'),r.linhas)}
 if(novo==ant)return;ant=novo;const h=g('h');h.textContent='';for(const q of r.historico){const d=document.createElement('div'),c=document.createElement('canvas');c.width=256;c.height=44;oled(c,q.linhas,2);d.append(c,q.hora);h.append(d)}}}
 catch(e){g('t').textContent='O programa esta parado.'}finally{setTimeout(v,40)}}v()</script></html>"""


class Pedido(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/e":
            tipo, corpo = "application/json", json.dumps(ESTADO).encode()
        elif self.path == "/":
            tipo, corpo = "text/html; charset=utf-8", PAGINA.encode()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def log_message(self, *a):
        pass


def janela():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Pedido)      # so neste PC
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/" % srv.server_port
    print("Janela:", url, "(se nao abrir sozinha, cola isto no browser)", flush=True)
    if "SEM_BROWSER" not in os.environ:
        webbrowser.open(url)


def mostra(li, hora, guarda, f):
    """Poe a imagem na janela. guarda: fica tambem no ficheiro e na lista dos anteriores."""
    ESTADO.update(linhas=li, hora=hora, n=ESTADO["n"] + 1)
    if guarda:
        ESTADO["historico"] = [{"hora": hora, "linhas": li}] + ESTADO["historico"][:35]
        f.write("== %s\n%s\n" % (hora, "\n".join(li)))
        f.flush()


def procura():
    if len(sys.argv) > 1:
        portas = [("G", sys.argv[1]), ("S3", sys.argv[1])]
    else:
        ids = sorted(glob.glob("/dev/serial/by-id/*"))
        portas = [("G", p) for p in ids if "LogicAnalyzer" in p]
        portas = [("S3", p) for p in ids if re.search("1a86|Silicon_Labs|CP210|Espressif|JTAG|USB_Serial|USB_Single", p, re.I)
                  and not re.search("LogicAnalyzer|SONOFF|Zigbee", p, re.I)] + portas
    if not portas:
        sys.exit("Nao encontro nem a S3 nem o LogicAnalyzer. Estao ligados ao USB?")
    for tipo, p in portas:
        try:
            return (S3 if tipo == "S3" else Gusman)(p)
        except (TimeoutError, RuntimeError):
            print("Sem resposta de", p, "como", "ESP32-S3" if tipo == "S3" else "LogicAnalyzer", flush=True)
        except OSError as e:
            print("Nao consigo abrir %s: %s" % (p, e), flush=True)
    sys.exit("Nenhum respondeu. Fecha o LogicAnalyzer e o Arduino, tira e volta a por o USB. A S3 ja tem o marantz_vivo_s3.bin?")


def corre_s3(g, f):
    ultima = guardada = None
    desde = time.time()
    ESTADO["texto"] = "em tempo real (ESP32-S3)"
    while True:
        for l in g.linhas(0.1):
            if l.startswith("@") and len(l) == 706:
                ESTADO["texto"] = "em tempo real (ESP32-S3)" + ("" if l[1] == "1" else "  -  ecra desligado pelo Marantz")
                try:
                    v = ["".join(".#"[int(b)] for b in bin(int("1" + l[2 + y * 32:34 + y * 32], 16))[3:]) for y in range(22)]
                except ValueError:
                    continue
                if v != ultima:
                    ultima, desde = v, time.time()
                    mostra(v, time.strftime("%H:%M:%S"), False, f)
            elif l.startswith("#"):
                print(time.strftime("%H:%M:%S"), l[1:], flush=True)
                f.write("-- %s %s\n" % (time.strftime("%H:%M:%S"), l[1:]))
        # so guarda o que ficou parado: o texto a deslizar enchia o ficheiro
        if ultima and ultima != guardada and time.time() - desde > 0.4:
            guardada = ultima
            mostra(ultima, time.strftime("%H:%M:%S"), True, f)


def corre_gusman(g, f):
    depois = min(DEPOIS, g.memoria - ANTES - 100)
    ecra, visto, da = Ecra(), None, None
    while True:
        d = g.captura([0, 1, 2], FREQ, ANTES, depois)
        if da is None:              # qual das entradas e o SDA?
            conta = {c: sum(t[:1] == [ENDERECO] for t in i2c(d, 0, c)) for c in (1, 2)}
            m = max(conta, key=conta.get)
            if not conta[m]:
                print("Ha sinal no SCL mas nao percebo o SDA. Confirma o fio.", flush=True)
                continue
            da = m
        n = ecra.aplica(i2c(d, 0, da))
        p, hora = ecra.pontos(), time.strftime("%H:%M:%S")
        ESTADO.update(hora=hora, texto="em direto, um ecra a cada 2 a 3 segundos" if ecra.ligado else "ecra desligado pelo Marantz")
        if n and p != visto:
            visto = p
            mostra(["".join("#" if x else "." for x in l) for l in p], hora, True, f)


def principal():
    g = procura()
    print(g.versao, "- ligado. Ctrl+C para sair.", flush=True)
    janela()
    try:
        with open(SAIDA, "a", encoding="utf-8") as f:
            (corre_s3 if isinstance(g, S3) else corre_gusman)(g, f)
    except KeyboardInterrupt:
        print("\nA fechar...")
    except (TimeoutError, RuntimeError, OSError) as e:
        print("\nErro:", e or "o aparelho deixou de responder")
    finally:
        g.fecha()
        print("Guardado em", os.path.abspath(SAIDA))


if __name__ == "__main__":
    principal()
