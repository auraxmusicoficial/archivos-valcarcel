"""Olhos do robô: o modelo de visão da Groq (mesma GROQ_KEY) olha miniaturas de vídeos de banco e diz qual combina
com o que está sendo narrado (máx. 3 imagens por pedido, limite da Groq). Se a Groq falhar, não trava o robô."""
import base64, io, json, os, subprocess, time, urllib.error, urllib.request

MODELO = "qwen/qwen3.8-27b"


def _mini(url):
    from PIL import Image
    dados = subprocess.run(["curl", "-sL", "--max-time", "30", url], capture_output=True).stdout
    im = Image.open(io.BytesIO(dados)).convert("RGB"); im.thumbnail((256, 256))
    b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return base64.b64encode(b.getvalue()).decode()


def _gemini(thumbs, pergunta):
    k = os.environ.get("GEMINI_KEY")
    if not k:
        return -1
    partes = [{"text": pergunta}]
    for t in thumbs:
        try:
            partes.append({"inline_data": {"mime_type": "image/jpeg", "data": _mini(t)}})
        except Exception:
            partes.append({"text": "[missing image]"})
    corpo = {"contents": [{"parts": partes}], "generationConfig": {"temperature": 0.1, "responseMimeType": "application/json"}}
    for m in ("gemini-3.5-flash-lite", "gemini-3-flash"):
        try:
            r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                                       json.dumps(corpo).encode(), {"Content-Type": "application/json"})
            txt = json.load(urllib.request.urlopen(r, timeout=120))["candidates"][0]["content"]["parts"][0]["text"]
            b = int(json.loads(txt).get("best", -1)); time.sleep(4)
            return b if 0 <= b < len(thumbs) else None
        except Exception as e:
            print("visão (Gemini) falhou:", m, str(e)[:100]); time.sleep(5)
    return -1


def melhor(thumbs, descricao, epoca=""):
    """Devolve o índice da miniatura que mostra o que a descrição pede, ou None se nenhuma serve (ou -1 se a Groq falhou)."""
    if not thumbs:
        return -1
    pergunta = (f"A horror/mystery story narrator is saying: \"{descricao[:400]}\"\n" + (f"The story happens in: {epoca}.\n" if epoca else "") +
                f"Which of these {len(thumbs)} stock-video frames (index 0..{len(thumbs) - 1}) would a film editor put on screen at this exact moment? "
                "It must clearly show the same kind of place, object or action, fit the era (nothing modern if the era is old: no modern buildings, "
                "cars, tents, boats with motors, electric lights in a 1600s scene), and look dark, old or eerie. REJECT: UFOs, space, planets, stars "
                "fields, cells, abstract or CGI graphics, dancing or silhouetted figures, sunny skies, beaches, tourism, sports, happy people. "
                'If none fits well, answer -1. Answer JSON only: {"best": index}')
    b = _gemini(thumbs, pergunta)
    if b != -1:
        return b
    k = os.environ.get("GROQ_KEY")
    if not k:
        return -1
    conteudo = [{"type": "text", "text": pergunta}]
    for t in thumbs:
        try:
            conteudo.append({"type": "image_url", "image_url": {"url": "data:image/jpeg;base64," + _mini(t)}})
        except Exception:
            conteudo.append({"type": "text", "text": "[missing image]"})
    corpo = {"model": MODELO, "messages": [{"role": "user", "content": conteudo}], "max_tokens": 300, "temperature": 0.1,
             "response_format": {"type": "json_object"}}
    for tent in range(3):
        try:
            r = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", json.dumps(corpo).encode(),
                                       {"Authorization": "Bearer " + k, "Content-Type": "application/json", "User-Agent": "robo-valcarcel"})
            txt = json.load(urllib.request.urlopen(r, timeout=120))["choices"][0]["message"]["content"]
            b = int(json.loads(txt).get("best", -1))
            time.sleep(12)   # limite da Groq: 8.000 tokens por minuto
            return b if 0 <= b < len(thumbs) else None
        except urllib.error.HTTPError as e:
            print("visão (Groq) falhou:", e.code)
            if e.code == 429:
                time.sleep(20); continue
            break
        except Exception as e:
            print("visão (Groq) falhou:", str(e)[:120]); break
    return -1
