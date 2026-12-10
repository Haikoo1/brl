/* O site funciona sem este arquivo: todo controle que depende de JavaScript é criado aqui. */
(() => {
  "use strict";

  const $ = (seletor, raiz = document) => raiz.querySelector(seletor);
  const $$ = (seletor, raiz = document) => [...raiz.querySelectorAll(seletor)];

  function criar(tag, atributos = {}, texto = "") {
    const no = document.createElement(tag);
    for (const [nome, valor] of Object.entries(atributos)) no.setAttribute(nome, valor);
    no.textContent = texto;
    return no;
  }

  /* "Luiz César" e "luiz cesar" contam como o mesmo texto */
  const normalizar = (texto) =>
    texto.normalize("NFD").replace(/\p{Diacritic}/gu, "").toLowerCase().replace(/\s+/g, " ").trim();

  const mostrar = (no, visivel) => no.classList.toggle("js-oculto", !visivel);

  const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

  function criarBusca(id, rotulo, aoMudar) {
    const caixa = criar("div", { class: "busca" });
    const etiqueta = criar("label", { for: id }, rotulo);
    const campo = criar("input", { id, type: "search", autocomplete: "off", spellcheck: "false", enterkeyhint: "search" });
    const status = criar("p", { class: "busca-status", role: "status" });
    caixa.append(etiqueta, campo, status);
    campo.addEventListener("input", () => aoMudar(campo.value));
    campo.addEventListener("keydown", (evento) => {
      if (evento.key !== "Escape" || !campo.value) return;
      evento.preventDefault();
      campo.value = "";
      aoMudar("");
    });
    return { caixa, campo, status };
  }

  /* abre os blocos recolhidos que têm resultado e, depois, fecha só os que a busca abriu */
  const abertosPelaBusca = new Set();
  function ajustarRecolhivel(bloco, abrir) {
    if (abrir && !bloco.open) {
      bloco.open = true;
      abertosPelaBusca.add(bloco);
    } else if (!abrir && abertosPelaBusca.has(bloco)) {
      bloco.open = false;
      abertosPelaBusca.delete(bloco);
    }
  }

  /* ---------- menu do celular ---------- */
  function iniciarMenu() {
    const menu = $("#menu-principal");
    if (!menu || !menu.hidePopover) return;
    /* menu aberto ao girar a tela ficaria preso na camada de cima do layout largo */
    matchMedia("(min-width: 760px)").addEventListener("change", (evento) => {
      if (evento.matches && menu.matches(":popover-open")) menu.hidePopover();
    });
  }

  /* ---------- Pilotos: busca por piloto ou equipe nas três temporadas ---------- */
  function iniciarBuscaEquipes() {
    const listas = $$("ul.equipes");
    const subnav = $(".subnav");
    if (!listas.length || !subnav) return;

    const equipes = $$(".equipe").map((no) => ({
      no,
      nome: normalizar($("h3", no).textContent),
      pilotos: $$(".equipe-pilotos li", no).map((li) => ({ li, nome: normalizar($("span", li).lastChild.textContent) })),
    }));
    const secoes = $$("main > section.faixa");
    const recolhiveis = $$("details.recolhivel");
    /* durante a busca fica só o título de cada temporada e o que tem cartões de equipe */
    const apoio = $$("main > section.faixa > .container > *").filter((no) =>
      !no.matches(".faixa-cabeca, ul.equipes") && !$("ul.equipes", no));

    const filtrar = (valor) => {
      const termo = normalizar(valor);
      let total = 0;
      for (const equipe of equipes) {
        const porEquipe = termo !== "" && equipe.nome.includes(termo);
        let porPiloto = false;
        for (const piloto of equipe.pilotos) {
          const achou = termo !== "" && piloto.nome.includes(termo);
          piloto.li.classList.toggle("achado", achou);
          porPiloto ||= achou;
        }
        const visivel = termo === "" || porEquipe || porPiloto;
        mostrar(equipe.no, visivel);
        if (visivel) total += 1;
      }
      apoio.forEach((no) => mostrar(no, termo === ""));
      mostrar(subnav.parentElement, termo === "");
      $("main").classList.toggle("buscando", termo !== "");
      for (const bloco of recolhiveis) {
        if ($(".equipes", bloco)) ajustarRecolhivel(bloco, termo !== "" && !!$(".equipe:not(.js-oculto)", bloco));
      }
      for (const secao of secoes) {
        mostrar(secao, termo === "" || !!$(".equipe:not(.js-oculto)", secao));
      }

      busca.status.textContent = termo === "" ? ""
        : total === 0 ? `Nenhum piloto ou equipe com “${valor.trim()}”. Confira a grafia ou apague a busca.`
        : `${plural(total, "equipe encontrada", "equipes encontradas")}, somando as temporadas.`;

      const url = new URL(location.href);
      if (termo === "") url.searchParams.delete("busca");
      else url.searchParams.set("busca", valor.trim());
      try { history.replaceState(history.state, "", url); } catch { /* arquivo aberto direto do disco */ }
    };

    const busca = criarBusca("busca-equipes", "Buscar piloto ou equipe", filtrar);
    busca.caixa.classList.add("container");
    subnav.parentElement.before(busca.caixa);

    const inicial = new URLSearchParams(location.search).get("busca");
    if (inicial) {
      busca.campo.value = inicial;
      filtrar(inicial);
    }
  }

  /* ---------- Campeonato: filtro dentro de cada classificação de pilotos ---------- */
  function iniciarFiltroClassificacao() {
    $$("figure.grafico--pilotos").forEach((figura, indice) => {
      const linhas = $$(".g-lista > li, tbody > tr:not(.g-grupo-linha)", figura);
      if (linhas.length < 10) return;
      /* só nome e equipe entram na busca; posição e pontos ficam de fora */
      const textos = linhas.map((linha) =>
        normalizar($$(".g-titular, .g-detalhe", linha).map((no) => no.textContent).join(" ")));
      const grupos = $$("tbody > tr.g-grupo-linha", figura);

      const busca = criarBusca(`filtro-pilotos-${indice}`, "Filtrar por piloto ou equipe", (valor) => {
        const termo = normalizar(valor);
        let total = 0;
        linhas.forEach((linha, i) => {
          const visivel = textos[i].includes(termo);
          mostrar(linha, visivel);
          if (visivel) total += 1;
        });
        /* o título de cada grupo da tabela some junto com as linhas dele */
        for (const grupo of grupos) {
          let linha = grupo.nextElementSibling;
          let temLinha = false;
          while (linha && !linha.classList.contains("g-grupo-linha")) {
            temLinha ||= !linha.classList.contains("js-oculto");
            linha = linha.nextElementSibling;
          }
          mostrar(grupo, temLinha);
        }
        busca.status.textContent = termo === "" ? ""
          : total === 0 ? "Nenhum piloto com esse nome ou equipe nesta temporada."
          : `${plural(total, "piloto", "pilotos")} de ${linhas.length}.`;
      });
      $("figcaption", figura).after(busca.caixa);
    });
  }

  /* ---------- atalhos de temporada: ficam à mão e mostram onde você está ---------- */
  function iniciarSubnav() {
    const nav = $("main .subnav");
    if (!nav || !("IntersectionObserver" in window)) return;
    const faixa = nav.parentElement;
    const lista = $("ul", nav);
    const links = $$("a[href^='#']", nav);
    const secoes = links.map((a) => document.getElementById(a.hash.slice(1))).filter(Boolean);
    const raiz = document.documentElement;
    faixa.classList.add("subnav-fixa");

    /* âncoras e foco precisam parar abaixo do topo e dos atalhos */
    const medir = () => {
      /* escondida durante a busca: mantém a última medida */
      if (!faixa.offsetHeight) return;
      raiz.style.removeProperty("--topo-h");
      if (getComputedStyle(faixa).position !== "sticky") return;
      const topo = parseFloat(getComputedStyle(faixa).top) || 0;
      raiz.style.setProperty("--topo-h", `${Math.ceil(topo + faixa.offsetHeight + 8)}px`);
    };

    let atual = null;
    const marcar = () => {
      /* vale a última seção cujo começo já passou do primeiro terço da tela */
      const limite = innerHeight / 3;
      let nova = null;
      for (const secao of secoes) {
        const caixa = secao.getBoundingClientRect();
        if (caixa.height && caixa.top <= limite && caixa.bottom > limite) nova = secao.id;
      }
      if (nova === atual) return;
      atual = nova;
      for (const a of links) {
        if (a.hash === `#${nova}`) {
          a.setAttribute("aria-current", "true");
          /* em tela estreita, traz o atalho ativo para dentro da faixa */
          const destino = a.offsetLeft - (lista.clientWidth - a.offsetWidth) / 2;
          lista.scrollTo({ left: destino, behavior: "instant" });
        } else {
          a.removeAttribute("aria-current");
        }
      }
    };

    /* o observador avisa quando uma seção cruza a linha do terço; sem escutar cada rolagem */
    let observador;
    const observar = () => {
      observador?.disconnect();
      const acima = Math.round(innerHeight / 3);
      observador = new IntersectionObserver(marcar, { rootMargin: `-${acima}px 0px -${innerHeight - acima - 1}px 0px` });
      secoes.forEach((secao) => observador.observe(secao));
    };

    let espera;
    addEventListener("resize", () => {
      clearTimeout(espera);
      espera = setTimeout(() => { medir(); observar(); marcar(); }, 150);
    });
    medir();
    observar();

    /* o fundo da faixa só aparece quando ela gruda no topo; antes disso, segue o fundo da página */
    const sentinela = criar("div", { class: "subnav-sentinela", "aria-hidden": "true" });
    faixa.before(sentinela);
    const folga = parseFloat(getComputedStyle(faixa).top) || 0;
    new IntersectionObserver(([entrada]) => {
      faixa.classList.toggle("presa", !entrada.isIntersecting && entrada.boundingClientRect.top < folga + 1);
    }, { rootMargin: `-${Math.ceil(folga)}px 0px 0px 0px` }).observe(sentinela);

    /* link direto para uma temporada: repete o salto já com a altura certa */
    if (location.hash && secoes.some((s) => `#${s.id}` === location.hash)) {
      document.getElementById(location.hash.slice(1)).scrollIntoView({ behavior: "instant" });
    }
  }

  /* ---------- Início: pausar a faixa de etapas (conteúdo em movimento precisa de pausa) ---------- */
  function iniciarTicker() {
    const ticker = $(".ticker");
    if (!ticker) return;
    const botao = criar("button", { type: "button", class: "ticker-pausa" }, "Pausar");
    botao.setAttribute("aria-label", "Pausar a faixa de etapas");
    botao.addEventListener("click", () => {
      const parado = ticker.classList.toggle("ticker--parado");
      botao.textContent = parado ? "Continuar" : "Pausar";
      botao.setAttribute("aria-label", `${botao.textContent} a faixa de etapas`);
    });
    ticker.append(botao);
  }

  /* ---------- Início: contagem regressiva (só existe quando data.py tem a data da largada) ---------- */
  function iniciarContagem() {
    const contador = $(".cd[data-alvo]");
    if (!contador) return;
    const alvo = Date.parse(contador.dataset.alvo);
    if (Number.isNaN(alvo)) return;
    const LIMITES = [30, 24, 60, 60];
    const campos = ["d", "h", "m", "s"].map((chave) => $(`.cd-${chave}`, contador));
    const resumo = $(".cd-resumo");
    contador.hidden = false;

    const atualizar = () => {
      const resta = Math.max(0, Math.floor((alvo - Date.now()) / 1000));
      const partes = [resta / 86400, (resta / 3600) % 24, (resta / 60) % 60, resta % 60].map(Math.floor);
      campos.forEach((campo, i) => {
        const texto = String(partes[i]).padStart(2, "0");
        if (campo.textContent !== texto) campo.textContent = texto;
        /* barra de cada unidade: quanto falta (dias contam até 30) */
        campo.parentElement.style.setProperty("--p", Math.min(1, partes[i] / LIMITES[i]).toFixed(3));
      });
      const frase = resta === 0 ? "A temporada começou." : `Faltam cerca de ${plural(partes[0], "dia", "dias")}.`;
      if (resumo && resumo.textContent !== frase) resumo.textContent = frase;
      /* acerta o passo com a virada do segundo; para quando chega a zero */
      if (resta > 0) setTimeout(atualizar, 1000 - (Date.now() % 1000));
    };
    atualizar();
  }

  /* ---------- Contato: validação com mensagens claras, sem enviar nada ---------- */
  function iniciarFormulario() {
    const form = $("form.formulario");
    if (!form) return;
    const mensagens = {
      nome: { vazio: "Escreva seu nome." },
      email: { vazio: "Escreva seu e-mail.", formato: "Confira o e-mail. Exemplo de formato: nome@exemplo.com." },
      mensagem: { vazio: "Escreva sua mensagem." },
    };
    const campos = $$("input, textarea", form).map((campo) => {
      const erro = criar("p", { id: `erro-${campo.id}`, class: "campo-erro js-oculto" });
      campo.after(erro);
      return { campo, erro, tocado: false };
    });
    const resultado = criar("p", { class: "formulario-resultado", role: "status" });
    form.append(resultado);
    /* a validação do navegador continua valendo se este script não carregar */
    form.noValidate = true;

    const validar = ({ campo, erro }) => {
      const textos = mensagens[campo.id] || {};
      let mensagem = "";
      if (!campo.value.trim()) mensagem = textos.vazio || "Preencha este campo.";
      else if (!campo.validity.valid) mensagem = textos.formato || campo.validationMessage;
      erro.textContent = mensagem;
      mostrar(erro, !!mensagem);
      if (mensagem) {
        campo.setAttribute("aria-invalid", "true");
        campo.setAttribute("aria-describedby", erro.id);
      } else {
        campo.removeAttribute("aria-invalid");
        campo.removeAttribute("aria-describedby");
      }
      return !mensagem;
    };

    for (const item of campos) {
      item.campo.addEventListener("blur", () => {
        if (!item.campo.value) return;
        item.tocado = true;
        validar(item);
      });
      item.campo.addEventListener("input", () => {
        resultado.textContent = "";
        if (item.tocado) validar(item);
      });
    }

    form.addEventListener("submit", (evento) => {
      evento.preventDefault();
      const invalidos = campos.filter((item) => {
        item.tocado = true;
        return !validar(item);
      });
      if (invalidos.length) {
        resultado.textContent = "";
        invalidos[0].campo.focus();
        return;
      }
      form.reset();
      campos.forEach((item) => { item.tocado = false; });
      resultado.textContent = "Teste concluído: os campos estão corretos. Nada foi enviado.";
    });
  }

  /* ---------- Início: visualizador 3D (só carrega o Sketchfab quando a pessoa pede) ---------- */
  function iniciarVisor3d() {
    const visor = $(".visor3d[data-modelo]");
    const abrir = visor && $(".visor3d-abrir", visor);
    if (!abrir) return;
    abrir.addEventListener("click", (evento) => {
      evento.preventDefault();
      const quadro = criar("iframe", {
        title: "Modelo 3D de um carro Super Formula, de MattDoesBlender",
        src: `https://sketchfab.com/models/${visor.dataset.modelo}/embed?autostart=1&ui_theme=dark&dnt=1`,
        allow: "autoplay; fullscreen; xr-spatial-tracking",
        allowfullscreen: "",
        loading: "lazy",
      });
      quadro.addEventListener("load", () => visor.classList.remove("visor3d--carregando"));
      visor.replaceChildren(quadro);
      visor.classList.add("visor3d--aberto", "visor3d--carregando");
    });
  }

  /* ---------- luz que segue o cursor nos cartões ---------- */
  function iniciarBrilhoCartoes() {
    if (!matchMedia("(hover: hover)").matches) return;
    document.addEventListener("pointermove", (evento) => {
      const cartao = evento.target.closest?.(".temporada, .equipe, .arquivos li, .modelos li, .passos li, .skinpacks li, .destaque-equipes li, .historico > li, .regulamento > li");
      if (!cartao) return;
      const caixa = cartao.getBoundingClientRect();
      cartao.style.setProperty("--mx", `${evento.clientX - caixa.left}px`);
      cartao.style.setProperty("--my", `${evento.clientY - caixa.top}px`);
    }, { passive: true });
  }

  /* ---------- Início: abas Pilotos / Equipes na torre (sem JS, as duas listas aparecem) ---------- */
  function iniciarAbas() {
    $$(".torre-caixa").forEach((caixa, n) => {
      const paineis = $$(".torre-painel", caixa);
      if (paineis.length < 2) return;
      const barra = criar("div", { class: "abas", role: "tablist", "aria-label": "Classificação" });
      const botoes = paineis.map((painel, i) => {
        painel.id = `torre-${n}-${i}`;
        painel.setAttribute("role", "tabpanel");
        painel.setAttribute("aria-labelledby", `${painel.id}-aba`);
        const botao = criar("button", { type: "button", role: "tab", id: `${painel.id}-aba`, "aria-controls": painel.id }, painel.dataset.aba);
        barra.append(botao);
        return botao;
      });
      const escolher = (indice) => {
        botoes.forEach((botao, i) => {
          botao.setAttribute("aria-selected", String(i === indice));
          botao.tabIndex = i === indice ? 0 : -1;
          paineis[i].hidden = i !== indice;
        });
      };
      botoes.forEach((botao, i) => botao.addEventListener("click", () => escolher(i)));
      barra.addEventListener("keydown", (evento) => {
        const passo = { ArrowRight: 1, ArrowLeft: -1 }[evento.key];
        if (!passo) return;
        const proximo = (botoes.indexOf(document.activeElement) + passo + botoes.length) % botoes.length;
        escolher(proximo);
        botoes[proximo].focus();
      });
      caixa.classList.add("com-abas");
      caixa.prepend(barra);
      escolher(0);
    });
  }

  /* ---------- entrada na rolagem e números que contam ---------- */
  function contar(no) {
    const fim = Number(no.textContent);
    if (!Number.isFinite(fim)) return;
    const inicio = performance.now();
    const passo = (agora) => {
      const t = Math.min(1, Math.max(0, (agora - inicio) / 1100));
      no.textContent = String(Math.round(fim * (1 - (1 - t) ** 3)));
      if (t < 1) requestAnimationFrame(passo);
    };
    requestAnimationFrame(passo);
  }

  function iniciarRevelacao() {
    if (!("IntersectionObserver" in window) || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const alvos = $$(".faixa-cabeca, .nota, .destaque-equipes li, .temporada, .calendario:not(.calendario--trilho) > li, .calendario--trilho, .equipe, .arquivos li, .telemetria, .campeao, .torre-caixa, .podio, .historico > li, .regulamento > li, .grafico, .atalhos li, .garagem-grade, .elenco");
    const mostrado = (alvo) => {
      alvo.classList.add("visto");
      $$("[data-contar]", alvo).forEach(contar);
    };
    const observador = new IntersectionObserver((entradas) => {
      let ordem = 0;
      for (const { target, isIntersecting } of entradas) {
        if (!isIntersecting) continue;
        observador.unobserve(target);
        const atraso = Math.min(ordem++, 6) * 70;
        target.style.setProperty("--atraso", `${atraso}ms`);
        mostrado(target);
        /* terminada a entrada, o elemento volta a usar as próprias transições */
        setTimeout(() => target.classList.remove("revelar"), 800 + atraso);
      }
    }, { rootMargin: "0px 0px -6% 0px" });
    for (const alvo of alvos) {
      /* o que já está na tela ao abrir a página não pisca */
      if (alvo.getBoundingClientRect().top < innerHeight * 0.9) {
        mostrado(alvo);
        continue;
      }
      alvo.classList.add("revelar");
      observador.observe(alvo);
    }
    $$(".hero [data-contar]").forEach(contar);
  }

  /* uma falha em um recurso não derruba os outros */
  for (const iniciar of [iniciarMenu, iniciarBuscaEquipes, iniciarFiltroClassificacao, iniciarSubnav, iniciarTicker, iniciarContagem, iniciarVisor3d, iniciarBrilhoCartoes, iniciarFormulario, iniciarAbas, iniciarRevelacao]) {
    try { iniciar(); } catch (erro) { console.error(erro); }
  }
})();
