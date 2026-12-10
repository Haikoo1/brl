"""Pecas de HTML usadas por build.py e perfis.py."""
import pathlib
import re
import unicodedata
from html import escape

import data

# pasta das imagens; build.py troca pela pasta de saida
IMG = pathlib.Path("brl/img")


# ---------------------------------------------------------------- texto
def slug(texto):
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")


def juntar(blocos, recuo=""):
    return "\n".join(recuo + b for b in blocos)


# ---------------------------------------------------------------- tracados
def tem_arquivo_mapa(local):
    return (IMG / "pistas" / (slug(local) + ".svg")).is_file()


def desenho_pista(local):
    nome = slug(local) + ".svg"
    caixa = re.search(r'viewBox="([^"]+)"', (IMG / "pistas" / nome).read_text(encoding="utf-8")).group(1)
    largura, altura = (round(float(v)) for v in caixa.split()[2:])
    return '<img src="img/pistas/{}" alt="" width="{}" height="{}" loading="lazy" decoding="async">'.format(nome, largura, altura)


# ---------------------------------------------------------------- blocos
def faixa(conteudo, ident="", tema=""):
    classes = "faixa"
    if tema:
        classes += " tema-" + tema
    atributo_id = ' id="{}"'.format(ident) if ident else ""
    return f"""<section class="{classes}"{atributo_id}>
  <div class="container">
{conteudo}
  </div>
</section>"""


def cabeca(texto_titulo, texto="", link=""):
    """Titulo da secao a esquerda; apoio (texto ou link) a direita."""
    apoio = "<p>{}</p>".format(texto) if texto else link
    return f"""    <div class="faixa-cabeca">
      <h2>{texto_titulo}</h2>{apoio}
    </div>"""


# ---------------------------------------------------------------- pilotos e equipes
def nome_da_equipe(chave):
    """Nome mais recente da equipe."""
    if chave in data.EQUIPES:
        return data.EQUIPES[chave][0]
    if chave in data.S2_EQUIPES_INFO:
        return data.S2_EQUIPES_INFO[chave][0]
    return data.S1_EQUIPES_NOME[chave]


def montadora(chave):
    """So a temporada 3 liga equipe a montadora."""
    return data.EQUIPES[chave][2] if chave in data.EQUIPES else ""


def url_equipe(chave):
    return "equipe/{}.html".format(chave)


def url_piloto(nome):
    return "piloto/{}.html".format(slug(nome))


def link_equipe(chave, texto=""):
    return '<a href="{}">{}</a>'.format(url_equipe(chave), escape(texto or nome_da_equipe(chave)))


def link_piloto(nome):
    return '<a href="{}">{}</a>'.format(url_piloto(nome), escape(nome))


def sigla_equipe(chave):
    """A sigla que o nome ja traz; sem ela, as iniciais."""
    nome = nome_da_equipe(chave)
    entre_parenteses = re.search(r"\(([A-Z]{2,4})\)", nome)
    if entre_parenteses:
        return entre_parenteses.group(1)
    palavras = nome.replace("-", " ").split()
    primeira = palavras[0]
    if primeira.isdigit() or (primeira.isupper() and 2 <= len(primeira) <= 4):
        return primeira
    return "".join(p[0] for p in palavras[:3]).upper()


def sigla_piloto(nome):
    palavras = nome.split()
    if len(palavras) == 1:
        return nome[:2].upper()
    return (palavras[0][0] + palavras[-1][0]).upper()


def tom_da_equipe(chave):
    """Sufixo de classe: ouro para a campea atual, cor da montadora para as demais."""
    if chave == data.S3_EQUIPES[0][0]:
        return "lider"
    return montadora(chave).lower()


def brasao(chave, grande=False):
    classes = ["brasao"]
    if tom_da_equipe(chave):
        classes.append("brasao--" + tom_da_equipe(chave))
    if grande:
        classes.append("brasao--g")
    return '<span class="{}" aria-hidden="true">{}</span>'.format(" ".join(classes), escape(sigla_equipe(chave)))


# ---------------------------------------------------------------- etapas do campeao
def etapas_campeao():
    """As 13 etapas da temporada 3 com a chegada do campeao, em ordem."""
    chegadas = data.S3_CHEGADAS_CAMPEAO
    pior = max(c for c in chegadas if c)
    itens = []
    for local, chegada in zip(data.S3_CALENDARIO, chegadas):
        if chegada is None:
            tipo, rotulo, falado, altura = "dns", "DNS", "não largou", 0
        else:
            tipo = "vitoria" if chegada == 1 else "podio" if chegada <= 3 else "demais"
            rotulo = "P{}".format(chegada)
            falado = "vitória" if chegada == 1 else "pódio" if chegada <= 3 else ""
            altura = 100 * (pior + 1 - chegada) / pior  # quanto melhor a posicao, maior a coluna
        mapa = ('<span class="e-mapa" aria-hidden="true">{}</span>'.format(desenho_pista(local))
                if tem_arquivo_mapa(local) else "<span></span>")
        extra = ' <span class="oculto">, {}</span>'.format(falado) if falado else ""
        itens.append(
            '<li class="r-{}" style="--h:{:.1f}%" title="{}: {}"><span><b class="e-pos">{}</b>{}</span> '
            '<span class="e-coluna" aria-hidden="true"><i></i></span> {}<span class="e-nome">{}</span></li>'.format(
                tipo, altura, escape(local), rotulo, rotulo, extra, mapa, escape(local)))
    return juntar(itens, "        ")


def telemetria_campeao(titulo):
    return f"""<div class="telemetria">
      <div class="telemetria-topo">
        <h3>{titulo}</h3>
        <ul class="legenda" aria-hidden="true">
          <li class="r-vitoria"><i></i>Vitória</li>
          <li class="r-podio"><i></i>Pódio</li>
          <li class="r-demais"><i></i>Demais posições</li>
          <li class="r-dns"><i></i>DNS: não largou</li>
        </ul>
      </div>
      <ol class="etapas" tabindex="0" aria-label="Chegada em cada etapa">
{etapas_campeao()}
      </ol>
    </div>"""
