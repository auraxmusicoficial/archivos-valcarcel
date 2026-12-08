"""Trilha original de suspense (gerada no próprio robô, sem direitos autorais): drone grave que respira, camadas dissonantes
que crescem com a intensidade da cena, pulsação de coração nos momentos de pico e "golpes" de impacto nos sustos.
Uso: gerar(saida, segundos, curva=[(ini, fim, intensidade 1..5)], golpes=[t1, t2...], semente)"""
import numpy as np
import soundfile as sf

SR = 22050


def gerar(saida, segundos, curva, golpes=(), semente=0):
    rnd = np.random.default_rng(semente)
    base = float(rnd.choice([41.2, 43.65, 46.25, 49.0, 55.0]))   # mi, fá, fá#, sol, lá graves
    n = int(segundos * SR); out = np.zeros(n, np.float32)
    # intensidade amostrada a cada 0,1 s e suavizada (as camadas entram e saem devagar)
    tt = np.arange(0, segundos + 1, 0.1)
    niv = np.full(len(tt), 1.0)
    for a, b, v in curva:
        niv[(tt >= a) & (tt < b)] = v
    k = np.ones(40) / 40; niv = np.convolve(np.pad(niv, 20, mode="edge"), k, mode="same")[20:-20]
    CH = SR * 30
    for c0 in range(0, n, CH):
        t = np.arange(c0, min(n, c0 + CH)) / SR
        I = np.interp(t, tt, niv).astype(np.float32); x = (I - 1) / 4   # 0..1
        resp = 0.75 + 0.25 * np.sin(2 * np.pi * t / 11.0)
        s = (np.sin(2 * np.pi * base * t) + 0.6 * np.sin(2 * np.pi * base * 1.003 * t + 1) + 0.35 * np.sin(2 * np.pi * base * 2 * t)) * 0.22 * resp
        s += 0.12 * np.sin(2 * np.pi * base * 1.5 * t + np.sin(2 * np.pi * t / 7)) * (0.4 + 0.6 * x)       # quinta
        s += 0.10 * np.sin(2 * np.pi * base * 2.828 * t) * x ** 1.5 * (0.6 + 0.4 * np.sin(2 * np.pi * t / 5))  # trítono (tensão)
        s += 0.07 * np.sin(2 * np.pi * base * 4.24 * t + 3 * np.sin(2 * np.pi * t * 0.3)) * x ** 2          # agudo que arrepia
        # pulsação de coração quando a intensidade passa de 4
        bpm = 62 + 40 * x; fase = (np.cumsum(bpm / 60 / SR) + c0 * 0) % 1.0
        bate = (np.exp(-fase * 30) + 0.6 * np.exp(-np.clip(fase - 0.22, 0, None) * 30) * (fase > 0.22))
        s += 0.45 * bate * np.sin(2 * np.pi * 52 * t) * np.clip((I - 3.6) / 1.2, 0, 1)
        # camadas MÉDIAS (o celular não toca grave): pad sombrio em acorde menor que respira, sobe com a intensidade
        pad = 0.0
        for mult, amp in ((4.0, 0.16), (4.76, 0.12), (6.0, 0.10), (8.0, 0.06)):     # fundamental x4, terça menor, quinta, oitava
            lfo = 0.6 + 0.4 * np.sin(2 * np.pi * t / (9 + mult) + mult)
            pad = pad + amp * lfo * (np.sin(2 * np.pi * base * mult * t) + 0.5 * np.sin(2 * np.pi * base * mult * 1.004 * t + 0.7))
        s += pad * (0.55 + 0.45 * x)
        # notas graves de "piano" espaçadas (tensão), mais frequentes quando a cena aperta
        per = 6.0 - 3.0 * x
        fase_n = (t % per) / per
        nota = base * np.where((t // per).astype(int) % 3 == 0, 7.55, 8.0)
        s += 0.22 * np.exp(-fase_n * per * 1.6) * np.sin(2 * np.pi * nota * t) * (0.5 + 0.5 * x)
        out[c0:c0 + len(t)] = s
    # ruído escuro de fundo
    ruido = rnd.standard_normal(n).astype(np.float32)
    for _ in range(3):
        ruido = np.convolve(ruido, np.ones(9) / 9, mode="same")
    out += ruido * 0.05
    med = rnd.standard_normal(n).astype(np.float32)
    med = np.convolve(med, np.ones(3) / 3, mode="same") - np.convolve(med, np.ones(25) / 25, mode="same")   # banda média
    env = 0.5 + 0.5 * np.sin(2 * np.pi * np.arange(n) / SR / 13.0)
    out += med * 0.035 * env
    # golpes de impacto (sustos)
    for g in golpes:
        i0 = int(g * SR)
        if i0 >= n - SR:
            continue
        d = np.arange(int(SR * 2.5)) / SR; e = np.exp(-d * 2.2)
        boom = (np.sin(2 * np.pi * (38 + 30 * np.exp(-d * 6)) * d) * 0.9 + rnd.standard_normal(len(d)) * 0.25 * np.exp(-d * 9)) * e
        fim = min(n, i0 + len(d)); out[i0:fim] += boom[:fim - i0] * 0.8
    out /= max(1e-6, np.abs(out).max()) / 0.8
    fade = int(SR * 3); out[:fade] *= np.linspace(0, 1, fade); out[-fade:] *= np.linspace(1, 0, fade)
    sf.write(str(saida), out, SR)
    return saida
