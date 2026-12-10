"""Dados da BRL. Fonte unica: informados pela organizacao da liga (Jose), 30/11/2026.
Nao criar numeros novos: tudo o que o site mostra sai daqui ou e calculado a partir daqui."""

S3_NOME = "ChampCar"
S3_SIMULADOR = "rFactor 1"
S3_INSPIRACAO = "Super League Formula de 2009"

S3_CALENDARIO = [
    "St. Petersburg", "Long Beach", "Jacarepaguá", "Watkins Glen", "Toronto",
    "Indianapolis", "Lausitzring", "Rockingham", "Road America", "Portland",
    "Cleveland", "Mid Ohio", "Surfers Paradise",
]

# chegada do campeao em cada etapa, na ordem de S3_CALENDARIO; None = DNS.
# Informado pelo autor em 12/2026. So posicoes: nao ha pontos por etapa.
S3_CHEGADAS_CAMPEAO = [None, 18, 2, 2, 3, 3, 4, 1, 5, 1, 8, 1, 1]
assert len(S3_CHEGADAS_CAMPEAO) == len(S3_CALENDARIO)

# chave: (nome completo, nome curto, montadora)
EQUIPES = {
    "adler":    ("Adler Works", "Adler", "Ford"),
    "midnight": ("Midnight SimRacing", "Midnight", "Honda"),
    "mrt":      ("MRT (Mendonca Racing Team)", "MRT", "Honda"),
    "rp":       ("RP Motorsports", "RP", "Ford"),
    "jota":     ("JOTA AF Corsa", "AF Corsa", "Honda"),
    "shadow":   ("Shadow Land Crew", "Shadow", "Honda"),
    "titan":    ("TitanFury Racing", "TitanFury", "Honda"),
    "vav":      ("VAV Motorsports", "VAV", "Ford"),
    "art":      ("Amorim Racing Team (ART)", "ART", "Ford"),
    "sgtv":     ("SGTV Motorsport", "SGTV", "Ford"),
}

# totais OFICIAIS de equipe. Em varias equipes a soma dos pilotos listados NAO bate
# com este total, entao nunca derivar total de equipe pelos pilotos nem o contrario.
S3_EQUIPES = sorted(
    [("adler", 570), ("midnight", 534), ("mrt", 529), ("rp", 447), ("jota", 422),
     ("shadow", 294), ("titan", 246), ("vav", 57), ("art", 45), ("sgtv", 31)],
    key=lambda x: -x[1])

# (piloto, chave da equipe, pontos), ja em ordem de classificacao
S3_PILOTOS = [
    ("Victor Salles", "jota", 299),
    ("Vitor Borges", "mrt", 249),
    ("Luiz César", "adler", 237),
    ("Lucas Taraciuk", "adler", 214),
    ("Ranniel Pereira", "rp", 170),
    ("Eduardo Mendonça", "mrt", 157),
    ("Igor Barreto", "titan", 138),
    ("Miguel Coutinho", "rp", 136),
    ("Theo Torres", "mrt", 101),
    ("Pedro Igor", "adler", 88),
    ("Thiago Rezende", "shadow", 87),
    ("Vitor Henrique", "shadow", 79),
    ("Vitor França", "titan", 62),
    ("Cris Santos", "rp", 55),
    ("Peter Saline", "titan", 45),
    ("Pedro Moura", "vav", 43),
    ("Nael Caetano", "jota", 33),
    ("Nicolas Correa", "shadow", 31),
    ("Bernardo Raphael", "rp", 19),
    ("Allan Jefferson", "sgtv", 16),
    ("Rick SDJ", "sgtv", 15),
    ("BenjaDur", "vav", 12),
    ("Eduardo Bermudez", "sgtv", 0),
    ("Guilherme Augusto", "vav", 0),
]

# campeonato de montadoras: soma dos totais oficiais das equipes de cada uma
S3_MONTADORAS = sorted(
    [(m, sum(p for k, p in S3_EQUIPES if EQUIPES[k][2] == m),
      [EQUIPES[k][1] for k, p in S3_EQUIPES if EQUIPES[k][2] == m])
     for m in ("Ford", "Honda")],
    key=lambda x: -x[1])
S3_NOTA_MONTADORAS = ("A VAV Motorsports substituiu a RickWare Racing no meio da temporada. "
                      "A RickWare não aparece na pontuação final.")

S4_SIMULADOR = "Assetto Corsa"
S4_CARRO = "RSS Formula Supreme 25"
# Data e hora da largada, com fuso (Campo Grande, -04:00).
S4_LARGADA = "2027-01-09T19:00:00-04:00"
# Data e hora da largada, com fuso. Exemplo de formato: "AAAA-MM-DDTHH:MM:SS-04:00" (Campo Grande).
S4_CALENDARIO = [
    ("PS", "Donington Park", "National"), ("R1", "Suzuka", "GP"),
    ("R2", "Kyalami", "Summer"), ("R3", "Fuji", "Layout atual"),
    ("R4", "Nürburgring", "Sprint"), ("R5", "Silverstone", "GP"),
    ("R6", "Dubai", "Autodrome"), ("R7", "Misano", "GP"),
    ("R8", "Suzuka", "GP"), ("R9", "Okayama", "GP"),
]

# ---------------------------------------------------------------- temporada 2
# Informada pela organizacao em 30/11/2026. Foi uma temporada mais pacata, em que a liga
# estava sendo reformulada.
S2_NOME = "Viper Festival of Speed"
S2_SIMULADOR = "rFactor 1"
# Os dois modelos tem o mesmo desempenho (diferenca so visual). Chamada de "multiclasse",
# mas todos largavam juntos, num grid unico, SEM classificacao separada por classe.
S2_MODELOS = {"competition": "Viper Competition Coupé", "gts": "Viper GTS-R"}
S2_CALENDARIO = ["Long Beach", "Gateway", "Las Vegas", "Texas", "Road Atlanta", "Daytona",
                 "Road America", "Mid Ohio", "Sonoma", "Laguna Seca"]
# chave: (nome completo, nome curto, modelo)
S2_EQUIPES_INFO = {
    "mrt":       ("Mendonca Racing (MRT)", "MRT", "competition"),
    "adler":     ("Adler Works", "Adler", "gts"),
    "art":       ("Amorim Racing (ART)", "ART", "competition"),
    "ravenwest": ("Ravenwest Motorsport", "Ravenwest", "competition"),
    "m42":       ("42 Motorsports", "42", "competition"),
    "azure":     ("Azure Harmony", "Azure", "gts"),
    "invicta":   ("Invicta Racing", "Invicta", "competition"),
    "rbr":       ("RedBull TBR Racing", "RBR TBR", "competition"),
    "sdj":       ("SDJ Motorsports", "SDJ", "gts"),
    "ks":        ("KS Motorsports", "KS", "gts"),
    "kdr":       ("KDR Orlen", "KDR", "gts"),
}
# totais OFICIAIS (nao derivar dos pilotos)
S2_EQUIPES = [("mrt", 321), ("adler", 251), ("art", 236), ("ravenwest", 220), ("m42", 109),
              ("azure", 77), ("invicta", 39), ("rbr", 34), ("sdj", 10), ("ks", 8), ("kdr", 0)]
S2_PILOTOS = [
    ("Isac Nilton", "mrt", 245), ("Eduardo Mendonça", "ravenwest", 168),
    ("Ranniel Pereira", "adler", 165), ("Theo Torres", "art", 149),
    ("Luiz Henrique", "m42", 81), ("Lucas Taraciuk", "adler", 80),
    ("Shuz", "art", 67), ("Vitor Borges", "mrt", 61), ("Luiz Costa", "azure", 57),
    ("Vitor Henrique", "ravenwest", 52), ("Pedro Henrique", "invicta", 39),
    ("Remulo Grangeiro", "rbr", 34), ("Miguel Fontes", "m42", 28),
    ("Igor Barreto", "azure", 20), ("Marlon Rafael", "ks", 8), ("Otávio Marinho", "art", 8),
]

# pilotos presentes nas duas temporadas (casados SO por nome identico):
# (piloto, posicao na S2, posicao na S3). Comparar POSICAO, nunca pontos: as temporadas
# tem numero de etapas diferente e a pontuacao por corrida nao e conhecida.
_POS_S3 = {p: i for i, (p, _, _) in enumerate(S3_PILOTOS, 1)}
PILOTOS_S2_S3 = [(p, i, _POS_S3[p]) for i, (p, _, _) in enumerate(S2_PILOTOS, 1) if p in _POS_S3]

# ---------------------------------------------------------------- temporada 1
# Informada pela organizacao. Temporada de inicio da liga, por isso poucos pilotos.
S1_NOME = "NASCAR Cup Series"
S1_SIMULADOR = "rFactor 1"
S1_CALENDARIO = {  # fase -> [(nome da corrida, local)]
    "regular": [("Clash at Daytona", "Daytona"), ("BRL 250", "Daytona"), ("Pennzoil 200", "Las Vegas"),
                ("Ambetter Health 200", "Atlanta"), ("Shriner Children 200", "Pocono"),
                ("AdventHealth 200", "Kansas"), ("Fatal Model 200", "Texas"),
                ("Samsung at The Glen", "Watkins Glen"), ("Coke Zero Sugar 200", "Daytona")],
    "playoffs": [("Foxwoods Casino Resort 150", "New Hampshire"), ("GEICO 312", "Talladega"),
                 ("Coca-Cola 150", "Charlotte")],
    "champ4": [("BRL NASCAR Cup Series Championship", "Homestead-Miami")],
}
S1_EQUIPES_NOME = {
    "lkt": "LKT-RBL Racing", "stompa": "Stompa Top Team", "titan": "TitanFury Racing",
    "ipiranga": "Ipiranga Racing", "mrt": "Mendonca Racing Team", "ks": "KS Motorsports",
    "thunder": "Thunder Racing Team", "warriors": "Warriors Racing", "evangelismo": "Evangelismo Racing",
}
S1_EQUIPES = [("lkt", 1162), ("stompa", 779), ("titan", 464), ("ipiranga", 355), ("mrt", 296),
              ("ks", 240), ("thunder", 229), ("warriors", 29), ("evangelismo", 24)]
# a soma das montadoras (3578) fecha com a das equipes. NAO foi informado qual equipe usava
# qual montadora: nao deduzir.
S1_MONTADORAS = [("Ford", 1855), ("Toyota", 1459), ("Chevrolet", 264)]

# Playoffs em formato reduzido, baseado no da NASCAR. A organizacao nao lembra com certeza a
# regra do bonus (cerca de 2000 pontos para classificados ao Round of 8 ou com vitoria), e o
# bonus NAO valia para o campeonato de equipes. Nao publicar o valor como regra.
S1_ROUND_OF_8 = [("Davi Emanuel", "vitoria"), ("Cleiton Lima", "vitoria"), ("Cleisson Cordeiro", 2072),
                 ("Luiz César", 2068), ("Bernardo Raphael", 2060), ("Eduardo Mendonça", 2039),
                 ("Santino Pucheta", 2038), ("Rian Gustavo", 2005)]
S1_CHAMP4 = [("Davi Emanuel", "vitoria"), ("Cleiton Lima", "vitoria"), ("Cleisson Cordeiro", "vitoria"),
             ("Bernardo Raphael", 4102)]
S1_ELIMINADOS_CHAMP4 = [("Santino Pucheta", 2072), ("Luiz César", 2068),
                        ("Eduardo Mendonça", 2039), ("Rian Gustavo", 2039)]
# classificacao final em ordem. O campeao venceu a corrida final (sem total informado).
# CONFLITO A CONFIRMAR: Eduardo Mendonça tem 2039 na lista de eliminados e 2038 aqui.
S1_CAMPEAO = "Davi Emanuel"
S1_PILOTOS = [
    ("Davi Emanuel", None), ("Cleisson Cordeiro", 4145), ("Bernardo Raphael", 4133),
    ("Cleiton Lima", 4119), ("Santino Pucheta", 2107), ("Rian Gustavo", 2078), ("Luiz César", 2068),
    ("Eduardo Mendonça", 2038), ("Pyetro Biasio", 229), ("Samuel Victor", 200), ("Victor Salles", 185),
    ("Igor Barreto", 175), ("Luiz DaCosta", 139), ("Vitor Henrique", 139), ("Pedro Igor", 102),
    ("Eric Bortolas", 89), ("Miguel Fontes", 78), ("Thiago Gabriel", 29), ("Rodrigo Soares", 28),
    ("Joao Vitor", 24), ("Pedro Diniz", 17), ("Julio Victor", 0),
]
# line-up: equipe -> [(numero, piloto)]. Warriors e Evangelismo: nao informado.
# "Pyetro Byasio" no line-up e "Pyetro Biasio" na tabela (confirmar grafia; tratado como o mesmo).
S1_LINEUP = {
    "lkt": [("19", "Cleisson Cordeiro"), ("56", "Rian Gustavo"), ("75", "Cleiton Lima"), ("94", "Davi Emanuel")],
    "stompa": [("09", "Bernardo Raphael"), ("37", "Miguel Fontes"), ("38", "Victor Salles"), ("73", "Luiz César")],
    "titan": [("34", "Rodrigo Soares"), ("71", "Igor Barreto"), ("81", "João Amorim"), ("88", "Santino Pucheta")],
    "ipiranga": [("8", "Pedro Diniz"), ("12", "Samuel Victor"), ("48", "Vitor Henrique"), ("91", "Vic")],
    "mrt": [("03", "Fyl Adler"), ("67", "Eric Bortolas"), ("97", "Eduardo Mendonça")],
    "ks": [("16", "Pedro Igor"), ("18", "Julio Victor"), ("79", "Luiz DaCosta")],
    "thunder": [("22", "Pyetro Biasio")],
}
