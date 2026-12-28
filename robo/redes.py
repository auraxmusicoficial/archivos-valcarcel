"""Facebook (e Instagram/TikTok, quando conectados) do Los Archivos Valcárcel pelo Buffer (conta própria do canal, 24/12/2026).
O vídeo fica num release do GitHub (link público que o Buffer baixa) e é agendado no mesmo horário do YouTube.
A chave fica só no Secret BUFFER_KEY; sem ela, nada disto roda."""
import json, os, subprocess, urllib.request
from datetime import datetime, timedelta
from comum import BRT

REPO = os.environ.get("GITHUB_REPOSITORY", "auraxmusicoficial/archivos-valcarcel")
MUT = """mutation($input: CreatePostInput!) { createPost(input: $input) { __typename
  ... on PostActionSuccess { post { id } } ... on InvalidInputError { message } ... on UnexpectedError { message } } }"""
_CANAIS = None


def ativo():
    return bool(os.environ.get("BUFFER_KEY"))


def gql(q, v=None):
    req = urllib.request.Request("https://api.buffer.com", json.dumps({"query": q, "variables": v or {}}).encode(),
                                 {"Authorization": "Bearer " + os.environ["BUFFER_KEY"], "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=120))


def canais():
    """{'facebook': id, 'instagram': id, 'tiktok': id} conforme o que estiver conectado no Buffer."""
    global _CANAIS
    if _CANAIS is None:
        org = gql("{ account { organizations { id } } }")["data"]["account"]["organizations"][0]["id"]
        lista = gql('{ channels(input: {organizationId: "%s"}) { id service name } }' % org)
        _CANAIS = {c["service"]: c["id"] for c in lista["data"]["channels"]}
        print("Buffer conectado:", {k: v[:6] + "…" for k, v in _CANAIS.items()})
    return _CANAIS


def hospedar(arquivo, nome, quando=None):
    # 28/12/2026: o release leva a DATA DE PUBLICAÇÃO (não a de hoje), para o vídeo só ser apagado depois que o post sair
    tag = f"pub-{(quando.astimezone(BRT) if quando else datetime.now(BRT)):%Y-%m-%d}"
    if subprocess.run(["gh", "release", "view", tag, "-R", REPO], capture_output=True).returncode != 0:
        subprocess.run(["gh", "release", "create", tag, "-R", REPO, "-t", f"Publicaciones {tag[4:]}", "-n", "videos del día (el robot los borra después)"], check=True)
    import shutil
    alvo = os.path.join(os.path.dirname(str(arquivo)), nome)
    if os.path.abspath(str(arquivo)) != os.path.abspath(alvo):
        shutil.copy(str(arquivo), alvo)
    subprocess.run(["gh", "release", "upload", tag, alvo, "--clobber", "-R", REPO], check=True)
    return f"https://github.com/{REPO}/releases/download/{tag}/{nome}"


def limpar_releases(dias=3):
    """Apaga um release só quando TODOS os vídeos dele já foram publicados há mais de `dias` dias.
    28/12/2026: o Buffer busca o vídeo no GitHub na hora de publicar, então nada agendado pode ser apagado.
    A data de publicação vem do nome do arquivo (longo_AAAAMMDDhhmm.mp4 / short_AAAAMMDDhhmm.mp4)."""
    import re
    out = subprocess.run(["gh", "release", "list", "-R", REPO, "--limit", "60", "--json", "tagName"], capture_output=True, text=True).stdout
    limite = (datetime.utcnow() - timedelta(days=dias)).strftime("%Y%m%d")
    for r in json.loads(out or "[]"):
        tag = r["tagName"]
        if not tag.startswith("pub-"):
            continue
        info = subprocess.run(["gh", "release", "view", tag, "-R", REPO, "--json", "assets"], capture_output=True, text=True).stdout
        nomes = [x["name"] for x in json.loads(info or "{}").get("assets", [])]
        datas = [m.group(1) for n in nomes for m in [re.search(r"_(\d{8})\d{4}\.mp4$", n)] if m]
        if not nomes or len(datas) != len(nomes) or max(datas) >= limite:
            continue   # na dúvida, não apaga
        subprocess.run(["gh", "release", "delete", tag, "-R", REPO, "--yes", "--cleanup-tag"], capture_output=True)
        print("release apagado (já publicado):", tag)


def _post(rede, url, texto, quando_iso, meta):
    cid = canais().get(rede)
    if not cid:
        return None
    inp = {"channelId": cid, "text": texto, "assets": [{"video": {"url": url}}], "metadata": meta,
           "mode": "customScheduled", "dueAt": quando_iso, "schedulingType": "automatic", "needsApproval": False}
    try:
        res = gql(MUT, {"input": inp})["data"]["createPost"]
        if res["__typename"] == "PostActionSuccess":
            print("Buffer: agendado em", rede); return res["post"]["id"]
        print("Buffer recusou", rede, res)
    except Exception as e:
        print("Buffer falhou", rede, e)
    return None


def agendar_short(arquivo, titulo, texto, quando_utc):
    """Short → Reel no Facebook (e no Instagram/TikTok se conectados)."""
    if not ativo():
        return {}
    try:
        limpar_releases()   # apaga os vídeos cujo post já saiu há mais de 3 dias
    except Exception:
        pass
    url = hospedar(arquivo, f"short_{quando_utc:%Y%m%d%H%M}.mp4", quando_utc)
    q = quando_utc.strftime("%Y-%m-%dT%H:%M:%S.000Z"); ids = {}
    for rede, meta in (("facebook", {"facebook": {"type": "reel"}}),
                       ("instagram", {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}}),
                       ("tiktok", {"tiktok": {"title": titulo[:90], "isAiGenerated": True}})):
        if rede == "facebook" and "instagram" in canais():
            continue   # com o Instagram conectado, o Reel chega à página pelo compartilhamento automático (sem repetir)
        pid = _post(rede, url, texto, q, meta)
        if pid:
            ids[rede] = pid
    return ids


def agendar_longo(arquivo, texto, quando_utc):
    """Parte do caso → vídeo longo na página do Facebook."""
    if not ativo():
        return {}
    url = hospedar(arquivo, f"longo_{quando_utc:%Y%m%d%H%M}.mp4", quando_utc)
    pid = _post("facebook", url, texto, quando_utc.strftime("%Y-%m-%dT%H:%M:%S.000Z"), {"facebook": {"type": "post"}})
    return {"facebook": pid} if pid else {}


def conferir(ids):
    """Mostra o estado de cada post agendado (sem mudar nada)."""
    campos = [f["name"] for f in gql('{ __type(name: "Post") { fields { name } } }')["data"]["__type"]["fields"]]
    print("campos do post:", campos)
    quer = [c for c in ("id", "status", "dueAt", "text") if c in campos]
    extra = " error { message }" if "error" in campos else ""
    extra += " assets { __typename ... on VideoAsset { source thumbnail } }" if "assets" in campos else ""
    for pid in ids:
        try:
            r = gql('{ post(input: {id: "%s"}) { %s%s } }' % (pid, " ".join(quer), extra))
            post = (r.get("data") or {}).get("post") or {}; post.pop("text", None)
            print("POST", json.dumps(post or r, ensure_ascii=False)[:600])
        except Exception as e:
            print("POST", pid, "erro:", getattr(e, "read", lambda: b"")()[:400] or e)
