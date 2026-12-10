"""Paginas individuais de piloto e de equipe, montadas so com o que esta em data.py."""
from html import escape

import data
from comum import (brasao, cabeca, faixa, juntar, link_equipe, link_piloto, montadora,
                   nome_da_equipe, sigla_equipe, sigla_piloto, slug, telemetria_campeao,
                   tom_da_equipe, url_equipe, url_piloto)
from logos import marca as logo

NOME_TEMPORADA = {1: data.S1_NOME, 2: data.S2_NOME, 3: data.S3_NOME}
SIMULADOR = {1: data.S1_SIMULADOR, 2: data.S2_SIMULADOR, 3: data.S3_SIMULADOR}


def pilotos():
    """Todos os nomes que aparecem em alguma temporada, da mais recente para a mais antiga."""
    nomes = [p for p, _, _ in data.S3_PILOTOS]
    nomes += [p for p, _, _ in data.S2_PILOTOS]
    nomes += [p for p, _ in data.S1_PILOTOS]
    nomes += [p for lista in data.S1_LINEUP.values() for _, p in lista]
    unicos = list(dict.fromkeys(nomes))
    assert len({slug(n) for n in unicos}) == len(unicos), "dois pilotos geram o mesmo arquivo"
    return unicos


def equipes():
    chaves = [c for c, _ in data.S3_EQUIPES] + [c for c, _ in data.S2_EQUIPES] + [c for c, _ in data.S1_EQUIPES]
    return list(dict.fromkeys(chaves))


def temporadas_do_piloto(nome):
    """Da mais recente para a mais antiga. Na temporada 1 os pontos de piloto nao se comparam."""
    lista = []
    for temporada, tabela in ((3, data.S3_PILOTOS), (2, data.S2_PILOTOS)):
        for posicao, (piloto, equipe, pontos) in enumerate(tabela, 1):
            if piloto == nome:
                lista.append({"temporada": temporada, "equipe": equipe, "posicao": posicao,
                              "total": len(tabela), "pontos": pontos, "lider": tabela[0][2], "numero": ""})
    posicao = next((n for n, (p, _) in enumerate(data.S1_PILOTOS, 1) if p == nome), 0)
    equipe, numero = next(((c, n) for c, linhas in data.S1_LINEUP.items() for n, p in linhas if p == nome), ("", ""))
    if posicao or equipe:
        lista.append({"temporada": 1, "equipe": equipe, "posicao": posicao, "total": len(data.S1_PILOTOS),
                      "pontos": None, "lider": None, "numero": numero})
    return lista


def nome_na_temporada(chave, temporada):
    if temporada == 3:
        return data.EQUIPES[chave][0]
    if temporada == 2:
        return data.S2_EQUIPES_INFO[chave][0]
    return data.S1_EQUIPES_NOME[chave]


def colegas(nome, temporada, equipe):
    if temporada == 1:
        return [p for _, p in data.S1_LINEUP.get(equipe, []) if p != nome]
    tabela = data.S3_PILOTOS if temporada == 3 else data.S2_PILOTOS
    return [p for p, e, _ in tabela if e == equipe and p != nome]


def elenco(nomes):
    itens = ['<li><a href="{}"><span class="avatar" aria-hidden="true">{}</span> {}</a></li>'.format(
        url_piloto(n), escape(sigla_piloto(n)), escape(n)) for n in nomes]
    return '<ul class="elenco">\n{}\n    </ul>'.format(juntar(itens, "      "))


def topo(tom, marca_dagua, caminho, emblema, nome, apoio, numeros):
    classe = " perfil-topo--" + tom if tom else ""
    trilha = juntar(['<li><a href="{}">{}</a></li>'.format(h, r) for h, r in caminho]
                    + ['<li aria-current="page">{}</li>'.format(escape(nome))], "      ")
    blocos = juntar(["<div><dt>{}</dt><dd>{}</dd></div>".format(t, v) for v, t in numeros], "      ")
    return f"""<section class="perfil-topo escuro{classe}" data-sigla="{escape(marca_dagua)}">
  <div class="container">
    <ol class="migalhas" aria-label="Você está em">
{trilha}
    </ol>
    <div class="perfil-id">
      {emblema}
      <div>
        <h1>{escape(nome)}</h1>
        <p>{apoio}</p>
      </div>
    </div>
    <dl class="perfil-numeros">
{blocos}
    </dl>
  </div>
</section>"""


def vizinhos(lista, atual, url, nome_de):
    """Passa para o perfil anterior ou o proximo, na mesma ordem da lista."""
    posicao = lista.index(atual)
    antes, depois = lista[posicao - 1], lista[(posicao + 1) % len(lista)]
    return f"""<nav class="paginacao" aria-label="Perfil anterior e próximo">
  <div class="container">
    <a class="paginacao-anterior" href="{url(antes)}" rel="prev"><span class="pag-texto"><span class="pag-rotulo">Anterior</span> <strong>{escape(nome_de(antes))}</strong></span></a>
    <a class="paginacao-proxima" href="{url(depois)}" rel="next"><span class="pag-texto"><span class="pag-rotulo">Próximo</span> <strong>{escape(nome_de(depois))}</strong></span> <span class="pag-setas" aria-hidden="true"><i></i><i></i><i></i></span></a>
  </div>
</nav>"""


def barra_pontos(pontos, lider):
    return ('<div class="pontos-barra" style="--v:{:.1f}%"><i aria-hidden="true"></i>'
            '<b>{} pts</b></div>').format(100 * pontos / lider if lider else 0, pontos)


def pagina_piloto(nome):
    """Devolve (corpo, navegacao)."""
    historia = temporadas_do_piloto(nome)
    recente = historia[0]
    posicoes = [h["posicao"] for h in historia if h["posicao"]]
    numeros = [(len(historia), "temporadas disputadas" if len(historia) > 1 else "temporada disputada")]
    if posicoes:
        numeros.append(("{}º".format(min(posicoes)), "melhor posição final"))
        numeros.append((posicoes.count(1), "títulos de piloto"))
    if recente["pontos"] is not None:
        numeros.append((recente["pontos"], "pontos na temporada {}".format(recente["temporada"])))

    apoio = "Temporada {}".format(recente["temporada"])
    if recente["equipe"]:
        apoio += ", pela " + link_equipe(recente["equipe"], nome_na_temporada(recente["equipe"], recente["temporada"]))
    tom = "lider" if nome == data.S3_PILOTOS[0][0] else montadora(recente["equipe"]).lower()
    emblema = '<span class="avatar" aria-hidden="true">{}</span>'.format(escape(sigla_piloto(nome)))
    cabecalho = topo(tom, sigla_piloto(nome), [("pilotos.html", "Pilotos")], emblema, nome, apoio, numeros)

    cartoes = []
    for h in historia:
        t = h["temporada"]
        partes = ["<h3>Temporada {}</h3>".format(t),
                  "<p>{}, no {}</p>".format(escape(NOME_TEMPORADA[t]), escape(SIMULADOR[t]))]
        if h["posicao"]:
            partes.append('<p class="historico-pos">{}º <small>entre {} pilotos</small></p>'.format(h["posicao"], h["total"]))
        else:
            partes.append("<p>Correu pela equipe, sem posição na classificação registrada.</p>")
        if h["equipe"]:
            numero = ' com o carro nº <span class="placa-num">{}</span>'.format(h["numero"]) if h["numero"] else ""
            partes.append("<p>Equipe: {}{}</p>".format(
                link_equipe(h["equipe"], nome_na_temporada(h["equipe"], t)), numero))
        if h["pontos"] is not None:
            partes.append(barra_pontos(h["pontos"], h["lider"]))
        partes.append('<p><a class="link-seta" href="campeonato.html#temporada-{0}">Ver a temporada {0}</a></p>'.format(t))
        cartoes.append("<li>{}</li>".format("".join(partes)))

    blocos = [cabecalho, faixa(f"""{cabeca("Resultados", "Posição final em cada temporada. A barra compara os pontos com os do campeão.")}
    <ol class="historico">
{juntar(cartoes, "      ")}
    </ol>""")]

    if nome == data.S3_PILOTOS[0][0]:
        blocos.append(faixa("    " + telemetria_campeao("Temporada 3, etapa por etapa")))

    companheiros = colegas(nome, recente["temporada"], recente["equipe"]) if recente["equipe"] else []
    if companheiros:
        blocos.append(faixa(f"""{cabeca("Companheiros de equipe", "Quem dividiu o box na temporada {}.".format(recente["temporada"]))}
    {elenco(companheiros)}"""))

    return "\n".join(blocos), vizinhos(pilotos(), nome, url_piloto, str)


def temporadas_da_equipe(chave):
    lista = []
    for temporada, tabela in ((3, data.S3_EQUIPES), (2, data.S2_EQUIPES), (1, data.S1_EQUIPES)):
        for posicao, (equipe, pontos) in enumerate(tabela, 1):
            if equipe != chave:
                continue
            if temporada == 1:
                posicoes = {p: n for n, (p, _) in enumerate(data.S1_PILOTOS, 1)}
                linhas = [(p, numero, "{}º".format(posicoes[p]) if p in posicoes else "")
                          for numero, p in data.S1_LINEUP.get(chave, [])]
            else:
                pilotos_t = data.S3_PILOTOS if temporada == 3 else data.S2_PILOTOS
                linhas = [(p, "", "{} pts".format(pts)) for p, e, pts in pilotos_t if e == chave]
            lista.append({"temporada": temporada, "posicao": posicao, "total": len(tabela),
                          "pontos": pontos, "lider": tabela[0][1], "pilotos": linhas})
    return lista


def pagina_equipe(chave):
    historia = temporadas_da_equipe(chave)
    nome = nome_da_equipe(chave)
    todos = dict.fromkeys(p for h in historia for p, _, _ in h["pilotos"])
    numeros = [(len(historia), "temporadas disputadas" if len(historia) > 1 else "temporada disputada"),
               ("{}º".format(min(h["posicao"] for h in historia)), "melhor posição final"),
               (sum(h["posicao"] == 1 for h in historia), "títulos de equipe")]
    if todos:
        numeros.append((len(todos), "pilotos registrados"))
    marca = montadora(chave)
    apoio = logo(marca.lower(), marca) if marca else "Equipe da liga na temporada {}".format(historia[0]["temporada"])
    cabecalho = topo(tom_da_equipe(chave), sigla_equipe(chave), [("pilotos.html", "Pilotos e equipes")],
                     brasao(chave, grande=True), nome, apoio, numeros)

    cartoes = []
    for h in historia:
        t = h["temporada"]
        partes = ["<h3>Temporada {}</h3>".format(t),
                  "<p>{}, como {}</p>".format(escape(NOME_TEMPORADA[t]), escape(nome_na_temporada(chave, t))),
                  '<p class="historico-pos">{}º <small>entre {} equipes</small></p>'.format(h["posicao"], h["total"]),
                  barra_pontos(h["pontos"], h["lider"])]
        if t == 2:
            partes.append("<p>Modelo: {}</p>".format(escape(data.S2_MODELOS[data.S2_EQUIPES_INFO[chave][2]])))
        if h["pilotos"]:
            linhas = []
            for piloto, numero, resultado in h["pilotos"]:
                placa = '<span class="oculto">nº </span><span class="placa-num">{}</span> '.format(numero) if numero else ""
                linhas.append("<li><span>{}{}</span> <b>{}</b></li>".format(placa, link_piloto(piloto), resultado))
            partes.append('<ul class="equipe-pilotos">{}</ul>'.format("".join(linhas)))
        else:
            partes.append('<p class="vazio">Sem pilotos registrados nesta temporada.</p>')
        partes.append('<p><a class="link-seta" href="campeonato.html#temporada-{0}">Ver a temporada {0}</a></p>'.format(t))
        cartoes.append("<li>{}</li>".format("".join(partes)))

    corpo = "\n".join([cabecalho, faixa(f"""{cabeca("Resultados", "Classificação final da equipe e quem correu por ela.")}
    <ol class="historico">
{juntar(cartoes, "      ")}
    </ol>""")])
    return corpo, vizinhos(equipes(), chave, url_equipe, nome_da_equipe)
