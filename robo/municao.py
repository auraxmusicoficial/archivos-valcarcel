"""INVESTIGADOR DE HISTÓRIAS: a "munição" do roteirista.
1) Banco de fichas: pesquisa na Wikipédia em espanhol lendas, crenças, mistérios e fenômenos de toda a América Latina e da Espanha
   e transforma cada texto em FICHAS SOLTAS (um elemento por ficha: um som, um costume, um objeto, um acontecimento, uma crença,
   um lugar, um tipo de medo). Nada de nomes reais nem de enredo pronto: são ingredientes, não histórias.
2) Baralho: cada caso novo sorteia de 3 a 4 fichas ainda não usadas, de tipos diferentes, e elas ficam marcadas como usadas.
   Quando acabam, embaralha tudo de novo (novo ciclo), sem repetir combinação que já virou história.
3) Época real: antes de escrever, pesquisa o contexto verdadeiro do lugar e da época do caso (ofícios, costumes, acontecimentos).
4) Contra cópia: no fim, confere se o caso ficou parecido demais com alguma fonte; se ficou, o caso é refeito."""
import json, random, re, time, urllib.parse, urllib.request
from pathlib import Path

EST = Path(__file__).resolve().parent.parent / "estado"
ARQ = EST / "municao.json"
UA = {"User-Agent": "LosArchivosValcarcel/1.0 (canal de ficcion; contacto: auraxmusicoficial@gmail.com)"}
CATEGORIAS = ["Leyendas de México", "Leyendas de Perú", "Leyendas de Bolivia", "Leyendas de Argentina", "Leyendas de Chile",
              "Leyendas de Colombia", "Leyendas de Guatemala", "Leyendas de Venezuela", "Leyendas de Ecuador", "Leyendas de España",
              "Leyendas de Uruguay", "Leyendas de Paraguay", "Leyendas de Honduras", "Leyendas de Costa Rica", "Leyendas de Cuba",
              "Leyendas de Puerto Rico", "Leyendas de El Salvador", "Leyendas de Panamá", "Leyendas de Nicaragua",
              "Leyendas urbanas", "Fantasmas", "Lugares supuestamente embrujados", "Criaturas legendarias", "Mitología mapuche",
              "Mitología guaraní", "Mitología andina", "Mitología mexica", "Brujería", "Supersticiones", "Fenómenos paranormales",
              "Folclore de México", "Folclore de Perú", "Folclore de Argentina", "Folclore de Chile", "Folclore de Colombia",
              "Costumbres funerarias", "Muerte en la cultura", "Misterios"]
TIPOS = ["sonido", "costumbre", "objeto", "acontecimiento", "creencia", "lugar", "presencia", "miedo"]


def _get(url):
    for t in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30))
        except Exception as e:
            print("wikipedia falhou, tento de novo:", str(e)[:80]); time.sleep(4)
    return {}


def _api(**kw):
    kw.update({"format": "json", "formatversion": "2"})
    return _get("https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode(kw))


def ler():
    try:
        return json.loads(ARQ.read_text())
    except Exception:
        return {"fichas": [], "usadas": [], "combos": [], "ciclo": 1, "fontes_lidas": []}


def salvar(m):
    ARQ.write_text(json.dumps(m, ensure_ascii=False, indent=1))


# ------------------------------------------------------------------ 1) banco de fichas
def _artigos():
    titulos = set()
    for cat in CATEGORIAS:
        r = _api(action="query", list="categorymembers", cmtitle="Categoría:" + cat, cmtype="page", cmlimit="80")
        for x in r.get("query", {}).get("categorymembers", []):
            if not re.match(r"(Anexo|Lista|Categoría|Portal):", x["title"]):
                titulos.add(x["title"])
        time.sleep(0.3)
    return sorted(titulos)


def _resumos(titulos):
    out = {}
    for i in range(0, len(titulos), 15):
        r = _api(action="query", prop="extracts", exintro="1", explaintext="1", exlimit="15", titles="|".join(titulos[i:i + 15]))
        for p in r.get("query", {}).get("pages", []):
            txt = (p.get("extract") or "").strip()
            if len(txt) > 200:
                out[p["title"]] = txt[:1500]
        time.sleep(0.3)
    return out


def construir(alvo=200):
    """Pesquisa e cria fichas até chegar em `alvo`. Pode rodar várias vezes: só completa o que falta."""
    from ia import gerar
    m = ler()
    falta = alvo - len(m["fichas"])
    if falta <= 0:
        print("banco de munição completo:", len(m["fichas"]), "fichas"); return m
    titulos = [t for t in _artigos() if t not in m["fontes_lidas"]]
    random.shuffle(titulos)
    print(f"{len(titulos)} textos novos encontrados; faltam {falta} fichas")
    resumos = _resumos(titulos[:max(40, falta // 2 + 20)])
    lote = list(resumos.items())
    n0 = len(m["fichas"])
    for i in range(0, len(lote), 5):
        if len(m["fichas"]) >= alvo:
            break
        bloco = lote[i:i + 5]
        p = ("Eres investigador de historias de terror para un canal de FICCIÓN. Lee estos textos (leyendas, creencias, misterios) y extrae "
             "INGREDIENTES SUELTOS que sirvan para inventar historias NUEVAS. Cada ficha es UN solo elemento, contado de forma general, "
             "SIN nombres propios de personas reales, SIN contar la leyenda ni su trama, SIN el nombre de la criatura o de la leyenda. "
             f"Tipos posibles: {', '.join(TIPOS)}. Ejemplos de buenas fichas: 'un sonido de campana que se oye siempre a la misma hora en un "
             "pueblo sin campana'; 'la costumbre de cubrir los espejos de la casa cuando alguien muere'; 'un niño que dibuja a una persona que "
             "nadie más ve'. De 2 a 4 fichas por texto, solo las más inquietantes y útiles. Responde SOLO JSON: "
             '{"fichas": [{"tipo": "...", "texto": "una frase en español", "region": "país o región de origen", "fuente": "título exacto del texto"}]}\n\n'
             + "\n\n".join(f"### {t}\n{x}" for t, x in bloco))
        try:
            r = json.loads(gerar(p, sistema="Eres un investigador de folclore meticuloso.", max_tokens=2500, json_saida=True))
        except Exception as e:
            print("extração falhou:", str(e)[:100]); time.sleep(5); continue
        existentes = {f["texto"].lower()[:60] for f in m["fichas"]}
        for f in r.get("fichas", []):
            txt = (f.get("texto") or "").strip()
            if 20 < len(txt) < 300 and txt.lower()[:60] not in existentes and f.get("tipo") in TIPOS and limpa(
                    {"texto": txt, "fuente": f.get("fuente", ""), "region": f.get("region", "")}):
                m["fichas"].append({"id": f"f{len(m['fichas']) + 1:04d}", "tipo": f["tipo"], "texto": txt,
                                    "region": f.get("region", ""), "fuente": f.get("fuente", "")})
                existentes.add(txt.lower()[:60])
        m["fontes_lidas"] += [t for t, _ in bloco]
        salvar(m); time.sleep(2)
    print(f"banco de munição: {len(m['fichas'])} fichas (+{len(m['fichas']) - n0})")
    return m


_COMUNS = set("leyenda leyendas mito mitos historia historias fantasma fantasmas casa pueblo ciudad iglesia noche muerte muerto muerta "
               "mujer hombre niño niña diablo bruja brujas brujo espíritu espíritus alma almas santo santa virgen señor señora don doña "
               "aparición aparecido".split())


def _nomes_da_fonte(f):
    """Palavras que identificam a fonte: o título (nomes de lenda, lugar, pessoa) e a região."""
    # na Wikipédia em espanhol só a 1ª palavra do título e os nomes próprios têm maiúscula: a 1ª palavra não conta
    titulo = re.sub(r"\s*\(.*?\)", "", f.get("fuente", "")).split()
    txt = " ".join(titulo if len(titulo) == 1 else titulo[1:]) + " " + f.get("region", "")   # título de 1 palavra = é o próprio nome
    return {w.lower() for w in re.findall(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñü]{3,}", txt) if w.lower() not in _COMUNS}


def limpa(f):
    """Ficha só passa se não tiver nome próprio, ano nem palavra do título da fonte."""
    t = f["texto"].strip()
    if re.search(r"\b1[5-9]\d\d\b|\b20[0-2]\d\b", t):
        return False
    frases = re.split(r"(?<=[.!?;:])\s+", t)
    for fr in frases:   # palavra com maiúscula que não abre a frase = nome próprio
        for w in fr.split()[1:]:
            if re.match(r"[A-ZÁÉÍÓÚÑ][a-záéíóúñü]+", w.strip("¿¡\"'(«")):
                return False
    low = t.lower()
    return not any(n in low for n in _nomes_da_fonte(f))


def vestigios(d, fichas):
    """Nomes/lugares da fonte de inspiração que vazaram para o caso (devem ser zero)."""
    texto = json.dumps(d, ensure_ascii=False).lower()
    achados = set()
    for f in fichas:
        for n in _nomes_da_fonte(f):
            if re.search(r"\b" + re.escape(n) + r"\b", texto):
                achados.add(n)
    regiao_caso = str(d.get("lugar", "")).lower()
    return sorted(a for a in achados if a not in regiao_caso)   # o país do próprio caso pode coincidir com a região da ficha


# ------------------------------------------------------------------ 2) baralho
def sortear(rnd=None, n=None):
    """Tira de 3 a 4 fichas ainda não usadas, de tipos diferentes. Novo ciclo quando acabam."""
    rnd = rnd or random.Random()
    m = ler()
    if len(m["fichas"]) < 10:
        return []
    n = n or rnd.choice([3, 3, 4])
    for _ in range(2):
        livres = [f for f in m["fichas"] if f["id"] not in m["usadas"]]
        if len(livres) < n:
            m["usadas"] = []; m["ciclo"] = m.get("ciclo", 1) + 1
            print(f"munição: todas as fichas foram usadas; embaralhando de novo (ciclo {m['ciclo']})")
            continue
        for tentativa in range(50):
            rnd.shuffle(livres)
            escolha, tipos = [], set()
            for f in livres:   # tipos diferentes; de preferência regiões diferentes também (mistura de fontes)
                if f["tipo"] not in tipos:
                    escolha.append(f); tipos.add(f["tipo"])
                if len(escolha) == n:
                    break
            combo = sorted(f["id"] for f in escolha)
            if len(escolha) == n and combo not in m["combos"] and len({f.get("fuente") for f in escolha}) == n:
                m["usadas"] += combo; m["combos"] = (m["combos"] + [combo])[-2000:]
                salvar(m)
                return escolha
    return []


# ------------------------------------------------------------------ 3) época real
def contexto(epoca, lugar):
    """Resumo de fatos REAIS do lugar e da época, para dar verdade aos detalhes (não para contar um caso real)."""
    termos = f"{lugar} {re.sub(r'[^0-9s ]', ' ', str(epoca))}".strip()
    r = _api(action="query", list="search", srsearch=termos + " historia", srlimit="5")
    titulos = [x["title"] for x in r.get("query", {}).get("search", [])][:4]
    if not titulos:
        return ""
    res = _resumos(titulos)
    return "\n".join(f"- {t}: {x[:700]}" for t, x in res.items())[:3000]


# ------------------------------------------------------------------ 4) contra cópia
def parecido_demais(d, fichas):
    """Devolve o motivo se o caso ficou parecido demais com alguma fonte; '' se está original."""
    from ia import gerar
    fontes = [f.get("fuente") for f in fichas if f.get("fuente")]
    if not fontes:
        return ""
    res = _resumos(fontes)
    if not res:
        return ""
    p = ("Compara este caso de ficción con los textos de origen. ¿El caso CUENTA DE NUEVO alguna de estas leyendas o hechos (misma trama, "
         "mismos personajes o criatura con otro nombre, mismo final)? Inspirarse en un elemento suelto está bien; recontar la historia no. "
         'Responde SOLO JSON: {"copia": true/false, "motivo": "en una frase"}\n\nCASO:\n'
         + json.dumps({k: d.get(k) for k in ("titulo", "resumen", "verdad", "giro", "pistas")}, ensure_ascii=False)[:3000]
         + "\n\nTEXTOS DE ORIGEN:\n" + "\n\n".join(f"### {t}\n{x[:900]}" for t, x in res.items()))
    try:
        r = json.loads(gerar(p, sistema="Eres un editor que vigila la originalidad.", max_tokens=300, json_saida=True))
        return r.get("motivo", "parecido demais com uma fonte") if r.get("copia") else ""
    except Exception as e:
        print("conferência de originalidade indisponível:", str(e)[:80]); return ""


if __name__ == "__main__":
    construir()
