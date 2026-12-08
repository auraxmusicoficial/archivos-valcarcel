"""Envio direto ao YouTube de Los Archivos Valcárcel (API oficial, grátis): sobe o vídeo agendado (privado + publishAt)."""
import json, os, urllib.error, urllib.parse, urllib.request


def token():
    d = urllib.parse.urlencode({"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
                                "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen("https://oauth2.googleapis.com/token", d, timeout=60))["access_token"]


def enviar(arquivo, titulo, descricao, tags, publicar_em_iso, categoria="24"):
    tok = token()
    meta = {"snippet": {"title": titulo[:100], "description": descricao[:4900], "tags": tags[:15], "categoryId": categoria,
                        "defaultLanguage": "es", "defaultAudioLanguage": "es"},
            "status": {"privacyStatus": "private", "publishAt": publicar_em_iso, "selfDeclaredMadeForKids": False,
                       "embeddable": True, "containsSyntheticMedia": True}}   # imagens criadas por IA: marcado como conteúdo sintético
    import os as _os
    tam = _os.path.getsize(arquivo)
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status&notifySubscribers=true",
        json.dumps(meta).encode(), {"Authorization": "Bearer " + tok, "Content-Type": "application/json; charset=UTF-8",
                                    "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(tam)})
    url = urllib.request.urlopen(req, timeout=60).headers["Location"]
    PED = 64 * 1024 * 1024; ini = 0; vid = None   # envia em pedaços de 64 MB (vídeos longos são grandes)
    with open(arquivo, "rb") as f:
        while ini < tam:
            f.seek(ini); bloco = f.read(PED); fim = ini + len(bloco) - 1
            up = urllib.request.Request(url, bloco, {"Content-Type": "video/mp4", "Content-Range": f"bytes {ini}-{fim}/{tam}"}, method="PUT")
            try:
                vid = json.load(urllib.request.urlopen(up, timeout=900))["id"]; break
            except urllib.error.HTTPError as e:
                if e.code != 308:
                    raise
                rg = e.headers.get("Range")
                ini = int(rg.split("-")[1]) + 1 if rg else ini
    return vid


def capa(vid, arquivo):
    """Envia a capa personalizada (precisa do canal verificado por telefone)."""
    tok = token()
    req = urllib.request.Request(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                                 open(arquivo, "rb").read(), {"Authorization": "Bearer " + tok, "Content-Type": "image/jpeg"})
    urllib.request.urlopen(req, timeout=120).read()


def ja_agendado(publicar_em_iso):
    """Trava contra duplicado: já existe no canal um vídeo agendado (ou publicado) para esse mesmo horário?"""
    from datetime import datetime
    tok = token(); H = {"Authorization": "Bearer " + tok}
    g = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))
    up = g("https://www.googleapis.com/youtube/v3/channels?part=contentDetails&mine=true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    ids = ",".join(i["contentDetails"]["videoId"] for i in g(
        f"https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&maxResults=15&playlistId={up}")["items"])
    alvo = datetime.fromisoformat(publicar_em_iso.replace("Z", "+00:00"))
    for v in g(f"https://www.googleapis.com/youtube/v3/videos?part=snippet,status&id={ids}")["items"]:
        st = v["status"]
        if st.get("publishAt") and datetime.fromisoformat(st["publishAt"].replace("Z", "+00:00")) == alvo:
            return v["snippet"]["title"]
        if st["privacyStatus"] == "public":
            pub = datetime.fromisoformat(v["snippet"]["publishedAt"].replace("Z", "+00:00"))
            if abs((pub - alvo).total_seconds()) < 40 * 60:
                return v["snippet"]["title"]
    return None


def _api(url, dados=None, metodo=None):
    req = urllib.request.Request(url, json.dumps(dados).encode() if dados is not None else None,
                                 {"Authorization": "Bearer " + token(), "Content-Type": "application/json"}, method=metodo)
    return json.load(urllib.request.urlopen(req, timeout=60))


def playlist(titulo, descricao):
    """Cria uma playlist pública e devolve o id."""
    r = _api("https://www.googleapis.com/youtube/v3/playlists?part=snippet,status",
             {"snippet": {"title": titulo[:150], "description": descricao[:4900], "defaultLanguage": "es"}, "status": {"privacyStatus": "public"}})
    return r["id"]


def na_playlist(pid, vid):
    _api("https://www.googleapis.com/youtube/v3/playlistItems?part=snippet",
         {"snippet": {"playlistId": pid, "resourceId": {"kind": "youtube#video", "videoId": vid}}})


def legenda(vid, texto_srt, idioma="es", nome="Español"):
    """Sobe a legenda (CC) do vídeo a partir do texto exato do roteiro."""
    import uuid
    b = uuid.uuid4().hex
    meta = json.dumps({"snippet": {"videoId": vid, "language": idioma, "name": nome, "isDraft": False}})
    corpo = (f"--{b}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{meta}\r\n--{b}\r\nContent-Type: application/octet-stream\r\n\r\n"
             f"{texto_srt}\r\n--{b}--\r\n").encode("utf-8")
    req = urllib.request.Request("https://www.googleapis.com/upload/youtube/v3/captions?part=snippet&uploadType=multipart", corpo,
                                 {"Authorization": "Bearer " + token(), "Content-Type": f"multipart/related; boundary={b}"})
    return json.load(urllib.request.urlopen(req, timeout=120))["id"]
