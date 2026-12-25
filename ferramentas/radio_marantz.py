#!/usr/bin/env python3
"""Radios na Internet para o Marantz Consolette, a partir de uma pagina no telemovel.

    python3 radio_marantz.py          depois abre no telemovel o endereco que ele mostrar

Dois modos:
  Pelo PC   o mpv toca aqui e o som vai por AirPlay. Precisa do mpv, e o PC fica ligado.
  Direto    manda o endereco da radio ao Marantz por UPnP e ele toca sozinho. As que ele nao sabe
            abrir (https, AAC, HLS) sao traduzidas para MP3 aqui no PC. Precisa do ffmpeg.

As radios guardadas ficam em ~/.config/radio_marantz.json. Sair: Ctrl+C.
"""
import http.client, http.server, json, os, re, secrets, shutil, signal, socket, subprocess, sys, tempfile, threading, time
import urllib.error, urllib.parse, urllib.request
from xml.etree import ElementTree
from xml.sax.saxutils import escape

PORTA = int(os.environ.get("PORTA", 8088))
NOME = "Consolette"
CONFIG = os.path.expanduser("~/.config/radio_marantz.json")
AGENTE = {"User-Agent": "radio_marantz/1.0"}
INICIAIS = [{"nome": "SomaFM Groove Salad", "url": "http://ice1.somafm.com/groovesalad-128-mp3"},
            {"nome": "SomaFM Secret Agent", "url": "http://ice1.somafm.com/secretagent-128-mp3"},
            {"nome": "SomaFM Drone Zone", "url": "http://ice1.somafm.com/dronezone-128-mp3"}]
SERVIDORES = ["de1", "de2", "fi1", "nl1", "at1"]
tranca = threading.RLock()


class Erro(Exception):
    pass


def url_valido(u):
    p = urllib.parse.urlsplit(u if isinstance(u, str) else "")
    return p.scheme in ("http", "https") and bool(p.hostname) and not re.search(r"[\s\x00-\x1f]", u)


# ---------- pelo PC: mpv -> AirPlay ----------
def corre(*a):
    return subprocess.run(a, capture_output=True, text=True, timeout=10, env=dict(os.environ, LC_ALL="C")).stdout


def saida():
    for tentativa in range(2):
        for l in corre("pactl", "list", "short", "sinks").splitlines():
            c = l.split("\t")
            if len(c) > 1 and ("raop_sink." + NOME).lower() in c[1].lower():
                return c[1]
        if not tentativa:
            corre("pactl", "load-module", "module-raop-discover")
            time.sleep(4)
    raise Erro("O PC nao ve o Marantz. Esta ligado e na mesma rede?")


class PeloPC:
    def __init__(self):
        self.p, self.meia = None, os.path.join(tempfile.mkdtemp(prefix="radio_"), "mpv")

    def toca(self, url):
        if not shutil.which("mpv"):
            raise Erro("Falta o mpv. No Fedora: sudo dnf install mpv")
        s = saida()
        self.para()
        self.p = subprocess.Popen(["mpv", "--no-config", "--no-video", "--no-terminal", "--ytdl=no", "--cache=yes",
                                   "--audio-device=pipewire/" + s, "--input-ipc-server=" + self.meia, "--", url],
                                  stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(12):             # se o endereco nao presta, o mpv sai logo
            time.sleep(0.25)
            if self.p.poll() is not None:
                raise Erro("Esta radio nao abriu. Experimenta outra com o mesmo nome.")

    def para(self):
        if self.p and self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(3)
            except subprocess.TimeoutExpired:
                self.p.kill()
                self.p.wait()
        self.p = None

    def titulo(self):
        if not self.p or self.p.poll() is not None:
            return ""
        try:
            with socket.socket(socket.AF_UNIX) as s:
                s.settimeout(1)
                s.connect(self.meia)
                s.sendall(b'{"command":["get_property","media-title"],"request_id":7}\n')
                d = b""
                while True:
                    b = s.recv(65536)
                    if not b:
                        return ""
                    d += b
                    *linhas, d = d.split(b"\n")
                    for l in linhas:
                        r = json.loads(l)
                        if r.get("request_id") == 7:
                            return str(r.get("data") or "")
        except (OSError, ValueError):
            return ""

    def vivo(self):
        return bool(self.p) and self.p.poll() is None

    def volume(self, v):
        corre("pactl", "set-sink-volume", saida(), "%d%%" % v)


# ---------- direto: UPnP ----------
class Direto:
    AV = "urn:schemas-upnp-org:service:AVTransport:1"
    RC = "urn:schemas-upnp-org:service:RenderingControl:1"

    def __init__(self):
        self.servicos, self.a_tocar = None, False

    def procura(self):
        if self.servicos:
            return self.servicos
        if "UPNP" in os.environ:
            return self.abre([os.environ["UPNP"]])
        try:                    # primeiro o endereco que serviu da ultima vez
            with open(CONFIG + ".upnp", encoding="utf-8") as f:
                return self.abre([f.read().strip()])
        except (OSError, ValueError, Erro):
            return self.abre(self.ssdp())

    def abre(self, locais):
        for l in locais:
            try:
                x = ElementTree.fromstring(urllib.request.urlopen(l, timeout=4).read())
            except (OSError, ValueError, http.client.HTTPException, ElementTree.ParseError):
                continue
            t = {e.tag.split("}")[-1]: (e.text or "") for e in x.iter()}
            if NOME.lower() not in " ".join(e.text or "" for e in x.iter()).lower():
                continue
            s = {}
            for e in x.iter():
                if e.tag.endswith("}service") or e.tag == "service":
                    f = {c.tag.split("}")[-1]: (c.text or "").strip() for c in e}
                    s[f.get("serviceType", "")] = urllib.parse.urljoin(t.get("URLBase") or l, f.get("controlURL", ""))
            if self.AV in s:
                self.servicos = s
                try:
                    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
                    with open(CONFIG + ".upnp", "w", encoding="utf-8") as f:
                        f.write(l)
                except OSError:
                    pass
                return s
        raise Erro("O Marantz nao respondeu ao modo direto. Espera um minuto e tenta outra vez, ou usa o modo Pelo PC.")

    @staticmethod
    def ip_do_marantz():        # o mesmo IP que o AirPlay ja encontrou
        try:
            m = re.search(r"raop_sink\.%s\S*?\.(\d+\.\d+\.\d+\.\d+)\." % NOME, corre("pactl", "list", "short", "sinks"), re.I)
        except (OSError, subprocess.SubprocessError):
            return ""
        return m.group(1) if m else ""

    @classmethod
    def ssdp(cls):
        ip, r = cls.ip_do_marantz(), []
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.4)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 4)
        try:                    # sair pela placa de rede da casa, nao pelo Docker ou VPN
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF, socket.inet_aton(meu_ip(ip or "192.168.1.104")))
        except OSError:
            pass
        for volta in range(3):
            for destino in ["239.255.255.250"] + ([ip] if ip else []):
                for alvo in ("urn:schemas-upnp-org:device:MediaRenderer:1", "upnp:rootdevice"):
                    try:
                        s.sendto(('M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 2\r\nST: %s\r\n\r\n'
                                  % alvo).encode(), (destino, 1900))
                    except OSError:
                        pass
            fim = time.time() + 3
            while time.time() < fim:
                try:
                    m = re.search(rb"(?im)^location:\s*(http://\S+)", s.recv(4096))
                except OSError:
                    continue
                u = m.group(1).decode("latin-1") if m else ""
                if u and u not in r:
                    r.append(u)
            if any(urllib.parse.urlsplit(u).hostname == ip for u in r) or (r and not ip):
                break
        s.close()
        r.sort(key=lambda u: urllib.parse.urlsplit(u).hostname != ip)
        print("Procura do Marantz (IP %s): %s" % (ip or "?", ", ".join(r) or "ninguem respondeu"), flush=True)
        return r

    def ordem(self, servico, acao, **a):
        corpo = ('<?xml version="1.0" encoding="utf-8"?><s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
                 's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/"><s:Body><u:%s xmlns:u="%s"><InstanceID>0</InstanceID>%s'
                 '</u:%s></s:Body></s:Envelope>') % (acao, servico, "".join("<%s>%s</%s>" % (k, escape(str(v)), k) for k, v in a.items()), acao)
        end = self.procura().get(servico)
        if not end:
            raise Erro("O Marantz nao tem este comando.")
        q = urllib.request.Request(end, corpo.encode(), {"Content-Type": 'text/xml; charset="utf-8"', "SOAPAction": '"%s#%s"' % (servico, acao)})
        try:
            return urllib.request.urlopen(q, timeout=8).read(20000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            t = e.read(5000).decode("utf-8", "replace")
            c, d = (re.search("<%s>(.*?)</" % k, t, re.S) for k in ("errorCode", "errorDescription"))
            raise Erro("O Marantz recusou (%s: %s %s)." % (acao, c.group(1) if c else e.code, d.group(1)[:80] if d else ""))
        except OSError as e:
            self.servicos = None        # pode ter mudado de porta: procurar de novo na proxima
            raise Erro("O Marantz nao respondeu (%s). Esta ligado? Tenta outra vez." % e)

    def estado(self):
        """So le: mostra no terminal o que o Marantz diz de si."""
        print("--- Estado do Marantz:", self.procura().get(self.AV))
        for serv, acao, a in ((self.AV, "GetTransportInfo", {}), (self.AV, "GetMediaInfo", {}), (self.AV, "GetCurrentTransportActions", {}),
                              (self.RC, "GetVolume", {"Channel": "Master"}), (self.RC, "GetMute", {"Channel": "Master"})):
            try:
                r = " ".join(re.sub(r"<[^>]*>", " ", self.ordem(serv, acao, **a) or "").split())[:400]
            except Erro as e:
                r = str(e)
            print("%s: %s" % (acao, r), flush=True)
        print("---", flush=True)

    def toca(self, url, nome="Radio"):
        meta = ('<DIDL-Lite xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/" xmlns:dc="http://purl.org/dc/elements/1.1/" '
                'xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/"><item id="0" parentID="-1" restricted="1"><dc:title>%s</dc:title>'
                '<upnp:class>object.item.audioItem.audioBroadcast</upnp:class><res protocolInfo="http-get:*:audio/mpeg:*">%s</res></item></DIDL-Lite>'
                % (escape(nome), escape(url)))
        for m in (meta, ""):            # ha aparelhos que embirram com a descricao
            try:
                self.ordem(self.AV, "SetAVTransportURI", CurrentURI=url, CurrentURIMetaData=m)
                self.ordem(self.AV, "Play", Speed=1)
                self.a_tocar = True
                return
            except Erro as e:
                erro = e
                try:
                    self.ordem(self.AV, "Stop")
                except Erro:
                    pass
                time.sleep(1)
        print("Recusou %s: %s" % (url, erro), flush=True)
        self.estado()
        raise erro

    def para(self):
        if self.a_tocar:
            self.a_tocar = False
            self.ordem(self.AV, "Stop")

    def volume(self, v):
        self.ordem(self.RC, "SetVolume", Channel="Master", DesiredVolume=v)


# ---------- tradutor: qualquer radio -> MP3 simples ----------
fluxo = {"chave": "", "url": ""}


def ele_sabe(url):
    """O Marantz abre isto sozinho? Devolve o endereco final, ou None se for preciso traduzir."""
    if not url.lower().startswith("http:"):
        return None
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENTE), timeout=6) as q:
            fim, tipo = q.geturl(), (q.headers.get("Content-Type") or "").lower()
    except http.client.BadStatusLine:       # servidores antigos que respondem "ICY 200 OK"
        return url
    except urllib.error.HTTPError as e:
        raise Erro("Esta radio nao esta no ar (erro %d)." % e.code)
    except (OSError, http.client.HTTPException):
        return None
    return fim if fim.lower().startswith("http:") and tipo.split(";")[0] in ("audio/mpeg", "audio/mp3") else None


def traduz(url):
    if not shutil.which("ffmpeg"):
        raise Erro("Esta precisa de ser traduzida e falta o ffmpeg. No Fedora: sudo dnf install ffmpeg-free")
    fluxo.update(chave=secrets.token_hex(6), url=url)
    return "http://%s:%d/ouvir/%s.mp3" % (meu_ip(urllib.parse.urlsplit(direto.procura()[Direto.AV]).hostname), PORTA, fluxo["chave"])


# ---------- radios ----------
def le_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            c = json.load(f)
        return [r for r in c["radios"] if url_valido(r["url"]) and isinstance(r["nome"], str)]
    except (OSError, ValueError, KeyError, TypeError):
        return list(INICIAIS)


def grava_config():
    os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
    with open(CONFIG + ".novo", "w", encoding="utf-8") as f:
        json.dump({"radios": radios}, f, ensure_ascii=False, indent=1)
    os.replace(CONFIG + ".novo", CONFIG)


def pesquisa(texto="", pais="", genero=""):
    """Tudo vazio = as mais ouvidas do mundo. Os campos juntam-se: Portugal + jazz + um bocado do nome."""
    q = {"limit": 80, "hidebroken": "true", "order": "clickcount", "reverse": "true"}
    if texto:
        q["name"] = texto
    if re.fullmatch("[A-Z]{2}", pais):
        q["countrycode"] = pais
    if genero:
        q["tag"] = genero
    q = urllib.parse.urlencode(q)
    for s in SERVIDORES:
        base = os.environ.get("RADIOS", "https://%s.api.radio-browser.info" % s)
        try:
            l = json.load(urllib.request.urlopen(urllib.request.Request(base + "/json/stations/search?" + q, headers=AGENTE), timeout=5))
        except (OSError, ValueError):
            continue
        r, vistos = [], set()
        for e in l:
            u = e.get("url_resolved") or e.get("url")
            if url_valido(u) and u not in vistos:
                vistos.add(u)
                r.append({"nome": str(e.get("name", "")).strip()[:80] or u, "url": u,
                          "info": " · ".join(str(x) for x in (e.get("country"), e.get("codec"), "%s kbps" % e["bitrate"] if e.get("bitrate") else "") if x)})
        return r
    raise Erro("A lista de radios nao respondeu. Ha Internet?")


radios = le_config()
pc, direto = PeloPC(), Direto()
estado = {"nome": "", "url": "", "modo": "pc", "volume": 25, "traduzida": False, "aviso": ""}


def para_tudo():
    pc.para()
    try:
        direto.para()
    except Erro:
        pass
    fluxo.update(chave="", url="")
    estado.update(nome="", url="", traduzida=False, aviso="")


def faz(caminho, d):
    with tranca:
        if caminho == "/toca":
            url, nome = d.get("url"), str(d.get("nome") or "Radio")[:80]
            if not url_valido(url):
                raise Erro("Endereco invalido. Tem de comecar por http.")
            para_tudo()
            if estado["modo"] == "direto":
                sabe = ele_sabe(url)
                try:
                    try:
                        direto.toca(sabe or traduz(url), nome)
                    except Erro:
                        if not sabe or not shutil.which("ffmpeg"):
                            raise
                        sabe = None         # era MP3 e mesmo assim recusou: vai traduzida
                        direto.toca(traduz(url), nome)
                    estado["traduzida"] = not sabe
                except Erro as e:           # o Direto falhou: segue por AirPlay
                    print("Direto falhou (%s). A tocar pelo PC." % e, flush=True)
                    fluxo.update(chave="", url="")
                    estado.update(modo="pc", aviso="O Direto falhou, passei para Pelo PC", volume=min(estado["volume"], 25))
            if estado["modo"] == "pc":
                pc.volume(estado["volume"])
                pc.toca(url)
            estado.update(nome=nome, url=url)
        elif caminho == "/para":
            para_tudo()
        elif caminho == "/volume":
            v = max(0, min(100, int(d.get("volume", 0))))
            (direto if estado["modo"] == "direto" else pc).volume(v)
            estado["volume"] = v
        elif caminho == "/modo":
            if d.get("modo") not in ("pc", "direto"):
                raise Erro("Modo desconhecido.")
            if d["modo"] == "direto":
                direto.procura()
            para_tudo()
            estado["modo"] = d["modo"]
        elif caminho == "/guarda":
            if not url_valido(d.get("url")):
                raise Erro("Endereco invalido. Tem de comecar por http.")
            if not any(r["url"] == d["url"] for r in radios):
                radios.append({"nome": str(d.get("nome") or d["url"])[:80], "url": d["url"]})
                grava_config()
        elif caminho == "/apaga":
            radios[:] = [r for r in radios if r["url"] != d.get("url")]
            grava_config()
        else:
            raise Erro("Nao sei fazer isso.")


PAGINA = r"""<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Rádio Marantz</title><style>
:root{color-scheme:dark;--f:#111418;--c:#1c2128;--t:#edf1f6;--s:#98a3b3;--a:#5aa9ff}
*{box-sizing:border-box}body{margin:0;background:var(--f);color:var(--t);font:17px/1.35 system-ui,sans-serif;padding:16px 16px 190px;max-width:640px;margin:auto}
h1{font-size:21px;margin:4px 0 14px}h2{font-size:15px;color:var(--s);margin:26px 0 8px;font-weight:600}
button,input{font:inherit;color:inherit;border:0;border-radius:12px;background:var(--c);min-height:48px}
button{cursor:pointer}button:focus-visible,input:focus-visible{outline:2px solid var(--a)}
.r{display:flex;gap:8px;margin-bottom:8px}.r .n{flex:1;min-width:0;text-align:left;padding:10px 14px;overflow-wrap:anywhere}
.r .n small{display:block;color:var(--s);font-size:13px}.r .x{width:48px;flex:none;color:var(--s);font-size:20px}.r.on .n{background:#1e3a5c}
form{display:flex;gap:8px}form input{flex:1;min-width:0;padding:0 14px}form button{padding:0 18px;background:var(--a);color:#06121f;font-weight:600}
#b{position:fixed;left:0;right:0;bottom:0;background:#171b21;border-top:1px solid #2a313b;padding:12px 16px calc(12px + env(safe-area-inset-bottom))}
#b>div{max-width:608px;margin:auto}#q{font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#m{color:var(--s);font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;min-height:19px}
#v{display:flex;align-items:center;gap:12px;margin-top:8px}#v input{flex:1;min-width:0;min-height:44px;background:none;padding:0;accent-color:var(--a)}#v output{width:34px;text-align:right}
#p{padding:0 20px}#e{color:#ff9a8f;min-height:22px;margin:10px 0 0;font-size:15px}
.ch{display:flex;gap:8px;overflow-x:auto;padding:3px 3px 10px;margin:0 -3px}.ch button{flex:none;min-height:44px;padding:0 15px;border-radius:22px;font-size:15px}.ch .on{background:var(--a);color:#06121f;font-weight:600}
.modo{display:flex;gap:8px}.modo button{flex:1}.modo .on{background:#1e3a5c}</style></head><body>
<h1>Rádio Marantz</h1><form id="f"><input id="t" type="search" placeholder="Procurar rádio ou colar endereço" aria-label="Procurar rádio"><button>Ir</button></form>
<p id="e" role="status"></p><h2>As minhas rádios</h2><div id="l"></div>
<h2>Descobrir</h2><div class="ch" id="pa"></div><div class="ch" id="ge"></div><div id="res"></div>
<h2>Como toca</h2><div class="modo"><button id="mpc">Pelo PC</button><button id="mdi">Direto no Marantz</button></div>
<div id="b"><div><div id="q">Parado</div><div id="m"></div><div id="v"><input id="vol" type="range" min="0" max="100" aria-label="Volume"><output id="o"></output><button id="p">Parar</button></div></div></div>
<script>
const g=i=>document.getElementById(i);let E={},mexe=false,ocup=false;
async function api(c,d){const r=await fetch(c,d?{method:'POST',headers:{'Content-Type':'application/json','X-Radio':'1'},body:JSON.stringify(d)}:{});const j=await r.json();if(j.erro)throw Error(j.erro);return j}
async function faz(c,d,msg){if(ocup)return;ocup=true;g('e').textContent=msg||'';try{E=await api(c,d);g('e').textContent='';pinta()}catch(x){g('e').textContent=x.message}finally{ocup=false}}
function linha(r,guardada){const d=document.createElement('div');d.className='r'+(E.url==r.url?' on':'');d.dataset.u=r.url;const n=document.createElement('button'),x=document.createElement('button');
 n.className='n';n.textContent=r.nome;if(r.info){const s=document.createElement('small');s.textContent=r.info;n.append(s)}n.onclick=()=>faz('/toca',r,'A abrir '+r.nome+'…');
 x.className='x';x.textContent=guardada?'×':'+';x.setAttribute('aria-label',(guardada?'Apagar ':'Guardar ')+r.nome);
 x.onclick=()=>{if(!guardada||confirm('Apagar '+r.nome+'?'))faz(guardada?'/apaga':'/guarda',r)};d.append(n,x);return d}
let ant='';function pinta(){const k=JSON.stringify([E.radios,E.url]);if(k!=ant){ant=k;g('l').replaceChildren(...E.radios.map(r=>linha(r,true)));document.querySelectorAll('#res .r').forEach(d=>d.classList.toggle('on',d.dataset.u==E.url))}
 g('q').textContent=E.nome||'Parado';g('m').textContent=E.aviso||E.titulo||(E.traduzida?'Traduzida pelo PC para MP3':'');g('mpc').className=E.modo=='pc'?'on':'';g('mdi').className=E.modo=='direto'?'on':'';if(!mexe){g('vol').value=E.volume;g('o').textContent=E.volume}}
const PA=[['','Mundo'],['PT','Portugal'],['FR','França'],['ES','Espanha'],['BR','Brasil'],['GB','Reino Unido'],['US','EUA'],['DE','Alemanha'],['IT','Itália'],['CH','Suíça'],['BE','Bélgica'],['NL','Holanda']],
GE=[['','Tudo'],['news','Notícias'],['pop','Pop'],['rock','Rock'],['jazz','Jazz'],['classical','Clássica'],['electronic','Eletrónica'],['80s','Anos 80'],['90s','Anos 90'],['chillout','Calma'],['fado','Fado'],['metal','Metal'],['talk','Conversa']];
let pais='PT',gen='',ped=0;
async function descobre(){const eu=++ped;g('e').textContent='A procurar…';try{const r=await api('/pesquisa?'+new URLSearchParams({q:g('t').value.trim(),pais,genero:gen}));if(eu!=ped)return;
 g('e').textContent=r.lista.length?'':'Não encontrei nenhuma. Experimenta em «Mundo» ou «Tudo».';g('res').replaceChildren(...r.lista.map(x=>linha(x,false)))}catch(x){if(eu==ped)g('e').textContent=x.message}}
function fichas(id,l,le,poe){const c=g(id);c.replaceChildren(...l.map(([v,n])=>{const b=document.createElement('button');b.textContent=n;b.className=v==le()?'on':'';b.setAttribute('aria-pressed',v==le());
 b.onclick=()=>{poe(v);c.querySelectorAll('button').forEach(o=>{o.className=o==b?'on':'';o.setAttribute('aria-pressed',o==b)});descobre()};return b}))}
fichas('pa',PA,()=>pais,v=>pais=v);fichas('ge',GE,()=>gen,v=>gen=v);descobre();
g('f').onsubmit=async e=>{e.preventDefault();const t=g('t').value.trim();if(/^https?:/i.test(t))return faz('/toca',{url:t,nome:t.replace(/^https?:\/\//i,'')},'A abrir…');await descobre();if(t)g('pa').previousElementSibling.scrollIntoView({behavior:'smooth'})};
g('t').addEventListener('search',()=>{if(!g('t').value)descobre()});
g('vol').oninput=e=>{mexe=true;g('o').textContent=e.target.value};g('vol').onchange=async e=>{await faz('/volume',{volume:+e.target.value});mexe=false};
g('p').onclick=()=>faz('/para',{});g('mpc').onclick=()=>faz('/modo',{modo:'pc'});g('mdi').onclick=()=>faz('/modo',{modo:'direto'},'A procurar o Marantz…');
async function ve(){if(!ocup)try{const n=await api('/estado');if(!ocup){E=n;pinta()}}catch(x){g('m').textContent='O PC não responde.'}setTimeout(ve,3000)}ve()</script></body></html>"""


class Pedido(http.server.BaseHTTPRequestHandler):
    def responde(self, corpo, tipo="application/json", codigo=200):
        corpo = corpo.encode() if isinstance(corpo, str) else json.dumps(corpo, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corpo)

    def da_casa(self):          # so pelo numero de IP (ou nome local): trava paginas alheias que apontem para aqui
        h = (self.headers.get("Host") or "").rsplit(":", 1)[0].lower()
        return bool(re.fullmatch(r"[\d.]+|localhost|[a-z0-9-]+(\.local)?", h))

    def estado(self):
        if tranca.acquire(blocking=False):      # se esta a mudar de radio, nao mexe
            try:
                if estado["modo"] == "pc" and estado["url"] and not pc.vivo():
                    estado.update(nome="", url="")
            finally:
                tranca.release()
        t = pc.titulo() if estado["modo"] == "pc" else ""
        self.responde(dict(estado, radios=radios, titulo="" if t in estado["url"].split("/") else t))

    def ouvir(self, so_cabeca=False):
        """O Marantz vem buscar aqui a radio traduzida."""
        chave, url = fluxo["chave"], fluxo["url"]
        print("Pedido de %s: %s %s | %s" % (self.client_address[0], self.command, self.path, "; ".join("%s=%s" % h for h in self.headers.items())), flush=True)
        if not chave or self.path != "/ouvir/%s.mp3" % chave:
            return self.responde({"erro": "Nao existe."}, codigo=404)
        self.send_response(200)
        self.send_header("Content-Type", "audio/mpeg")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.send_header("Accept-Ranges", "none")
        self.send_header("icy-name", "Radio")
        self.send_header("icy-br", "192")
        self.send_header("transferMode.dlna.org", "Streaming")
        self.send_header("contentFeatures.dlna.org", "DLNA.ORG_PN=MP3;DLNA.ORG_OP=00;DLNA.ORG_CI=1;DLNA.ORG_FLAGS=01700000000000000000000000000000")
        self.end_headers()
        self.close_connection = True
        if so_cabeca:
            return
        p = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-protocol_whitelist", "http,https,tcp,tls,crypto,hls",
                              "-user_agent", AGENTE["User-Agent"], "-rw_timeout", "15000000", "-i", url, "-map", "0:a:0", "-vn",
                              "-ac", "2", "-ar", "44100", "-b:a", "192k", "-f", "mp3", "-"],
                             stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
        try:
            self.connection.settimeout(30)
            while fluxo["chave"] == chave:
                b = p.stdout.read1(16384)
                if not b:
                    break
                self.wfile.write(b)
        except OSError:
            pass
        finally:
            p.kill()
            p.wait()

    def do_HEAD(self):
        self.ouvir(True) if self.da_casa() and self.path.startswith("/ouvir/") else self.send_error(404)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        if not self.da_casa():
            return self.responde({"erro": "Endereco nao permitido."}, codigo=403)
        try:
            if u.path.startswith("/ouvir/"):
                self.ouvir()
            elif u.path == "/":
                self.responde(PAGINA, "text/html")
            elif u.path == "/estado":
                self.estado()
            elif u.path == "/pesquisa":
                p = urllib.parse.parse_qs(u.query)
                self.responde({"lista": pesquisa(*(p.get(k, [""])[0].strip()[:80] for k in ("q", "pais", "genero")))})
            else:
                self.responde({"erro": "Nao existe."}, codigo=404)
        except Erro as e:
            self.responde({"erro": str(e)})

    def do_POST(self):
        if not self.da_casa() or self.headers.get("X-Radio") != "1":
            return self.responde({"erro": "Pedido nao permitido."}, codigo=403)
        try:
            n = int(self.headers.get("Content-Length") or 0)
            if n > 10000:
                raise ValueError
            faz(urllib.parse.urlsplit(self.path).path, json.loads(self.rfile.read(n) or b"{}"))
            self.estado()
        except Erro as e:
            self.responde({"erro": str(e)})
        except (ValueError, TypeError, AttributeError):
            self.responde({"erro": "Pedido mal feito."}, codigo=400)
        except (OSError, subprocess.SubprocessError) as e:
            self.responde({"erro": "Falhou: %s" % e})

    def log_message(self, *a):
        pass


def meu_ip(alvo="192.168.1.104"):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect((alvo, 9))
            return s.getsockname()[0]
        except OSError:
            return "127.0.0.1"


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))
    if sys.argv[1:] == ["estado"]:
        try:
            direto.estado()
        except Erro as e:
            print(e)
        sys.exit()
    try:
        srv = http.server.ThreadingHTTPServer(("0.0.0.0", PORTA), Pedido)
    except OSError as e:
        sys.exit("Nao consigo usar a porta %d (%s). Ja esta aberto noutro terminal?" % (PORTA, e))
    srv.daemon_threads = True
    print("Abre no telemovel (mesmo Wi-Fi):  http://%s:%d\nNo PC:  http://localhost:%d\nCtrl+C para sair." % (meu_ip(), PORTA, PORTA), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        para_tudo()
