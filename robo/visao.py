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


def melhor(thumbs, descricao):
    """Devolve o índice da miniatura que mostra o que a descrição pede, ou None se nenhuma serve (ou -1 se a Groq falhou)."""
    k = os.environ.get("GROQ_KEY")
    if not k or not thumbs:
        return -1
    conteudo = [{"type": "text", "text": (
        f"A horror story narrator is saying: \"{descricao[:400]}\"\nWhich of these {len(thumbs)} stock-video frames (index 0..{len(thumbs) - 1}) "
        "would a film editor put on screen at this exact moment? It must clearly show the same kind of place, object or action, and look dark, "
        "old or eerie (no modern city, no sunny sky, no happy people, no mountains/landscape unless the narration is about that). "
        'If none fits well, answer -1. Answer JSON only: {"best": index}')}]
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
