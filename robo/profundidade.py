"""Efeito 3D com profundidade (29/11/2026): transforma cada imagem num clipe que parece filmado.
1. Depth Anything V2 Small (ONNX, roda na CPU do GitHub) estima o que está perto e o que está longe;
2. a "câmera" se move devagar (aproxima, desliza, sobe) e as camadas da frente se mexem mais que o fundo (paralaxe);
3. por cima: raios de luz que respiram, poeira dourada flutuando e brilho suave (estrelas piscando à noite).
Tudo grátis, sem GPU. Uso: clipe(imagem, saida, segundos, periodo, semente)"""
import math, os, subprocess, urllib.request
from pathlib import Path
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
MODELO_URL = "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx"
MODELO = Path(os.environ.get("DEPTH_MODELO", Path.home() / ".cache" / "depth-anything-v2-small.onnx"))
_sessao = None


def sessao():
    global _sessao
    if _sessao is None:
        import onnxruntime as ort
        if not MODELO.exists():
            MODELO.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(MODELO_URL, MODELO)
        _sessao = ort.InferenceSession(str(MODELO), providers=["CPUExecutionProvider"])
    return _sessao


def mapa_profundidade(img):
    """0 = longe, 1 = perto (suavizado para não rasgar as bordas)."""
    s = sessao()
    x = cv2.resize(cv2.cvtColor(img, cv2.COLOR_BGR2RGB), (518, 518)).astype(np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    d = s.run(None, {s.get_inputs()[0].name: x})[0][0]
    d = cv2.resize(d, (img.shape[1], img.shape[0]))
    d = (d - d.min()) / (d.max() - d.min() + 1e-6)
    d = cv2.GaussianBlur(d, (0, 0), 9)
    return d.astype(np.float32)


def preparar(caminho, W=W, H=H):
    img = cv2.imread(str(caminho))
    esc = max(W * 1.08 / img.shape[1], H * 1.08 / img.shape[0])   # margem pequena para a câmera andar (não corta cabeças)
    img = cv2.resize(img, (int(img.shape[1] * esc), int(img.shape[0] * esc)), interpolation=cv2.INTER_LANCZOS4)
    return img


def foco(img):
    """Onde estão os rostos (centro x, y e topo da cabeça). Sem rosto: um pouco acima do centro, onde costumam ficar as cabeças."""
    ih, iw = img.shape[:2]
    try:
        cinza = cv2.equalizeHist(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
        achados = []
        import os
        for nome in ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml"):
            arq = os.path.join(getattr(getattr(cv2, "data", None), "haarcascades", ""), nome)
            if not os.path.exists(arq):
                continue   # esta versão do OpenCV veio sem o detector: segue com o enquadramento puxado para cima
            c = cv2.CascadeClassifier(arq)
            for (x, y, w, h) in c.detectMultiScale(cinza, 1.1, 6, minSize=(int(ih * 0.06), int(ih * 0.06))):
                achados.append((x, y, w, h))
        if achados:
            x0 = min(a[0] for a in achados); x1 = max(a[0] + a[2] for a in achados)
            y0 = min(a[1] for a in achados); y1 = max(a[1] + a[3] for a in achados)
            topo = max(0, y0 - (y1 - y0) * 0.6)   # cabelo/chapéu acima do rosto
            return (x0 + x1) / 2, (topo + y1) / 2 + (y1 - y0) * 0.4, topo
    except Exception:
        pass
    return iw / 2, None, None


def particulas(rnd, n, w, h):
    return {"x": rnd.uniform(0, w, n), "y": rnd.uniform(0, h, n), "r": rnd.uniform(1.2, 4.0, n),
            "vx": rnd.uniform(-6, 6, n), "vy": rnd.uniform(-22, -6, n), "f": rnd.uniform(0, 6.28, n)}


def clipe(caminho, saida, segundos, periodo="manha", semente=0, W=W, H=H):
    rnd = np.random.default_rng(semente)
    img = preparar(caminho, W, H); ih, iw = img.shape[:2]
    prof = mapa_profundidade(img)
    # movimento da câmera: escolhe um dos 4 estilos (varia entre as cenas)
    estilo = semente % 4
    n = int(segundos * FPS)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = W / 2, H / 2
    # luz: raios diagonais vindos do alto
    ang = math.radians(rnd.uniform(-25, 25))
    proj = (xx - W * rnd.uniform(0.2, 0.8)) * math.cos(ang) + yy * math.sin(ang)
    raios_base = (0.5 + 0.5 * np.sin(proj / rnd.uniform(38, 70))) ** 6
    queda = np.clip(1.2 - yy / (H * 0.85), 0, 1) ** 1.5
    cor_luz = np.array({"manha": (120, 200, 255), "tarde": (110, 210, 255), "noite": (255, 220, 170), "terror": (235, 205, 180)}[periodo], np.float32)
    p = particulas(rnd, 12, W, H)   # pouca poeira: visual realista
    estrelas = None
    if False:   # sem estrelas desenhadas (fotos realistas, muitas vezes dentro de casa)
        estrelas = (rnd.uniform(0, W, 90), rnd.uniform(0, H * 0.45, 90), rnd.uniform(0, 6.28, 90))
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(saida)],
                            stdin=subprocess.PIPE)
    fx, fy, topo = foco(img)
    ox0 = min(max(fx - W / 2, 0), iw - W)
    # sem rosto detectado: o corte sai mais de baixo (chão/pernas) e quase nada de cima, onde ficam as cabeças
    oy0 = (ih - H) * 0.25 if fy is None else min(max(fy - H / 2, 0), ih - H)
    if topo is not None:   # garante espaço acima da cabeça mesmo no zoom máximo
        oy0 = min(oy0, max(0, topo - H * 0.08))
    mx_x = min(35, ox0, iw - W - ox0); mx_y = min(30, oy0, ih - H - oy0)   # o deslize nunca passa da borda
    for k in range(n):
        t = k / max(1, n - 1); e = 0.5 - 0.5 * math.cos(math.pi * t)   # suave no começo e no fim
        if estilo == 0:   # aproxima
            zoom, dx, dy = 1.0 + 0.06 * e, 0, 0
        elif estilo == 1:  # afasta
            zoom, dx, dy = 1.06 - 0.06 * e, 0, 0
        elif estilo == 2:  # desliza para o lado
            zoom, dx, dy = 1.03, (e - 0.5) * 2 * mx_x, 0
        else:              # sobe devagar
            zoom, dx, dy = 1.02 + 0.03 * e, 0, (0.5 - e) * 2 * mx_y
        par = 18.0   # força da paralaxe: o que está perto anda mais
        ox = min(max(ox0 + dx, 0), iw - W); oy = min(max(oy0 + dy, 0), ih - H)
        if k == 0:   # tudo o que não muda entre os quadros é calculado uma vez só (mesmo visual, bem mais rápido)
            d = cv2.resize(prof, (iw, ih))[int(oy):int(oy) + H, int(ox):int(ox) + W]
            h2, w2 = H // 2, W // 2   # o mapa de movimento é suave: calcula em meia resolução e amplia
            d2 = cv2.resize(d, (w2, h2), interpolation=cv2.INTER_AREA)
            xx2 = cv2.resize(xx, (w2, h2), interpolation=cv2.INTER_AREA) - cx
            yy2 = cv2.resize(yy, (w2, h2), interpolation=cv2.INTER_AREA) - cy
            vin = ((1 - 0.55 * np.clip(((xx - cx) / (W * 0.62)) ** 2 + ((yy - cy) / (H * 0.62)) ** 2, 0, 1))[..., None]
                   if periodo == "terror" else np.ones((H, W, 1), np.float32)).astype(np.float32)
            luz_v = ((raios_base * queda * 0.05)[..., None] * cor_luz[None, None, :] / 255.0 * 255 * 0.9 * vin).astype(np.float32)
            cor_p = np.array((200, 200, 200) if periodo == "terror" else (150, 215, 255), np.float32) * (0.22 if periodo == "terror" else 0.30)
        den = 1.0 / (zoom + 0.06 * d2 * e)
        mx = cv2.resize(cx + xx2 * den + ox - (dx * 0.6) * d2 + par * d2 * (e - 0.5) * (1 if estilo != 3 else 0.3), (W, H))
        my = cv2.resize(cy + yy2 * den + oy - (dy * 0.6) * d2, (W, H))
        quadro = cv2.remap(img, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        quadro *= vin
        # raios de luz que respiram
        resp = 0.55 + 0.45 * math.sin(2 * math.pi * (k / FPS) / 7.0 + semente)
        quadro += luz_v * resp
        # poeira: desenhada em 1/4 do tamanho, desfocada e ampliada
        tt = k / FPS
        camada = np.zeros((H // 4, W // 4), np.float32)
        px = (p["x"] + p["vx"] * tt + 18 * np.sin(p["f"] + tt * 0.7)) % W
        py = (p["y"] + p["vy"] * tt) % H
        for x, y, r, f in zip(px, py, p["r"], p["f"]):
            cv2.circle(camada, (int(x / 4), int(y / 4)), max(1, int(r / 4 + 0.5)), 0.55 + 0.45 * math.sin(f + tt * 2.2), -1, cv2.LINE_AA)
        if estrelas is not None:
            for x, y, f in zip(*estrelas):
                camada[min(int(y / 4), H // 4 - 1), min(int(x / 4), W // 4 - 1)] = 0.5 + 0.5 * math.sin(f + tt * 3.0)
        camada = cv2.resize(cv2.GaussianBlur(camada, (0, 0), 0.6), (W, H), interpolation=cv2.INTER_LINEAR)
        quadro += camada[..., None] * cor_p * vin
        if periodo == "terror":   # leve tremulação de luz (vela/lâmpada)
            quadro *= 1.0 - 0.04 * max(0.0, math.sin(tt * 9.1 + semente) * math.sin(tt * 3.7))
        proc.stdin.write(np.clip(quadro, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    return saida
