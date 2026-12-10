#!/usr/bin/env python3
"""Gera o site da BRL: 6 paginas e um perfil por piloto e por equipe.
Uso: py gen/build.py brl

As imagens vem de <pasta_saida>/img. Logo ausente vira o nome em texto; tracado de
pista ausente deixa o espaco vazio; sem carro-s4.webp, a contagem sai sem a foto.
"""
import datetime
import json
import math
import pathlib
import re
import sys
from html import escape

import charts
import comum
import data
import perfis
from comum import (brasao, cabeca, desenho_pista, faixa, juntar, link_equipe, link_piloto, montadora,
                   slug, telemetria_campeao, tem_arquivo_mapa, url_piloto)
from icons import icone
from logos import marca as logo

MENU_ESQ = [("pilotos.html", "Pilotos"), ("campeonato.html", "Campeonato"), ("downloads.html", "Downloads")]
MENU_DIR = [("sobre.html", "Sobre"), ("contato.html", "Contato")]
MENU_RODAPE = [("index.html", "Início")] + MENU_ESQ + MENU_DIR

IMG = pathlib.Path("brl/img")

# ordem das paginas: a paginacao no fim de cada uma segue esta volta
VOLTA = [
    ("index.html", "Início", "A liga e a temporada 4"),
    ("pilotos.html", "Pilotos", "Equipes e line-ups"),
    ("campeonato.html", "Campeonato", "Calendários, pódios e regras"),
    ("downloads.html", "Downloads", "Arquivos da temporada 4"),
    ("sobre.html", "Sobre", "A história da BRL"),
    ("contato.html", "Contato", "Como entrar na liga"),
]
MARCA_ABA = '<span class="aba-marca" aria-hidden="true"></span>'

# tracado que identifica cada pagina na chamada "proxima"
PISTA_DA_PAGINA = {
    "index.html": "Okayama", "pilotos.html": "Laguna Seca", "campeonato.html": "Suzuka",
    "downloads.html": "Fuji", "sobre.html": "Kyalami", "contato.html": "Donington Park",
}

EQUIPE_CAMPEA, PONTOS_EQUIPE_CAMPEA = data.S3_EQUIPES[0]
VICE_EQUIPE, PONTOS_VICE_EQUIPE = data.S3_EQUIPES[1]
CAMPEAO, EQUIPE_DO_CAMPEAO, PONTOS_CAMPEAO = data.S3_PILOTOS[0]
VICE, _, PONTOS_VICE = data.S3_PILOTOS[1]
MONTADORA_CAMPEA, PONTOS_MONTADORA, _ = data.S3_MONTADORAS[0]
VICE_MONTADORA, PONTOS_VICE_MONTADORA, _ = data.S3_MONTADORAS[1]
CAMPEAO_S2 = data.S2_PILOTOS[0][0]
EQUIPE_CAMPEA_S2 = data.S2_EQUIPES[0][0]
EQUIPE_CAMPEA_S1 = data.S1_EQUIPES[0][0]
MONTADORA_CAMPEA_S1 = data.S1_MONTADORAS[0][0]
POSICAO_S1 = {nome: n for n, (nome, _) in enumerate(data.S1_PILOTOS, 1)}
CORRIDAS_S1 = sum(len(corridas) for corridas in data.S1_CALENDARIO.values())
FINAL_S1 = data.S1_CALENDARIO["champ4"][-1][1]

# ---------------------------------------------------------------- imagens opcionais
def marcas(*pares):
    """pares: (chave, nome)."""
    itens = "".join("<li>{}</li>".format(logo(c, n)) for c, n in pares)
    return '<ul class="marcas">{}</ul>'.format(itens)


def ler_creditos():
    arquivo = IMG / "creditos.json"
    if not arquivo.is_file():
        return []
    return json.loads(arquivo.read_text(encoding="utf-8-sig"))


def link_fonte(fonte, rotulo):
    if fonte.startswith(("https://", "http://")):
        return '<a href="{}">{}</a>'.format(escape(fonte), rotulo)
    return "{} ({})".format(rotulo, escape(fonte)) if fonte else rotulo


# ---------------------------------------------------------------- blocos comuns
def nome_equipe(chave):
    return escape(data.EQUIPES[chave][0])


def nome_equipe_s2(chave):
    return escape(data.S2_EQUIPES_INFO[chave][0])


def nome_equipe_s1(chave):
    return escape(data.S1_EQUIPES_NOME[chave])


def titulo(nivel, texto, nome_icone):
    """Titulo com icone: so onde o icone ajuda a achar o bloco."""
    return f'<h{nivel} class="titulo-icone">{icone(nome_icone)} {texto}</h{nivel}>'


def manchete(editoria, texto):
    """Titulo de materia: a editoria diz de qual temporada ou assunto e a noticia."""
    return '<span class="editoria">{}</span> {}'.format(editoria, texto)


def tracado_cabecalho(pista, legenda):
    if not tem_arquivo_mapa(pista):
        return ""
    return ('\n    <figure class="cabecalho-tracado">{}'
            '<figcaption><b>{}</b> {}</figcaption></figure>').format(
                desenho_pista(pista), escape(pista), escape(legenda))


def cabecalho_pagina(texto_titulo, texto, pista="", legenda=""):
    desenho = tracado_cabecalho(pista, legenda) if pista else ""
    classes = "cabecalho-pagina escuro" + (" cabecalho-pagina--pista" if desenho else "")
    return f"""<section class="{classes}">
  <div class="container">
    <h1>{texto_titulo}</h1>
    <p>{texto}</p>{desenho}
  </div>
</section>"""


def subnav(temporadas, regulamento=False):
    itens = ['<li class="tema-s{0}"><a href="#temporada-{0}">Temporada {0}</a></li>'.format(n)
             for n in temporadas]
    if regulamento:
        # logo depois da temporada atual, que e a dona das regras
        itens.insert(1, '<li class="tema-s{}"><a href="#regulamento">Regulamento</a></li>'.format(temporadas[0]))
    return f"""<div class="container">
  <nav class="subnav" aria-label="Temporadas">
    <ul>
{juntar(itens, "      ")}
    </ul>
  </nav>
</div>"""


def link_seta(href, texto):
    return f'<a class="link-seta" href="{href}">{texto} {icone("seta")}</a>'


def recolhivel(resumo, nome_icone, conteudo):
    return f"""<details class="recolhivel">
      <summary>{icone(nome_icone)} {resumo}</summary>
      {conteudo}
    </details>"""


def chamada(texto_titulo, texto, links):
    """Bloco final antes do rodape. links: [(href, rotulo)], o primeiro e o principal."""
    botoes = ['<a href="{}" class="{}">{}</a>'.format(h, "botao" if i == 0 else "botao secundario", r)
              for i, (h, r) in enumerate(links)]
    return f"""<section class="chamada tema-s4">
  <div class="container">
    <h2>{texto_titulo}</h2>
    <p>{texto}</p>
    <div class="acoes">
{juntar(botoes, "      ")}
    </div>
  </div>
</section>"""


def lista_menu(itens, atual, lado):
    linhas = ['<li><a href="{}"{}>{}{}</a></li>'.format(
        h, ' aria-current="page"' if h == atual else "", r, MARCA_ABA if h == atual else "")
        for h, r in itens]
    return '<ul class="menu menu--{}">\n{}\n      </ul>'.format(lado, juntar(linhas, "        "))


def paginacao(fname):
    posicao = [arquivo for arquivo, _, _ in VOLTA].index(fname)
    anterior = VOLTA[posicao - 1]
    proxima = VOLTA[(posicao + 1) % len(VOLTA)]
    pista = PISTA_DA_PAGINA[proxima[0]]
    mapa = ('<span class="pag-pista" aria-hidden="true">{}</span>'.format(desenho_pista(pista))
            if tem_arquivo_mapa(pista) else "")
    return f"""<nav class="paginacao" aria-label="Página anterior e próxima">
  <div class="container">
    <a class="paginacao-anterior" href="{anterior[0]}" rel="prev"><span class="pag-texto"><span class="pag-rotulo">Voltar para</span> <strong>{anterior[1]}</strong></span></a>
    <a class="paginacao-proxima" href="{proxima[0]}" rel="next">
      <span class="pag-texto"><span class="pag-rotulo">Próxima página</span> <strong>{proxima[1]}</strong> <em>{proxima[2]}</em></span>
      {mapa}
      <span class="pag-setas" aria-hidden="true"><i></i><i></i><i></i></span>
    </a>
  </div>
</nav>"""


VAZIOS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
BRUTOS = {"script", "style", "pre", "textarea"}
LARGURA = 110
TOKEN = re.compile(r"<!--.*?-->|<(?:[^>\"']|\"[^\"]*\"|'[^']*')*>|[^<]+", re.S)


def indentar(html):
    """Uma linha por trecho separado por espaco, recuado pela profundidade da tag.
    So troca espacos por quebra de linha: o navegador mostra a pagina igual."""
    linhas, atual, nivel, bruto = [], "", 0, None
    inicio = 0

    def quebrar():
        nonlocal atual
        if atual:
            linhas.append("  " * inicio + atual)
            atual = ""

    for token in TOKEN.findall(html):
        if bruto:
            atual += token
            if re.match(r"</{}\b".format(bruto), token, re.I):
                bruto = None
                nivel -= 1
            continue
        if not token.startswith("<"):
            if token[0].isspace():
                quebrar()
            palavras = token.split()
            for palavra in palavras:
                if not atual:
                    inicio = nivel
                elif atual.endswith(">"):
                    atual += palavra
                    continue
                elif len(atual) + len(palavra) > LARGURA - 2 * inicio:
                    quebrar()
                    inicio = nivel
                else:
                    atual += " "
                atual += palavra
            if token[-1].isspace():
                quebrar()
            continue
        nome = re.match(r"</?([a-zA-Z0-9-]+)", token)
        fecha = token.startswith("</")
        if fecha:
            nivel = max(nivel - 1, 0)
        if not atual:
            inicio = nivel
        atual += token
        if nome and not fecha and not token.endswith("/>") and not token.startswith("<!"):
            etiqueta = nome.group(1).lower()
            if etiqueta not in VAZIOS:
                nivel += 1
                if etiqueta in BRUTOS:
                    bruto = etiqueta
    quebrar()
    return "\n".join(linhas) + "\n"


def page(fname, title, descricao, body, navegacao=None):
    """fname com pasta (piloto/x.html) ganha "../" nos caminhos e marca Pilotos no menu."""
    pasta = "/" in fname
    atual = "pilotos.html" if pasta else fname
    html = moldura(atual, title, descricao, body, paginacao(fname) if navegacao is None else navegacao)
    if pasta:
        html = re.sub(r'\b(href|src)="(?!https?:|mailto:|#)', r'\1="../', html)
    return indentar(html)


def moldura(fname, title, descricao, body, navegacao):
    logo_atual = ' aria-current="page"' if fname == "index.html" else ""
    rodape = juntar(['<li><a href="{}">{}</a></li>'.format(h, r) for h, r in MENU_RODAPE], "      ")
    return f"""<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(descricao)}">
  <title>{title} | BRL</title>
  <link rel="icon" href="img/favicon.svg" type="image/svg+xml">
  <meta name="color-scheme" content="light dark">
  <meta name="theme-color" content="#07080B">
  <link rel="preload" href="fonts/barlow-condensed-latin-800-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="fonts/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="css/normalize.css">
  <link rel="stylesheet" href="css/charts.css">
  <link rel="stylesheet" href="css/brl.css">
  <script src="js/main.js" defer></script>
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header class="topo escuro">
  <div class="container barra">
    <a class="logo" href="index.html" aria-label="BRL, página inicial"{logo_atual}><img src="img/brl-logo.png" alt="BRL" width="4101" height="841"></a>
    <button type="button" class="nav-botao" popovertarget="menu-principal">Menu <i aria-hidden="true"></i></button>
    <nav class="nav" id="menu-principal" aria-label="Navegação principal" popover>
      {lista_menu(MENU_ESQ, fname, "esq")}
      {lista_menu(MENU_DIR, fname, "dir")}
    </nav>
  </div>
</header>
<main id="conteudo" tabindex="-1">
{body}
</main>
{navegacao}
<footer class="rodape escuro">
  <div class="container rodape-grade">
    <p class="rodape-marca"><img src="img/brl-logo.png" alt="BRL" width="4101" height="841"><span>Liga de automobilismo virtual em servidor online, só com pilotos humanos.</span></p>
    <ul class="rodape-links">
{rodape}
    </ul>
    <div class="rodape-nota">
      <p>Trabalho de Conclusão de Curso do Técnico em Informática para Internet, CEPEF, Campo Grande - MS, 2026.</p>
      <p>Marcas e logotipos pertencem aos seus donos. A BRL não é afiliada a eles.</p>
    </div>
  </div>
</footer>
</body>
</html>
"""


# ---------------------------------------------------------------- calendarios
def calendario(etapas, compacto=False, inicio=1, trilho=False):
    """etapas: dicts com 'etapa', 'pista' e, se houver, 'layout' e 'corrida'."""
    itens = []
    for item in etapas:
        partes = ['<span class="cal-etapa">{}</span>'.format(escape(item["etapa"]))]
        if item.get("corrida"):
            partes.append('<span class="cal-corrida">{}</span>'.format(escape(item["corrida"])))
        partes.append('<span class="cal-pista">{}</span>'.format(escape(item["pista"])))
        if item.get("layout"):
            partes.append('<span class="cal-layout">{}</span>'.format(escape(item["layout"])))
        if tem_arquivo_mapa(item["pista"]):
            partes.append('<span class="cal-mapa" aria-hidden="true">{}</span>'.format(desenho_pista(item["pista"])))
        itens.append("<li>{}</li>".format(" ".join(partes)))
    classes = "calendario calendario--compacto calendario--mapas" if compacto else "calendario calendario--mapas"
    atributo_inicio = ' start="{}"'.format(inicio) if inicio != 1 else ""
    if trilho:
        classes += " calendario--trilho"
        atributo_inicio += ' tabindex="0" aria-label="Etapas em ordem"'
    return f"""<ol class="{classes}"{atributo_inicio}>
{juntar(itens, "      ")}
    </ol>"""


def numerar(pistas):
    return [{"etapa": str(n), "pista": pista} for n, pista in enumerate(pistas, 1)]


def calendario_s4():
    return calendario([{"etapa": c, "pista": p, "layout": l} for c, p, l in data.S4_CALENDARIO])


def calendario_s1():
    fases = [("regular", "Fase regular"), ("playoffs", "Playoffs"), ("champ4", "Final do Champ 4")]
    blocos = []
    numero = 1
    for chave, rotulo in fases:
        etapas = []
        inicio = numero
        for corrida, local in data.S1_CALENDARIO[chave]:
            etapas.append({"etapa": str(numero), "corrida": corrida, "pista": local})
            numero += 1
        blocos.append('<h4 class="cal-fase">{}</h4>\n    {}'.format(
            rotulo, calendario(etapas, compacto=True, inicio=inicio)))
    return "\n    ".join(blocos)


# ---------------------------------------------------------------- inicio
def hero_inicio():
    _, pista, layout = data.S4_CALENDARIO[0]
    etapas = len(data.S4_CALENDARIO)
    ultima = data.S4_CALENDARIO[-1][1]
    mapa = desenho_pista(pista).replace(' loading="lazy"', "") if tem_arquivo_mapa(pista) else ""
    return f"""<section class="hero escuro">
  <div class="hero-midia"><img class="hero-foto" src="img/hero.jpg" srcset="img/hero-900.jpg 900w, img/hero.jpg 1600w" sizes="100vw" width="1600" height="1067" fetchpriority="high" decoding="async" alt="Foto de uma pista de corrida"></div>
  <div class="container hero-grade">
    <div class="hero-texto">
      <h1>Temporada 4 leva a BRL ao {escape(data.S4_SIMULADOR)}</h1>
      <p>Com o {escape(data.S4_CARRO)}, a liga de automobilismo virtual terá {etapas} etapas, com abertura em {escape(pista)} e encerramento em {escape(ultima)}.</p>
      <div class="acoes">
        <a href="campeonato.html#temporada-4" class="botao">Ver a temporada 4</a>
        <a href="contato.html" class="botao secundario">Como entrar na liga</a>
      </div>
      <dl class="hero-fatos">
        <div><dt>etapas na temporada 4</dt><dd data-contar>{etapas}</dd></div>
        <div><dt>temporadas já disputadas</dt><dd data-contar>3</dd></div>
        <div><dt>pilotos humanos no grid</dt><dd>100%</dd></div>
      </dl>
    </div>
    <aside class="largada" aria-labelledby="largada-titulo">
      <div class="largada-topo">
        <h2 id="largada-titulo">Próxima largada</h2>
        <span class="luzes" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></span>
      </div>
      <div class="largada-pista">
        <p>{escape(pista)}<span>Abre o calendário, traçado {escape(layout)}</span></p>
        {mapa}
      </div>
{bloco_largada()}
      <p class="largada-link">{link_seta("#calendario", "Ver o calendário")}</p>
    </aside>
  </div>
</section>"""


def ticker_s4():
    """Faixa com as etapas da temporada 4. A segunda lista so existe para o efeito de repeticao."""
    itens = juntar(['<li><b>{}</b> <span>{}</span></li>'.format(escape(c), escape(p))
                    for c, p, _ in data.S4_CALENDARIO], "      ")
    return f"""<div class="ticker escuro">
  <p class="ticker-titulo">Temporada 4</p>
  <div class="ticker-pista" tabindex="0" role="region" aria-label="Etapas da temporada 4">
    <ul class="ticker-lista">
{itens}
    </ul>
    <ul class="ticker-lista" aria-hidden="true">
{itens}
    </ul>
  </div>
</div>"""


CONTADOR = (("d", "dias"), ("h", "horas"), ("m", "minutos"), ("s", "segundos"))


def data_largada():
    return datetime.datetime.fromisoformat(data.S4_LARGADA) if data.S4_LARGADA else None


def bloco_largada():
    momento = data_largada()
    if not momento:
        return '      <p class="cd-aviso">Largada: <strong>data a anunciar</strong></p>'
    quando = momento.strftime("%d/%m/%Y") + " às " + (momento.strftime("%Hh%M") if momento.minute else momento.strftime("%Hh"))
    blocos = ['<li><span class="cd-num cd-{}">--</span> <span class="cd-rotulo">{}</span></li>'.format(chave, rotulo)
              for chave, rotulo in CONTADOR]
    # sem JavaScript, a lista fica escondida e a data escrita responde
    return """      <p class="cd-data">Largada em <time datetime="{0}">{1}</time>.</p>
      <p class="oculto cd-resumo"></p>
      <ul class="cd" aria-hidden="true" data-alvo="{0}" hidden>
{2}
      </ul>""".format(escape(data.S4_LARGADA), quando, juntar(blocos, "        "))


# ---------- noticias: cada nota resume um fato que ja esta em data.py
def nota(tipo, arte, titulo_nota, href, texto, classe=""):
    classes = "nota" + (" " + classe if classe else "")
    return f"""      <article class="{classes}">
        <span class="nota-tipo">{tipo}</span>
        {arte}
        <h3><a href="{href}">{titulo_nota}</a></h3>
        <p>{texto}</p>
      </article>"""


def secao_noticias():
    momento = data_largada()
    etapas = len(data.S4_CALENDARIO)
    carro = ""
    if (IMG / "carro-s4.webp").is_file():
        carro = '<img src="img/carro-s4.webp" width="2000" height="667" loading="lazy" decoding="async" alt="Carro de fórmula branco, visto de lado">'
    notas = [
        nota("Temporada 4", carro, "{} assume o grid".format(escape(data.S4_CARRO)), "campeonato.html#temporada-4",
             "Novo simulador, novo carro e {} etapas pela frente no {}.".format(etapas, escape(data.S4_SIMULADOR)), "nota--capa"),
        nota("Temporada 3", '<span class="nota-arte" aria-hidden="true">{}</span>'.format(PONTOS_CAMPEAO),
             "{} fatura a {}".format(escape(CAMPEAO), escape(data.S3_NOME)), "campeonato.html#temporada-3",
             "{} pontos à frente do vice, {}.".format(PONTOS_CAMPEAO - PONTOS_VICE, escape(VICE)), "nota--ouro"),
        nota("Regulamento", '<span class="nota-arte" aria-hidden="true">30 s</span>',
             "Overtake liberado a partir da volta 2", "campeonato.html#regulamento",
             "Na corrida, 30 s por volta, sem acumular, a até 1 s do carro da frente."),
        nota("Calendário", '<span class="nota-arte" aria-hidden="true">{}</span>'.format(momento.strftime("%d/%m") if momento else etapas),
             "{} recebe a abertura".format(escape(data.S4_CALENDARIO[0][1])), "#calendario",
             "O calendário passa por {} e termina em {}.".format(escape(data.S4_CALENDARIO[1][1]), escape(data.S4_CALENDARIO[-1][1]))),
        nota("Downloads", '<span class="nota-arte" aria-hidden="true">{}</span>'.format(icone("download")),
             "Mods e trackpack chegam em breve", "downloads.html",
             "A página vai reunir regulamento, mods, trackpack, templates e skinpacks."),
    ]
    return faixa(f"""{cabeca("Últimas da liga", link=link_seta("campeonato.html", "Todo o campeonato"))}
    <div class="mural">
{juntar(notas)}
    </div>""", "noticias")


# ---------- resultados da temporada 3
def torre_linha(posicao, tom, nome_html, detalhe, pontos, lider):
    diferenca = "líder" if posicao == 1 else "-{}".format(lider - pontos)
    classe = ' class="t-{}"'.format(tom) if tom else ""
    return ('<li{}><span class="torre-pos">{}</span><span class="torre-cor" aria-hidden="true"></span>'
            '<span class="torre-nome">{} <small>{}</small></span><span class="torre-dif">{}</span>'
            '<span class="torre-pts">{}<span class="oculto"> pontos</span></span></li>').format(
                classe, posicao, nome_html, detalhe, diferenca, pontos)


def painel_torre(rotulo, linhas, href, texto_link):
    return f"""        <div class="torre-painel" data-aba="{rotulo}">
          <h3 class="torre-titulo">{rotulo}</h3>
          <ol class="torre">
{juntar(linhas, "            ")}
          </ol>
          {link_seta(href, texto_link)}
        </div>"""


def torre_s3():
    pilotos = [torre_linha(n, montadora(e).lower(), link_piloto(p), escape(data.EQUIPES[e][1]), pts, PONTOS_CAMPEAO)
               for n, (p, e, pts) in enumerate(data.S3_PILOTOS[:10], 1)]
    equipes = [torre_linha(n, montadora(e).lower(), link_equipe(e, data.EQUIPES[e][0]), escape(montadora(e)), pts, PONTOS_EQUIPE_CAMPEA)
               for n, (e, pts) in enumerate(data.S3_EQUIPES, 1)]
    return f"""      <div class="torre-caixa">
{painel_torre("Pilotos", pilotos, "campeonato.html#temporada-3", "Classificação completa")}
{painel_torre("Equipes", equipes, "pilotos.html#temporada-3", "Ver todas as equipes")}
      </div>"""


def brasao_campeao():
    """Coroa de louros desenhada por calculo, com o 1 do campeao no centro."""
    folhas = []
    for k in range(9):
        angulo = 108 + k * 16.5  # de baixo (90 graus) para o alto, pelo lado esquerdo
        x = 100 + 74 * math.cos(math.radians(angulo))
        y = 92 + 74 * math.sin(math.radians(angulo))
        tamanho = 1 - k * .055
        for abertura, afasta in ((38, 8), (-38, -8)):
            fx = x + afasta * math.cos(math.radians(angulo))
            fy = y + afasta * math.sin(math.radians(angulo))
            folhas.append('<ellipse cx="{0:.1f}" cy="{1:.1f}" rx="{2:.1f}" ry="{3:.1f}" transform="rotate({4:.0f} {0:.1f} {1:.1f})"/>'.format(
                fx, fy, 13 * tamanho, 4.6 * tamanho, angulo + 90 + abertura))
    ramo = '<g id="s3-ramo">{}<path d="M76 162A74 74 0 0 1 40 49" fill="none" stroke="url(#s3-metal)" stroke-width="2.5"/></g>'.format("".join(folhas))
    desenho = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 176">'
            '<defs><linearGradient id="s3-metal" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="176">'
            '<stop offset="0" stop-color="#FFF1BC"/><stop offset=".5" stop-color="#EBC766"/><stop offset="1" stop-color="#9C7420"/></linearGradient></defs>'
            '<g fill="url(#s3-metal)">' + ramo + '<use href="#s3-ramo" transform="matrix(-1 0 0 1 200 0)"/>'
            '<path d="M100 14l5.3 10.8 11.9 1.7-8.6 8.4 2 11.8-10.6-5.6-10.6 5.6 2-11.8-8.6-8.4 11.9-1.7z"/>'
            '<path d="M104 56h16l-14 82H84l10-58-17 7 4-19z"/></g></svg>')
    (IMG / "brasao-s3.svg").write_text(desenho, encoding="utf-8")
    return '<img class="campeao-brasao" src="img/brasao-s3.svg" alt="" width="200" height="176">'


def secao_resultados():
    nome, sobrenome = CAMPEAO.split(" ", 1)
    equipe_s1 = next(chave for chave, lista in data.S1_LINEUP.items() if any(p == CAMPEAO for _, p in lista))
    vitorias = sum(c == 1 for c in data.S3_CHEGADAS_CAMPEAO)
    podios = sum(bool(c) and c <= 3 for c in data.S3_CHEGADAS_CAMPEAO)
    numeros = [(PONTOS_CAMPEAO, "pontos"), (PONTOS_CAMPEAO - PONTOS_VICE, "de vantagem"),
               (vitorias, "vitórias"), (podios, "pódios")]
    blocos = juntar(["<div><dt>{}</dt><dd data-contar>{}</dd></div>".format(t, v) for v, t in numeros], "          ")
    return f"""<section class="resultados escuro" id="resultados" aria-labelledby="resultados-titulo">
  <div class="container">
    <div class="faixa-cabeca">
      <h2 id="resultados-titulo">{manchete("Temporada 3 encerrada", "Como terminou a {}".format(escape(data.S3_NOME)))}</h2>
      <p>{escape(CAMPEAO)} saiu do {POSICAO_S1[CAMPEAO]}º lugar na estreia da liga, pela {nome_equipe_s1(equipe_s1)}, e chegou ao título em {len(data.S3_CALENDARIO)} etapas.</p>
    </div>
    <div class="resultados-grade">
      <article class="campeao">
        <span class="campeao-marca" aria-hidden="true">P1</span>
        <div>
          {brasao_campeao()}
          <p class="campeao-titulo">Campeão da temporada 3</p>
          <h3 class="campeao-nome"><a href="{url_piloto(CAMPEAO)}"><span>{escape(nome)}</span> <span>{escape(sobrenome)}</span></a></h3>
          <p class="campeao-equipe">{brasao(EQUIPE_DO_CAMPEAO)} <span>{link_equipe(EQUIPE_DO_CAMPEAO)}</span> {logo("rfactor", data.S3_SIMULADOR)}</p>
        </div>
        <dl class="campeao-numeros">
{blocos}
        </dl>
        <dl class="campeao-titulos">
          <div><dt>Equipe campeã</dt><dd>{link_equipe(EQUIPE_CAMPEA)}, {PONTOS_EQUIPE_CAMPEA} pts</dd></div>
          <div><dt>Montadora campeã</dt><dd>{MONTADORA_CAMPEA}, {PONTOS_MONTADORA} pts contra {PONTOS_VICE_MONTADORA} da {VICE_MONTADORA}</dd></div>
        </dl>
      </article>
{torre_s3()}
    </div>
    {telemetria_campeao("{}, etapa por etapa".format(escape(sobrenome)))}
  </div>
</section>"""


# ---------- equipes e pilotos em destaque
def secao_destaques():
    cartoes = []
    for chave, pontos in data.S3_EQUIPES[:6]:
        marca = montadora(chave)
        cartoes.append(
            '<li>{} <div><h3>{}</h3> {}</div><div class="pontos-barra" style="--v:{:.1f}%"><i aria-hidden="true"></i><b>{} pts</b></div></li>'.format(
                brasao(chave), link_equipe(chave), logo(marca.lower(), marca),
                100 * pontos / PONTOS_EQUIPE_CAMPEA, pontos))
    return faixa(f"""{cabeca("Equipes em destaque", link=link_seta("pilotos.html", "Pilotos e equipes"))}
    <ol class="destaque-equipes">
{juntar(cartoes, "      ")}
    </ol>
    <h3>Pódio de pilotos da temporada 3</h3>
    {podio_s3()}""", "destaques")


def secao_calendario():
    etapas = len(data.S4_CALENDARIO)
    return faixa(f"""{cabeca("Calendário da temporada 4", "{} etapas no {}. Arraste para o lado para ver todas.".format(etapas, escape(data.S4_SIMULADOR)))}
    {calendario([{"etapa": c, "pista": p, "layout": l} for c, p, l in data.S4_CALENDARIO], trilho=True)}""", "calendario", "s4")


# ---------- garagem: ficha do carro e modelo 3D
MODELO_3D = "377feadf8cdf4834adca7385731d2d51"
MODELO_3D_URL = "https://sketchfab.com/3d-models/superformula-23-" + MODELO_3D


def secao_garagem():
    carro = ""
    if (IMG / "carro-s4.webp").is_file():
        carro = '<img src="img/carro-s4.webp" width="2000" height="667" loading="lazy" decoding="async" alt="">'
    ficha = [("Carro oficial", escape(data.S4_CARRO)), ("Simulador", logo("assetto-corsa", data.S4_SIMULADOR)),
             ("Pneus", "Soft, Hard e Wet"), ("Overtake", "30 s por volta"), ("Grid", "Só pilotos humanos")]
    linhas = juntar(["<div><dt>{}</dt><dd>{}</dd></div>".format(t, v) for t, v in ficha], "        ")
    return faixa(f"""{cabeca("Na garagem", "Gire o modelo 3D arrastando, e aproxime com a roda do mouse ou dois dedos. O modelo é ilustrativo, um Super Formula.")}
    <div class="garagem-grade">
      <div>
        <div class="visor3d" data-modelo="{MODELO_3D}">
          {carro}
          <a class="botao visor3d-abrir" href="{MODELO_3D_URL}" rel="noopener">Abrir o visualizador 3D</a>
          <p class="visor3d-aviso">Ao abrir, o visualizador do Sketchfab é carregado.</p>
        </div>
        <p class="visor3d-credito">Modelo "SuperFormula 23", de MattDoesBlender, licença <a href="https://creativecommons.org/licenses/by/4.0/" rel="license">CC BY 4.0</a>, publicado no <a href="{MODELO_3D_URL}" rel="noopener">Sketchfab</a>.</p>
      </div>
      <dl class="ficha">
{linhas}
      </dl>
    </div>""", "garagem")


# ---------- historia
def cartao_temporada(numero, encerrada, nome, titulo_materia, texto):
    selo = ('<span class="selo">Encerrada</span>' if encerrada
            else '<span class="selo selo--breve">Em breve</span>')
    classe = "temporada" if encerrada else "temporada temporada--atual"
    return f"""      <li class="{classe} tema-s{numero}">
        <span class="temporada-num" aria-hidden="true">{numero}</span>
        {selo}
        <h3>{titulo_materia}</h3>
        <p>Temporada {numero}, {nome}. {texto}</p>
        {link_seta("campeonato.html#temporada-{}".format(numero), "Ver a temporada {}".format(numero))}
      </li>"""


def secao_historia():
    cartoes = [
        cartao_temporada(1, True, escape(data.S1_NOME),
                         "{} abre a galeria de campeões".format(escape(data.S1_CAMPEAO)),
                         "A {} levou o título de equipes.".format(nome_equipe_s1(EQUIPE_CAMPEA_S1))),
        cartao_temporada(2, True, escape(data.S2_NOME),
                         "{} fica com a coroa dos Vipers".format(escape(CAMPEAO_S2)),
                         "A {} levou o título de equipes.".format(nome_equipe_s2(EQUIPE_CAMPEA_S2))),
        cartao_temporada(3, True, escape(data.S3_NOME),
                         "{} fatura a {}".format(escape(CAMPEAO), escape(data.S3_NOME)),
                         "A {} levou o título de equipes.".format(nome_equipe(EQUIPE_CAMPEA))),
        cartao_temporada(4, False, escape(data.S4_SIMULADOR),
                         "Monopostos assumem o grid",
                         "{} etapas com o {}.".format(len(data.S4_CALENDARIO), escape(data.S4_CARRO))),
    ]
    contagens = [(CORRIDAS_S1, len(data.S2_CALENDARIO), len(data.S3_CALENDARIO)),
                 (len(data.S1_PILOTOS), len(data.S2_PILOTOS), len(data.S3_PILOTOS)),
                 (len(data.S1_EQUIPES), len(data.S2_EQUIPES), len(data.S3_EQUIPES))]
    assert contagens[1][2] == max(contagens[1]), "revisar o texto do comparativo"
    return faixa(f"""{cabeca("Quatro temporadas de história na pista", "O grid chegou a {} pilotos na temporada 3, a maior marca da liga.".format(contagens[1][2]))}
    <ol class="temporadas">
{juntar(cartoes)}
    </ol>
    {charts.grafico_comparativo_temporadas()}""", "historia")


def secao_liga():
    destinos = [
        ("livro", "Regras", "Pneus e overtake da temporada 4", "campeonato.html#regulamento"),
        ("calendario", "Calendário", "Etapas das temporadas 1 a 4", "campeonato.html"),
        ("capacete", "Pilotos", "Perfis e equipes das temporadas 1 a 3", "pilotos.html"),
    ]
    itens = ['<li><a href="{}">{} <strong>{}</strong> <span>{}</span></a></li>'.format(h, icone(i), n, d)
             for i, n, d, h in destinos]
    return faixa(f"""{cabeca("A liga em um só endereço", "Regras, calendário e pilotos saíram das conversas em mensagens e passaram a morar aqui.")}
    <ul class="atalhos">
{juntar(itens, "      ")}
    </ul>""")


def pagina_inicio():
    fim = chamada("Seu lugar pode ser no grid",
                  "Confira o que instalar e como pedir entrada na liga.",
                  [("contato.html", "Como entrar na liga"),
                   ("campeonato.html#temporada-4", "Ver carro e regras")])
    return "\n".join([hero_inicio(), ticker_s4(), secao_noticias(), secao_resultados(), secao_destaques(),
                      secao_calendario(), secao_garagem(), secao_historia(), secao_liga(), fim])


# ---------------------------------------------------------------- podio
def podio(rotulo, lugares):
    """lugares: [(piloto, equipe, detalhe)] do 1º ao 3º. A ordem visual (2, 1, 3) fica no CSS."""
    itens = []
    for n, (piloto, equipe, detalhe) in enumerate(lugares, 1):
        linhas = ['<strong>{}</strong>'.format(link_piloto(piloto))]
        if equipe:
            linhas.append('<span>{}</span>'.format(escape(equipe)))
        if detalhe:
            linhas.append('<b>{}</b>'.format(escape(detalhe)))
        itens.append('<li class="podio-{0}"><div class="podio-piloto">{1}</div>'
                     '<div class="podio-degrau"><span aria-hidden="true">{0}</span></div></li>'.format(n, " ".join(linhas)))
    return '<ol class="podio" aria-label="{}">\n      {}\n    </ol>'.format(escape(rotulo), "\n      ".join(itens))


def podio_s3():
    return podio("Pódio da temporada 3", [(p, data.EQUIPES[e][0], "{} pts".format(pts))
                                           for p, e, pts in data.S3_PILOTOS[:3]])


def podio_s2():
    return podio("Pódio da temporada 2", [(p, data.S2_EQUIPES_INFO[e][0], "{} pts".format(pts))
                                           for p, e, pts in data.S2_PILOTOS[:3]])


def podio_s1():
    equipe_de = {piloto: data.S1_EQUIPES_NOME[chave]
                 for chave, lista in data.S1_LINEUP.items() for _, piloto in lista}
    return podio("Pódio da temporada 1", [(p, equipe_de.get(p, ""), "") for p, _ in data.S1_PILOTOS[:3]])


# ---------------------------------------------------------------- campeonato
def secao_s4():
    pneus = '<div class="pneus">' + "".join(
        '<span class="pneu {}"><i aria-hidden="true"></i>{}</span> '.format(n.lower(), n)
        for n in ("Soft", "Hard", "Wet")) + "</div>"
    return faixa(f"""    <div class="faixa-cabeca">
      <h2>{manchete("Temporada 4", "BRL aposta no {}".format(escape(data.S4_CARRO)))}</h2>
      <p><span class="selo selo--breve">Em breve</span> Donington Park abre o calendário no {escape(data.S4_SIMULADOR)}. <a href="#regulamento">Leia o regulamento</a>.</p>
    </div>
    {marcas(("assetto-corsa", data.S4_SIMULADOR))}
    {titulo(3, "Calendário", "calendario")}
    {calendario_s4()}
    <div class="duas-colunas">
      <div>
        <h3>Carro e regras</h3>
        <ul class="regras">
          <li><strong>Carro</strong> <span>{escape(data.S4_CARRO)}</span></li>
          <li><strong>Pneus</strong> {pneus}</li>
          <li><strong>Overtake na corrida</strong> <span>Liberado a partir da volta 2.</span></li>
          <li><strong>Overtake no treino e na classificação</strong> <span>Liberado a qualquer momento.</span></li>
        </ul>
      </div>
      <div>
        <h3>Como funciona o overtake (OTS)</h3>
        <div class="ots">
          <div class="ots-valor">30 s</div>
          <div class="ots-barra" aria-hidden="true"><div></div></div>
          <p>O boost é de 30 s por volta e não acumula. A ativação exige distância de até 1 s para o carro da frente.</p>
        </div>
      </div>
    </div>""", "temporada-4", "s4")


# resumo de regras da Super Formula: (titulo, regras confirmadas, pontos a confirmar)
# Entra em "regras" so o que a organizacao informou. Nunca preencher lacuna por conta propria.
REGULAMENTO = [
    ("Participação", ["Somente pilotos humanos, em servidor online.",
                      "Todos correm com o carro oficial, o {}.".format(data.S4_CARRO)], ""),
    ("Formato da etapa", ["Cada etapa tem treino, classificação e corrida."],
     "Duração das sessões e tipo de largada"),
    ("Pneus", ["Compostos disponíveis: Soft, Hard e Wet."], "Regras de uso dos compostos"),
    ("Overtake (OTS)", ["Na corrida, o uso é liberado a partir da volta 2.",
                        "No treino e na classificação, o uso é livre.",
                        "Na corrida: 30 s por volta, sem acumular, a até 1 s do carro da frente."], ""),
    ("Conduta na pista", [], "Regras de defesa, ultrapassagem, retorno à pista e bandeiras"),
    ("Punições e protestos", ["A staff cuida das corridas, das regras e das punições."],
     "Tipos de pena e prazo de protesto"),
]


def secao_regulamento():
    artigos = []
    for nome, regras, pendente in REGULAMENTO:
        itens = ["<li>{}</li>".format(escape(i)) for i in regras]
        if pendente:
            itens.append('<li class="a-confirmar">{}: a confirmar.</li>'.format(escape(pendente)))
        artigos.append("<li><h3>{}</h3> <ul>{}</ul></li>".format(escape(nome), "".join(itens)))
    return faixa(f"""{cabeca(manchete("Regulamento", "As regras da Super Formula"),
        "O que já está definido para a temporada 4. O restante aguarda a confirmação da organização.")}
    <ol class="regulamento">
{juntar(artigos, "      ")}
    </ol>""", "regulamento", "s4")


def secao_s3():
    etapas = numerar(data.S3_CALENDARIO)
    return faixa(f"""    <div class="faixa-cabeca">
      <h2>{manchete("Temporada 3", "Com {} pontos, {} conquista a {}".format(PONTOS_CAMPEAO, escape(CAMPEAO), escape(data.S3_NOME)))}</h2>
      <p><span class="selo selo--encerrada">Encerrada</span> Inspirada na {escape(data.S3_INSPIRACAO)}, a categoria do {escape(data.S3_SIMULADOR)} consagrou também a {nome_equipe(EQUIPE_CAMPEA)}, entre as equipes, e a {MONTADORA_CAMPEA}, entre as montadoras.</p>
    </div>
    {marcas(("rfactor", data.S3_SIMULADOR))}
    {podio_s3()}

    {recolhivel("Classificação completa de pilotos", "capacete", charts.grafico_pilotos(temporada=3))}
    {recolhivel("Classificação de equipes", "equipe", charts.grafico_equipes(temporada=3))}

    {charts.grafico_disputa_titulo(temporada=3)}

    <h3>{MONTADORA_CAMPEA} supera {VICE_MONTADORA} entre as montadoras</h3>
    {charts.grafico_montadoras(temporada=3)}

    {titulo(3, "Calendário de {} etapas".format(len(etapas)), "calendario")}
    {calendario(etapas, compacto=True)}""", "temporada-3", "s3")


def secao_s2():
    modelos = []
    for chave_modelo, nome_modelo in data.S2_MODELOS.items():
        # ordem alfabetica: a lista informa quem usou o modelo, sem sugerir ranking
        equipes = sorted((info[0] for info in data.S2_EQUIPES_INFO.values() if info[2] == chave_modelo),
                         key=str.casefold)
        modelos.append('<li>{} <strong>{}</strong> <p>Equipes: {}.</p></li>'.format(
            icone("cupe"), escape(nome_modelo), escape(", ".join(equipes))))

    etapas = numerar(data.S2_CALENDARIO)
    return faixa(f"""    <div class="faixa-cabeca">
      <h2>{manchete("Temporada 2", "{} leva a melhor no {}".format(escape(CAMPEAO_S2), escape(data.S2_NOME)))}</h2>
      <p><span class="selo selo--encerrada">Encerrada</span> Com os Vipers no {escape(data.S2_SIMULADOR)}, a {nome_equipe_s2(EQUIPE_CAMPEA_S2)} comemorou o título de equipes.</p>
    </div>
    {marcas(("dodge", "Dodge Viper"), ("rfactor", data.S2_SIMULADOR))}

    <h3>Dois Vipers, um grid</h3>
    <p>Os dois modelos dividiram o mesmo grid e uma única classificação. O desempenho era igual, e a diferença ficava no visual.</p>
    <ul class="modelos">
{juntar(modelos, "      ")}
    </ul>

    {titulo(3, "Calendário de {} etapas".format(len(etapas)), "calendario")}
    {calendario(etapas, compacto=True)}

    <h3>Classificação final</h3>
    {podio_s2()}
    {recolhivel("Classificação completa de pilotos", "capacete", charts.grafico_pilotos(temporada=2))}
    {recolhivel("Classificação de equipes", "equipe", charts.grafico_equipes(temporada=2))}""", "temporada-2", "s2")


def secao_s1():
    regulares = len(data.S1_CALENDARIO["regular"])
    playoffs = len(data.S1_CALENDARIO["playoffs"])
    return faixa(f"""    <div class="faixa-cabeca">
      <h2>{manchete("Temporada 1", "Final em {} consagra {}".format(FINAL_S1, escape(data.S1_CAMPEAO)))}</h2>
      <p><span class="selo selo--encerrada">Encerrada</span> A estreia da liga levou a {escape(data.S1_NOME)} ao {escape(data.S1_SIMULADOR)} em {CORRIDAS_S1} corridas: {regulares} na fase regular, {playoffs} nos playoffs e a final em {FINAL_S1}.</p>
    </div>
    {marcas(("nascar", "NASCAR"), ("rfactor", data.S1_SIMULADOR))}

    <h3>Do Round of 8 ao título</h3>
    <p>Os classificados aos playoffs ganharam bônus de pontos, sem efeito no campeonato de equipes. {escape(data.S1_CAMPEAO)} venceu a última corrida e ergueu a taça.</p>
    {charts.grafico_playoffs()}
    {podio_s1()}

    {titulo(3, "Calendário de {} corridas".format(CORRIDAS_S1), "calendario")}
    {calendario_s1()}

    <h3>Equipes e montadoras</h3>
    {charts.grafico_montadoras(temporada=1)}
    {recolhivel("Classificação de equipes", "equipe", charts.grafico_equipes(temporada=1))}
    {recolhivel("Classificação final de pilotos", "capacete", charts.grafico_pilotos(temporada=1))}""", "temporada-1", "s1")


def pagina_campeonato():
    topo = cabecalho_pagina(
        "Campeonato",
        "Da nova era no Assetto Corsa aos títulos já decididos: acompanhe a liga temporada por temporada.",
        "Suzuka", "R1 e R8 da temporada 4")
    fim = chamada("A próxima disputa é no " + escape(data.S4_SIMULADOR),
                  "Saiba como pedir sua entrada na BRL.",
                  [("contato.html", "Como entrar na liga"), ("pilotos.html", "Ver pilotos e equipes")])
    return "\n".join([topo, subnav((4, 3, 2, 1), regulamento=True), secao_s4(), secao_regulamento(), secao_s3(), secao_s2(), secao_s1(), fim])


# ---------------------------------------------------------------- pilotos
def cartao_equipe(chave, nome, total, selo, linhas):
    miolo = ""
    if linhas:
        miolo = '<ul class="equipe-pilotos">\n{}\n        </ul>'.format(juntar(linhas, "          "))
    return f"""      <li class="equipe">
        <div class="equipe-cabeca">
          {brasao(chave)}
          <h3>{link_equipe(chave, nome)}</h3>
          <span class="equipe-pontos">{total} pts</span>
        </div>
        {selo}
        {miolo}
      </li>"""


def grade_equipes(cartoes):
    return '<ul class="equipes">\n{}\n    </ul>'.format(juntar(cartoes))


def linhas_pontos(pilotos, chave):
    return ["<li><span>{}</span> <b>{} pts</b></li>".format(link_piloto(p), pts)
            for p, equipe, pts in pilotos if equipe == chave]


def equipes_s3():
    cartoes = []
    for chave, total in data.S3_EQUIPES:
        nome, _, marca = data.EQUIPES[chave]
        selo = '<span class="equipe-montadora equipe-montadora--{}">{}</span>'.format(
            marca.lower(), logo(marca.lower(), marca))
        cartoes.append(cartao_equipe(chave, nome, total, selo, linhas_pontos(data.S3_PILOTOS, chave)))
    return grade_equipes(cartoes)


def equipes_s2():
    cartoes = []
    for chave, total in data.S2_EQUIPES:
        nome, _, modelo = data.S2_EQUIPES_INFO[chave]
        selo = '<span class="equipe-montadora">{}</span>'.format(escape(data.S2_MODELOS[modelo]))
        cartoes.append(cartao_equipe(chave, nome, total, selo, linhas_pontos(data.S2_PILOTOS, chave)))
    return grade_equipes(cartoes)


def equipes_s1():
    """Line-up com numero do carro e posicao final (os pontos de piloto nao se comparam)."""
    cartoes = []
    for chave, total in data.S1_EQUIPES:
        linhas = []
        for numero, piloto in data.S1_LINEUP.get(chave, []):
            posicao = " <b>{}º</b>".format(POSICAO_S1[piloto]) if piloto in POSICAO_S1 else ""
            linhas.append('<li><span><span class="oculto">nº </span><span class="placa-num">{}</span> {}</span>{}</li>'.format(numero, link_piloto(piloto), posicao))
        cartoes.append(cartao_equipe(chave, data.S1_EQUIPES_NOME[chave], total, "", linhas))
    return grade_equipes(cartoes)


def pagina_pilotos():
    topo = cabecalho_pagina(
        "Pilotos e equipes",
        "Quem fez a história das três primeiras temporadas, equipe por equipe.",
        "Laguna Seca", "no calendário da temporada 2")

    grid_s3 = faixa(f"""{cabeca(manchete("Temporada 3", "{} termina no topo da {}".format(nome_equipe(EQUIPE_CAMPEA), escape(data.S3_NOME))),
        "Com {} pontos, a campeã encabeça uma lista de {} equipes.".format(PONTOS_EQUIPE_CAMPEA, len(data.S3_EQUIPES)))}
    {equipes_s3()}""", ident="temporada-3", tema="s3")

    duelos_s3 = faixa(f"""{cabeca(manchete("Temporada 3", "A rivalidade começa dentro de casa"), "Veja quem levou a melhor entre companheiros de equipe.")}
    {charts.grafico_duelos(temporada=3)}""", tema="s3")

    evolucao = faixa(f"""{cabeca(manchete("Pilotos", "Quem subiu e quem caiu entre as temporadas"), "O comparativo acompanha {} pilotos presentes nas temporadas 2 e 3.".format(len(data.PILOTOS_S2_S3)))}
    {charts.grafico_evolucao_pilotos()}""")

    grid_s2 = faixa(f"""{cabeca(manchete("Temporada 2", "{} comanda o ano dos Vipers".format(nome_equipe_s2(EQUIPE_CAMPEA_S2))),
        "A {} reuniu {} equipes na classificação.".format(escape(data.S2_NOME), len(data.S2_EQUIPES)))}
    {recolhivel("Ver as equipes e os pilotos", "equipe", equipes_s2())}
    {recolhivel("Ver os duelos entre companheiros", "capacete", charts.grafico_duelos(temporada=2))}""", "temporada-2", "s2")

    numeros = [
        ("calendario", CORRIDAS_S1, "corridas no calendário"),
        ("capacete", len(data.S1_PILOTOS), "pilotos na classificação"),
        ("equipe", len(data.S1_EQUIPES), "equipes na classificação"),
        ("carro", len(data.S1_MONTADORAS), "montadoras"),
    ]
    blocos = ["<div><dt>{} {}</dt><dd>{}</dd></div>".format(icone(i), v, d) for i, v, d in numeros]
    grid_s1 = faixa(f"""{cabeca(manchete("Temporada 1", "{} inaugura a lista de equipes campeãs".format(nome_equipe_s1(EQUIPE_CAMPEA_S1))),
        "Relembre quem disputou a {}.".format(escape(data.S1_NOME)))}
    <dl class="numeros">
{juntar(blocos, "      ")}
    </dl>
    {recolhivel("Ver o line-up da temporada 1", "equipe", equipes_s1())}
    <div class="acoes">
      <a href="campeonato.html#temporada-1" class="botao contorno">Ver os playoffs da temporada 1</a>
    </div>""", ident="temporada-1", tema="s1")

    nomes = sorted(perfis.pilotos(), key=slug)
    indice = faixa(f"""{cabeca("Todos os pilotos", "{} nomes, em ordem alfabética. Cada um tem seu perfil.".format(len(nomes)))}
    {perfis.elenco(nomes)}""", "todos")

    return "\n".join([topo, subnav((3, 2, 1)), grid_s3, duelos_s3, evolucao, grid_s2, grid_s1, indice])


# ---------------------------------------------------------------- sobre
def link_licenca(texto):
    """CC BY e CC BY-SA pedem o link da licença junto do crédito."""
    achado = re.match(r"CC (BY(?:-SA)?) (\d\.\d)", texto)
    if not achado:
        return escape(texto)
    url = "https://creativecommons.org/licenses/{}/{}/".format(achado.group(1).lower(), achado.group(2))
    return '<a href="{}" rel="license">{}</a>{}'.format(url, achado.group(0), escape(texto[achado.end():]))


def secao_creditos():
    itens = []
    for item in ler_creditos():
        # CC0, domínio público e "a confirmar" não entram na página; seguem em creditos.json
        if not item.get("licenca", "").startswith("CC BY"):
            continue
        autor = item.get("autor", "")
        autoria = [escape(autor) if autor != "autor não informado" else "", link_licenca(item["licenca"])]
        itens.append("<li>{}: {}. {}</li>".format(
            escape(item.get("arquivo", "")),
            ", ".join(x for x in autoria if x),
            link_fonte(item.get("fonte", ""), "Fonte")))
    if not itens:
        return ""
    return f"""<section class="creditos">
  <div class="container">
    <h2>Créditos das imagens e do modelo 3D</h2>
    <ul>
{juntar(itens, "      ")}
    </ul>
  </div>
</section>"""


def pagina_sobre():
    topo = cabecalho_pagina(
        "Sobre a BRL",
        "Do rFactor 1 ao Assetto Corsa, conheça a liga que coloca só pilotos de verdade na disputa virtual.",
        "Kyalami", "R2 da temporada 4")

    liga = faixa(f"""    <div class="duas-colunas">
      <div>
        <h2>Aqui, a disputa é entre pessoas</h2>
        <p>O grid da BRL é formado apenas por pilotos humanos, em servidor online. Provas, regras e punições ficam a cargo da staff.</p>
        <p>Estrutura de servidor e variedade de mods motivaram a mudança do {escape(data.S3_SIMULADOR)} para o {escape(data.S4_SIMULADOR)}.</p>
        {marcas(("rfactor", data.S3_SIMULADOR), ("assetto-corsa", data.S4_SIMULADOR))}
      </div>
      <div>
        <h2>Tudo em um só lugar</h2>
        <p>O site junta regras, calendário, pilotos e o histórico de campeões, que antes circulavam em mensagens.</p>
      </div>
    </div>""")

    linha = faixa(f"""{cabeca("A trajetória da liga")}
    <ol class="linha-tempo">
      <li class="tema-s1">
        <h3>Temporada 1: {escape(data.S1_NOME)}</h3>
        <p><span class="selo selo--encerrada">Encerrada</span> A estreia no {escape(data.S1_SIMULADOR)} teve {CORRIDAS_S1} corridas. Com a vitória em {FINAL_S1}, {escape(data.S1_CAMPEAO)} conquistou o campeonato. {nome_equipe_s1(EQUIPE_CAMPEA_S1)} e {MONTADORA_CAMPEA_S1} completaram a lista de campeões.</p>
      </li>
      <li class="tema-s2">
        <h3>Temporada 2: {escape(data.S2_NOME)}</h3>
        <p><span class="selo selo--encerrada">Encerrada</span> Foram {len(data.S2_CALENDARIO)} etapas a bordo dos Vipers. {escape(CAMPEAO_S2)} e {nome_equipe_s2(EQUIPE_CAMPEA_S2)} saíram campeões.</p>
      </li>
      <li class="tema-s3">
        <h3>Temporada 3: {escape(data.S3_NOME)}</h3>
        <p><span class="selo selo--encerrada">Encerrada</span> Em {len(data.S3_CALENDARIO)} etapas e com {len(data.S3_PILOTOS)} pilotos na tabela, {escape(CAMPEAO)} saiu campeão, depois do {POSICAO_S1[CAMPEAO]}º lugar na estreia da liga.</p>
      </li>
      <li class="tema-s4">
        <h3>Temporada 4: {escape(data.S4_SIMULADOR)}</h3>
        <p><span class="selo selo--breve">Em breve</span> O {escape(data.S4_CARRO)} lidera a mudança para o novo simulador, em um calendário de {len(data.S4_CALENDARIO)} etapas.</p>
      </li>
    </ol>
    <div class="acoes">
      <a href="campeonato.html" class="botao contorno">Ver o campeonato</a>
      <a href="contato.html" class="botao contorno">Como entrar na liga</a>
    </div>""")

    tcc = faixa(f"""{cabeca("Um projeto de curso", "Este site é um Trabalho de Conclusão de Curso do Técnico em Informática para Internet do CEPEF (Centro de Educação Profissional Ezequiel Ferreira Lima), em Campo Grande - MS, 2026. As páginas usam HTML, CSS, normalize.css e JavaScript, sem bibliotecas de script, e se adaptam ao celular e ao computador. O visualizador 3D da página Início é do Sketchfab e só é carregado quando a pessoa clica para abri-lo.")}""")

    return "\n".join(b for b in [topo, liga, linha, tcc, secao_creditos()] if b)


# ---------------------------------------------------------------- contato
def pagina_contato():
    topo = cabecalho_pagina(
        "Como entrar na BRL",
        'Quer largar com a gente? Comece pelo <a href="campeonato.html#temporada-4">carro, calendário e regras da temporada 4</a>.',
        "Donington Park", "abertura da temporada 4")

    passos = [
        ("download", "Instale o {} e o Content Manager.".format(escape(data.S4_SIMULADOR))),
        ("mensagem", "Envie seu pedido à organização da liga."),
        ("servidor", "A organização responde com o link do servidor e o mod do carro."),
    ]
    itens = ["<li>{} <span>{}</span></li>".format(icone(i), t) for i, t in passos]

    # campos sem "name" de proposito: ao enviar a demonstracao, nenhum dado vai para a URL
    corpo = faixa(f"""    <div class="duas-colunas">
      <div>
        <h2>O caminho até o servidor</h2>
        {marcas(("assetto-corsa", data.S4_SIMULADOR))}
        <ol class="passos">
{juntar(itens, "          ")}
        </ol>
      </div>
      <div>
        <h2>Formulário de demonstração</h2>
        <p class="aviso">Demonstração: nada é enviado.</p>
        <form class="formulario" action="#" method="get">
          <label for="nome">Nome</label>
          <input type="text" id="nome" autocomplete="name" required>
          <label for="email">E-mail</label>
          <input type="email" id="email" autocomplete="email" required>
          <label for="mensagem">Mensagem</label>
          <textarea id="mensagem" rows="5" required></textarea>
          <button type="submit" class="botao">Testar formulário</button>
        </form>
      </div>
    </div>""", tema="s4")

    return "\n".join([topo, corpo])


# (icone, nome, descricao)
ARQUIVOS = [
    ("livro", "Regulamento", "As regras da temporada 4."),
    ("carro", "Mods", "Os mods usados nas corridas, incluindo o do carro."),
    ("pista", "Trackpack", "O pacote com as pistas do calendário."),
    ("monitor", "Templates", "Os modelos para criar a pintura do carro."),
    ("equipe", "Skinpacks", "Os pacotes de pinturas, publicados conforme as etapas."),
]


def pagina_downloads():
    topo = cabecalho_pagina(
        "Downloads",
        "O ponto de partida para preparar o simulador para a temporada 4.",
        "Fuji", "R3 da temporada 4")

    itens = ['<li>{} <h3>{}</h3> <p>{}</p> <span class="selo selo--breve">Link em breve</span></li>'.format(
        icone(i), n, d) for i, n, d in ARQUIVOS]
    central = faixa(f"""{cabeca(manchete("Temporada 4", "Arquivos chegam em breve"),
        "Os links de download serão liberados nesta página. O regulamento já pode ser consultado na área do campeonato.")}
    <ul class="arquivos">
{juntar(itens, "      ")}
    </ul>""", tema="s4")

    etapas = ['<li><b>{}</b> <span>{}</span> <em>Em breve</em></li>'.format(escape(c), escape(p))
              for c, p, _ in data.S4_CALENDARIO]
    skins = faixa(f"""{cabeca(manchete("Skinpacks", "Pinturas novas a cada etapa"),
        "Os pacotes serão publicados conforme o avanço do calendário.")}
    <ol class="skinpacks">
{juntar(etapas, "      ")}
    </ol>""", tema="s4")

    fim = chamada("Antes de baixar, conheça a temporada",
                  "Veja no regulamento o que já está definido, como os pneus e o overtake.",
                  [("campeonato.html#regulamento", "Ler o regulamento"), ("contato.html", "Como entrar na liga")])
    return "\n".join([topo, central, skins, fim])


# arquivo: (titulo, meta description, funcao que monta o corpo)
PAGINAS = {
    "index.html": (
        "Início",
        "BRL, liga de automobilismo virtual só com pilotos humanos. Três temporadas no rFactor 1 e a quarta no Assetto Corsa.",
        pagina_inicio),
    "pilotos.html": (
        "Pilotos",
        "Equipes e pilotos das temporadas 1 a 3 da BRL, com o line-up da primeira e a pontuação das duas seguintes.",
        pagina_pilotos),
    "campeonato.html": (
        "Campeonato",
        "Carro, calendário e regras da temporada 4 da BRL. Resultados das temporadas 3, 2 e 1, com os playoffs da NASCAR.",
        pagina_campeonato),
    "downloads.html": (
        "Downloads",
        "Regulamento, mods, trackpack, templates e skinpacks da temporada 4 da BRL. Arquivos em breve.",
        pagina_downloads),
    "sobre.html": (
        "Sobre",
        "A história da BRL em quatro temporadas, do rFactor 1 ao Assetto Corsa, e por que a liga fez um site.",
        pagina_sobre),
    "contato.html": (
        "Contato",
        "Como entrar na BRL: o que instalar e o que a organização envia.",
        pagina_contato),
}


def main():
    global IMG
    if len(sys.argv) != 2:
        sys.exit("uso: py gen/build.py <pasta_saida>")
    out = pathlib.Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    IMG = comum.IMG = out / "img"
    for fname, (texto_titulo, descricao, montar) in PAGINAS.items():
        (out / fname).write_text(page(fname, texto_titulo, descricao, montar()), encoding="utf-8")

    (out / "piloto").mkdir(exist_ok=True)
    for nome in perfis.pilotos():
        corpo, navegacao = perfis.pagina_piloto(nome)
        fname = comum.url_piloto(nome)
        descricao = "Resultados de {} na BRL, temporada por temporada.".format(nome)
        (out / fname).write_text(page(fname, escape(nome), descricao, corpo, navegacao), encoding="utf-8")

    (out / "equipe").mkdir(exist_ok=True)
    for chave in perfis.equipes():
        corpo, navegacao = perfis.pagina_equipe(chave)
        fname = comum.url_equipe(chave)
        nome = comum.nome_da_equipe(chave)
        descricao = "A equipe {} na BRL: classificação e pilotos por temporada.".format(nome)
        (out / fname).write_text(page(fname, escape(nome), descricao, corpo, navegacao), encoding="utf-8")
    print("ok", list(PAGINAS), "pilotos:", len(perfis.pilotos()), "equipes:", len(perfis.equipes()))


if __name__ == "__main__":
    main()
