"""Voz do Julián: Gemini TTS, voz "Charon" (escolhida por Felipe em 07/12/2026), tom de conversa normal
e narração com emoção sem arrastar. Reserva automática: Kokoro (em_alex), que roda no próprio robô.
As marcas [SFX:...] são tiradas do texto antes de falar (o som entra depois, na mixagem)."""
import base64, json, os, re, time, urllib.error, urllib.request, wave
from pathlib import Path
from comum import run

VOZ = "Charon"
MODELOS = ["gemini-2.5-flash-preview-tts", "gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-3.8-flash-lite-tts"]   # se o Google aposentar um, tenta o próximo (mesma voz Charon)
ESTILOS_EN = {
    "conversa": "Say this in neutral Latin American Spanish, at a normal conversational pace, warm and close, like a friendly storyteller talking to friends, never whispering",
    "historia": "Say this in neutral Latin American Spanish like a great radio storyteller telling a mystery: fluid and clear, never whispering or dragging, the voice tightens with emotion in the scary moments and in the dialogues",
    "cierre": "Say this in neutral Latin American Spanish: first with the tension of the story's ending, then warm and conversational with the audience, normal pace, never whispering",
}
VAZOU = re.compile(r"lee en espa|lea en espa|espa[ñn]ol latino|ritmo normal|sin susurrar|narrador de radio|tono de conversaci|"
                   r"say this|latin american|storyteller|never whisper|voz se tensa", re.I)
ESTILOS = {
    "conversa": ("Lee en español latino neutro, a ritmo NORMAL de conversación, sin susurrar, sin voz jadeante, sin pausas largas: "
                 "cálido y cercano, como un youtuber que habla con amigos, con algo de humor y curiosidad"),
    "historia": ("Lee en español latino neutro como un gran narrador de radio contando una historia de misterio: ritmo fluido y claro, "
                 "sin susurrar, sin voz jadeante, sin arrastrar; la voz se tensa y gana emoción en los momentos de miedo y en los diálogos"),
    "cierre": ("Lee en español latino neutro: primero con la tensión del final de la historia, y después vuelve a un tono de conversación "
               "cálido y cercano con el público, ritmo normal, sin susurrar"),
}


def limpar(t):
    return re.sub(r"\s+", " ", re.sub(r"\[[^\]]*\]", " ", t)).strip()


def vazou(wav):
    """Transcreve a fala (Groq Whisper) e confere se a IA de voz leu as instruções junto com o texto."""
    k = os.environ.get("GROQ_KEY")
    if not k:
        return False
    try:
        import subprocess
        mp3 = str(wav) + ".chk.mp3"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], check=True)
        out = subprocess.run(["curl", "-sS", "--max-time", "120", "https://api.groq.com/openai/v1/audio/transcriptions",
                              "-H", f"Authorization: Bearer {k}", "-F", "model=whisper-large-v3-turbo", "-F", f"file=@{mp3}",
                              "-F", "language=es"], capture_output=True, text=True).stdout
        os.remove(mp3)
        return bool(VAZOU.search(json.loads(out).get("text", "")))
    except Exception as e:
        print("conferência da voz falhou (segue):", str(e)[:80]); return False


class GeminiFora(RuntimeError):
    """O servidor de voz não responde: melhor desistir desta rodada e tentar na próxima (sem trocar a voz do narrador)."""


_MUDO = {"n": 0}   # respostas que nunca chegaram, nesta rodada


def _gemini(texto, modo, saida_wav):
    if _MUDO["n"] >= 2:
        raise GeminiFora("o servidor de voz do Gemini não está respondendo nesta rodada")
    k = os.environ.get("GEMINI_KEY")
    if not k:
        raise RuntimeError("sem GEMINI_KEY")
    corpo = {"contents": [{"parts": [{"text": ESTILOS_EN.get(modo, ESTILOS_EN["historia"]) + ":\n" + texto}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
    ultimo = ""
    for m in MODELOS:
        for t in range(3):
            try:
                req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={k}",
                                             json.dumps(corpo).encode(), {"Content-Type": "application/json"})
                r = json.load(urllib.request.urlopen(req, timeout=150))   # servidor mudo não segura a rodada
                parts = (r.get("candidates") or [{}])[0].get("content", {}).get("parts") or []
                dados = next((p["inlineData"]["data"] for p in parts if "inlineData" in p), None)
                if dados:
                    pcm = base64.b64decode(dados)
                    seg = len(pcm) / 48000
                    # confere: fala muito curta ou longa demais = a IA cortou ou se perdeu
                    esperado = len(texto.split()) / 2.6
                    if seg < esperado * 0.55 or seg > esperado * 1.9:
                        ultimo = f"duração estranha {seg:.0f}s (esperado ~{esperado:.0f}s)"; time.sleep(5); continue
                    w = wave.open(str(saida_wav), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(pcm); w.close()
                    import qa
                    ok, motivo = qa.fala(saida_wav, texto, VAZOU)
                    if not ok and ("instrução" in motivo or "começo" in motivo or "a mais" in motivo) and qa.aparar(saida_wav, texto):
                        ok, motivo = qa.fala(saida_wav, texto, VAZOU)   # confere de novo depois do corte
                    if not ok:
                        ultimo = motivo; qa._log("voz", f"{motivo} — gerando de novo ({m})"); time.sleep(4); continue
                    return saida_wav
                ultimo = "sem áudio: " + str(r)[:150]; time.sleep(8)
            except urllib.error.HTTPError as e:
                ultimo = f"{m}: HTTP {e.code}"
                if e.code == 429:
                    time.sleep(35 if t < 2 else 0)
                    continue
                if e.code >= 500:   # servidor do Gemini caiu/sobrecarregado: espera e tenta de novo (não troca de voz à toa)
                    time.sleep(45); continue
                break
            except Exception as e:
                ultimo = f"{m}: {e}"
                if "timed out" in str(e).lower() or isinstance(e, TimeoutError):
                    _MUDO["n"] += 1
                    print(f"voz: o Gemini não respondeu ({_MUDO['n']}x nesta rodada)")
                    if _MUDO["n"] >= 2:
                        raise GeminiFora("o servidor de voz do Gemini não está respondendo nesta rodada")
                    break   # não insiste no mesmo modelo mudo
                time.sleep(8)
    raise RuntimeError("Gemini TTS falhou: " + ultimo)


def _kokoro(texto, saida_wav):
    import numpy as np, soundfile as sf
    from kokoro_onnx import Kokoro
    cache = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro")); cache.mkdir(parents=True, exist_ok=True)
    for nome, url in {"kokoro.onnx": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx",
                      "voices.bin": "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"}.items():
        if not (cache / nome).exists():
            urllib.request.urlretrieve(url, cache / nome)
    k = Kokoro(str(cache / "kokoro.onnx"), str(cache / "voices.bin"))
    partes, sr = [], 24000
    for tr in [x.strip() for x in re.split(r"(?<=[.!?…])\s+", texto) if x.strip()]:
        a, sr = k.create(tr, voice="em_alex", speed=1.0, lang="es")
        partes += [a, np.zeros(int(sr * 0.3), dtype=a.dtype)]
    sf.write(str(saida_wav), np.concatenate(partes), sr)
    return saida_wav


def falar(texto, modo, saida):
    """Gera a fala de um trecho (uma seção). Devolve (arquivo, motor)."""
    saida = Path(saida); bruto = saida.with_suffix(".raw.wav"); t = limpar(texto)
    try:
        _gemini(t, modo, bruto); motor = "gemini"
    except GeminiFora:
        raise   # serviço fora do ar: a tarefa para agora e o robô tenta de novo na próxima rodada (mesma voz)
    except Exception as e:
        print("voz Gemini falhou, espero 2 min e tento mais uma vez antes da reserva:", e)
        time.sleep(120)
        try:
            _gemini(t, modo, bruto); motor = "gemini"
        except GeminiFora:
            raise
        except Exception as e2:
            print("AVISO voz Gemini falhou, uso a reserva (Kokoro):", e2)
            _kokoro(t, bruto); motor = "kokoro"
    run(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af", "highpass=f=70,bass=g=2:f=110,acompressor=threshold=-18dB:ratio=2.5,"
         "aecho=0.8:0.5:40:0.08,loudnorm=I=-16:TP=-1.5", "-ar", "44100", "-ac", "1", saida])
    bruto.unlink(missing_ok=True)
    return saida, motor
