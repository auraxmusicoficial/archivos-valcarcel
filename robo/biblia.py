"""Bíblia Mestra SECRETA da série (verdade do Arquivo 180, temporadas, peças, limites de revelação).
Fica CRIPTOGRAFADA no repositório (que é público): a chave sai dos segredos do GitHub (GROQ_KEY), então só o robô consegue ler.
A IA nunca recebe a bíblia inteira: só a peça do caso que está escrevendo e os limites daquele momento."""
import base64, hashlib, json, os
from comum import EST


def _fernet():
    from cryptography.fernet import Fernet
    k = hashlib.sha256((os.environ["GROQ_KEY"] + "|valcarcel-biblia-2026").encode()).digest()
    return Fernet(base64.urlsafe_b64encode(k))


def ler(nome="biblia"):
    f = EST / f"{nome}.enc"
    if not f.exists():
        return None
    return json.loads(_fernet().decrypt(f.read_bytes()).decode())


def salvar(dados, nome="biblia"):
    (EST / f"{nome}.enc").write_bytes(_fernet().encrypt(json.dumps(dados, ensure_ascii=False).encode()))


def temporada_de(k):
    """k = número do caso (1, 2, 3...). Devolve (temporada, posição 1..10)."""
    return (k - 1) // 10 + 1, (k - 1) % 10 + 1
