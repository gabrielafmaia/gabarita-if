const crudModalElement = document.getElementById("crud-modal");
const crudModal = crudModalElement ? bootstrap.Modal.getOrCreateInstance(crudModalElement) : null;

function atualizarSidebarAtivo() {
  const sidebar = document.getElementById("layoutSidenav_nav");
  if (!sidebar) return;

  const normalizarCaminho = (caminho) =>
    caminho.endsWith("/") ? caminho : `${caminho}/`;
  const caminhoAtual = normalizarCaminho(window.location.pathname);
  const links = Array.from(sidebar.querySelectorAll(".nav-link[href]"));
  let linkAtivo = null;
  let maiorCorrespondencia = -1;

  links.forEach((link) => {
    link.classList.remove("active");
    link.removeAttribute("aria-current");

    const href = link.getAttribute("href");
    if (!href || href.startsWith("#")) return;

    const url = new URL(href, window.location.origin);
    if (url.origin !== window.location.origin) return;

    const caminhoLink = normalizarCaminho(url.pathname);
    const corresponde =
      caminhoLink === caminhoAtual ||
      (link.dataset.navMatch !== "exact" && caminhoAtual.startsWith(caminhoLink));

    if (corresponde && caminhoLink.length > maiorCorrespondencia) {
      linkAtivo = link;
      maiorCorrespondencia = caminhoLink.length;
    }
  });

  if (!linkAtivo) return;

  linkAtivo.classList.add("active");
  linkAtivo.setAttribute("aria-current", "page");

  const submenu = linkAtivo.closest(".collapse");
  if (submenu) {
    submenu.classList.add("show");
    const alternador = sidebar.querySelector(`[data-bs-target="#${submenu.id}"]`);
    alternador?.classList.remove("collapsed");
    alternador?.setAttribute("aria-expanded", "true");
  }
}

function inicializarAlternadoresDeSenha(container) {
  if (!container) return;

  const campos = [];
  if (container.matches?.('#registration input[type="password"]')) {
    campos.push(container);
  }
  container
    .querySelectorAll?.('#registration input[type="password"]')
    .forEach((campo) => campos.push(campo));

  campos.forEach((campo) => {
    if (campo.dataset.passwordToggleInitialized) return;

    const wrapper = document.createElement("div");
    wrapper.className = "password-input-wrapper";
    campo.parentNode.insertBefore(wrapper, campo);
    wrapper.append(campo);

    const botao = document.createElement("button");
    botao.type = "button";
    botao.className = "password-visibility-toggle";
    botao.setAttribute("aria-label", "Mostrar senha");
    botao.setAttribute("aria-pressed", "false");

    const icone = document.createElement("i");
    icone.className = "fa-solid fa-eye";
    icone.setAttribute("aria-hidden", "true");
    botao.append(icone);
    wrapper.append(botao);

    botao.addEventListener("click", () => {
      const mostrarSenha = campo.type === "password";
      campo.type = mostrarSenha ? "text" : "password";
      icone.classList.toggle("fa-eye", !mostrarSenha);
      icone.classList.toggle("fa-eye-slash", mostrarSenha);
      botao.setAttribute("aria-label", mostrarSenha ? "Ocultar senha" : "Mostrar senha");
      botao.setAttribute("aria-pressed", String(mostrarSenha));
    });

    campo.dataset.passwordToggleInitialized = "true";
  });
}

atualizarSidebarAtivo();
document.body.addEventListener("htmx:pushedIntoHistory", atualizarSidebarAtivo);
document.body.addEventListener("htmx:historyRestore", atualizarSidebarAtivo);

document.addEventListener("click", function (event) {
  const botao = event.target.closest?.(".alternativa-cortar");
  if (!botao) return;

  event.preventDefault();
  event.stopPropagation();

  const alternativa = botao.closest(".alternativa-container");
  if (!alternativa) return;

  const eliminada = alternativa.classList.toggle("alternativa-eliminada");
  const acao = eliminada ? "Restaurar" : "Eliminar";
  botao.setAttribute("aria-pressed", String(eliminada));
  botao.setAttribute("aria-label", `${acao} alternativa ${botao.dataset.alternativa}`);
  botao.title = `${acao} alternativa`;
  const radio = alternativa.querySelector('input[type="radio"]');
  if (radio) {
    if (eliminada) radio.checked = false;
    radio.disabled = eliminada;
  }
});

document.body.addEventListener("htmx:beforeRequest", function (event) {
  const form = event.detail.elt?.closest?.("form[data-close-modal-before-navigation]");
  if (!form) return;

  const modal = form.closest(".modal.show");
  if (!modal) return;

  event.preventDefault();
  // Wait for Bootstrap to remove the backdrop before HTMX swaps the page content.
  modal.addEventListener(
    "hidden.bs.modal",
    function () {
      bootstrap.Modal.getInstance(modal)?.dispose();
      htmx.trigger(form, "submit");
    },
    { once: true }
  );
  bootstrap.Modal.getOrCreateInstance(modal).hide();
});

// HTMX replaces the modal contents while TinyMCE keeps its instances alive.
// Remove editors before their textareas leave the DOM so a later form with the
// same field IDs can be initialized cleanly.
document.body.addEventListener("htmx:beforeSwap", function (event) {
  const target = event.detail.target;
  if (target?.id !== "modal-body" || !window.tinymce) return;

  target.querySelectorAll("textarea.tinymce").forEach((textarea) => {
    const editor = tinymce.get(textarea.id);
    if (editor) tinymce.remove(editor);
  });
});

function inicializarTinyMCE(container) {
  if (!window.tinymce || !container) return;

  container.querySelectorAll("textarea.tinymce[data-mce-conf]").forEach((textarea) => {
    if (tinymce.get(textarea.id)) return;

    const config = JSON.parse(textarea.dataset.mceConf);
    delete config.selector;
    config.target = textarea;
    tinymce.init(config).then((editors) => {
      const editor = editors.find((instance) => instance.getElement() === textarea);
      if (editor && textarea.isConnected) {
        // Keep the source field available for form submission, but never show
        // it alongside TinyMCE's editing surface.
        textarea.style.display = "none";
      }
    });
  });
}

crudModalElement?.addEventListener("shown.bs.modal", function () {
  inicializarTinyMCE(crudModalElement.querySelector("#modal-body"));
  inicializarTomSelect(crudModalElement.querySelector("#modal-body"));
});

document.body.addEventListener("htmx:afterSwap", function (event) {
  const targetId = event.detail.target?.id;

  if (targetId === "modal-body") {
    const modalWasAlreadyOpen = crudModalElement?.classList.contains("show");
    const saveButton = document.getElementById("crud-save");
    const form = event.detail.target.querySelector("form#crud-form");
    saveButton?.classList.toggle("d-none", !form);

    if (event.detail.elt?.matches("[hx-get]") && crudModal) {
      const title = event.detail.elt.dataset?.modalTitle;
      if (title) {
        document.querySelector("#crud-modal .modal-title").textContent = title;
      }

      crudModal.show();
    }

    // On swaps inside an already open modal, Bootstrap won't emit shown again.
    if (modalWasAlreadyOpen) {
      requestAnimationFrame(() => inicializarTinyMCE(event.detail.target));
    }

    inicializarAssuntosDosBlocos(event.detail.target);
    atualizarResumoCaderno();
  }

  if (targetId === "containerBlocos" || targetId === "blocosQuestoes") {
    inicializarAssuntosDosBlocos(event.detail.target);
    atualizarResumoCaderno();
  }
});

document.body.addEventListener("crudSaved", function () {
  document.querySelectorAll(".modal.show").forEach((element) => {
    bootstrap.Modal.getOrCreateInstance(element).hide();
  });
});

crudModalElement?.addEventListener("hidden.bs.modal", function () {
  document.body.classList.remove("modal-open");
  document.body.style.removeProperty("padding-right");
  document.querySelectorAll(".modal-backdrop").forEach((backdrop) => backdrop.remove());
});

window.addEventListener("DOMContentLoaded", () => {
  inicializarAlternadoresDeSenha(document);
  inicializarTinyMCE(document);
  inicializarEstudoSemanal(document);
  inicializarGraficosDesempenho(document);

  const sidebarToggle = document.body.querySelector("#sidebarToggle");
  if (sidebarToggle) {
    sidebarToggle.addEventListener("click", (event) => {
      event.preventDefault();
      document.body.classList.toggle("sb-sidenav-toggled");
      localStorage.setItem("sb|sidebar-toggle", document.body.classList.contains("sb-sidenav-toggled"));
    });
  }

  inicializarAssuntosDosBlocos(document);
  inicializarFiltrosDeAssunto(document);
  inicializarTomSelect(document);
});

document.body.addEventListener("htmx:load", function (event) {
  inicializarAssuntosDosBlocos(event.detail.elt);
  inicializarFiltrosDeAssunto(event.detail.elt);
  inicializarTomSelect(event.detail.elt);
  inicializarEstudoSemanal(event.detail.elt);
  inicializarGraficosDesempenho(event.detail.elt);
});

document.body.addEventListener("htmx:historyRestore", function () {
  inicializarEstudoSemanal(document);
  inicializarGraficosDesempenho(document);
});

document.body.addEventListener("htmx:beforeSwap", function (event) {
  destruirEstudoSemanal(event.detail.target);
  destruirGraficosDesempenho(event.detail.target);
});

document.body.addEventListener("htmx:beforeCleanupElement", function (event) {
  const element = event.detail.elt;
  const selects = [];
  if (element?.matches?.("select")) selects.push(element);
  element?.querySelectorAll?.("select").forEach((select) => selects.push(select));

  selects.forEach((select) => {
    if (select.tomselect) select.tomselect.destroy();
  });
});

const tomSelectFiltros = {
  id_disciplina: {
    placeholder: "Selecione uma ou mais disciplinas",
  },
  id_assunto: {
    placeholder: "Selecione um ou mais assuntos",
  },
  id_ano: {
    placeholder: "Selecione um ou mais anos",
  },
  id_fonte: {
    placeholder: "Selecione uma ou mais fontes",
  },
  id_dificuldade: {
    placeholder: "Selecione uma ou mais dificuldades",
  },
  id_status: {
    placeholder: "Selecione um ou mais status",
  },
};

function atualizarAssuntosTomSelect(disciplina, assunto) {
  const disciplinaSelect = disciplina?.tomselect;
  const assuntoSelect = assunto?.tomselect;
  if (!disciplinaSelect || !assuntoSelect) return;

  const disciplinasSelecionadas = new Set(
    disciplinaSelect.items.map((id) => String(id))
  );
  const opcoesAssunto = Array.from(assunto.options).filter(
    (option) => option.value
  );

  if (!disciplinasSelecionadas.size) {
    assuntoSelect.clear(true);
    assuntoSelect.clearOptions();
    assuntoSelect.disable();
    return;
  }

  const opcoesValidas = new Set(
    opcoesAssunto
      .filter((option) => disciplinasSelecionadas.has(option.dataset.disciplinaId))
      .map((option) => option.value)
  );

  assuntoSelect.items.slice().forEach((id) => {
    if (!opcoesValidas.has(String(id))) assuntoSelect.removeItem(id, true);
  });

  opcoesAssunto.forEach((option) => {
    if (!opcoesValidas.has(option.value)) {
      assuntoSelect.removeOption(option.value, true);
    }
  });

  assuntoSelect.enable();
  assuntoSelect.refreshOptions(false);
}

const tomSelectCamposModal = {
  id_disciplina: {
    placeholder: "Selecione uma disciplina",
  },
  id_assunto: {
    placeholder: "Selecione um ou mais assuntos",
  },
  id_dificuldade: {
    placeholder: "Selecione uma dificuldade",
  },
  id_fonte: {
    placeholder: "Selecione uma fonte",
  },
  id_tipo: {
    placeholder: "Selecione um tipo de avaliação",
  },
};

function obterConfiguracaoTomSelect(select) {
  const configuracoesDoCampo = select.closest("#filtros-wrapper")
    ? tomSelectFiltros[select.id]
    : select.closest("#crud-modal")
      ? tomSelectCamposModal[select.id]
      : null;
  const opcaoVazia = Array.from(select.options).find((option) => !option.value);

  return {
    placeholder:
      configuracoesDoCampo?.placeholder ||
      select.dataset.placeholder ||
      opcaoVazia?.textContent.trim() ||
      "Selecione uma opção",
    maxItems: select.multiple ? null : 1,
  };
}

function inicializarTomSelect(container) {
  if (!container || !window.TomSelect) return;

  const selects = [];
  if (container.matches?.("select")) selects.push(container);
  container.querySelectorAll?.("select").forEach((select) => selects.push(select));

  selects.forEach((select) => {
    if (select.tomselect) return;

    const configuracao = obterConfiguracaoTomSelect(select);
    new TomSelect(select, {
      plugins: {
        remove_button: {
          title: "Remover esta opção",
        },
      },
      maxItems: configuracao.maxItems,
      placeholder: configuracao.placeholder,
      hidePlaceholder: true,
      hideSelected: true,
      searchField: ["text"],
      create: false,
      render: {
        item: (data, escape) => `<div>${escape(data.text)}</div>`,
        option: (data, escape) => `<div>${escape(data.text)}</div>`,
        no_results: () => '<div class="no-results">Nenhuma opção encontrada</div>',
      },
    });
  });

  const disciplina = document.querySelector("#filtros-wrapper #id_disciplina");
  const assunto = document.querySelector("#filtros-wrapper #id_assunto");
  if (disciplina && assunto) atualizarAssuntosTomSelect(disciplina, assunto);
}

function obterContainerBlocos() {
  return document.getElementById("containerBlocos") || document.getElementById("blocosQuestoes");
}

function atualizarOpcoesAssunto(disciplina, assunto, textoOpcaoVazia) {
  const valorDisciplina = disciplina.tomselect
    ? disciplina.tomselect.getValue()
    : disciplina.value;
  const disciplinaId = Array.isArray(valorDisciplina)
    ? String(valorDisciplina[0] || "")
    : String(valorDisciplina || "");
  const valorAssunto = assunto.tomselect
    ? assunto.tomselect.getValue()
    : assunto.value;
  const assuntosSelecionados = (
    Array.isArray(valorAssunto)
      ? valorAssunto
      : assunto.multiple
        ? Array.from(assunto.selectedOptions, (option) => option.value)
        : [valorAssunto]
  )
    .filter(Boolean)
    .map(String);
  if (!assunto._opcoesAssunto) {
    assunto._opcoesAssunto = Array.from(assunto.options).map((opcao) => ({
      value: opcao.value,
      text: opcao.text,
      disciplinaId: opcao.dataset.disciplinaId,
    }));
  }
  const opcoesAssunto = assunto._opcoesAssunto;
  const opcoesValidas = opcoesAssunto.filter(
    (opcao) => opcao.value && opcao.disciplinaId === disciplinaId
  );
  const assuntosValidosSelecionados = assuntosSelecionados.filter((assuntoId) =>
    opcoesValidas.some((opcao) => opcao.value === assuntoId)
  );

  if (assunto.tomselect) {
    const assuntoSelect = assunto.tomselect;
    const placeholder = disciplinaId
      ? textoOpcaoVazia
      : "Selecione um ou mais assuntos";
    assuntoSelect.clear(true);
    assuntoSelect.clearOptions();
    Array.from(assunto.options).forEach((option) => {
      if (option.value) option.remove();
    });
    assuntoSelect.addOptions(
      opcoesValidas.map((opcao) => ({
        value: opcao.value,
        text: opcao.text,
        disciplinaId: opcao.disciplinaId,
      }))
    );
    assuntoSelect.settings.placeholder = placeholder;
    assuntoSelect.control_input.placeholder = placeholder;
    if (disciplinaId) assuntoSelect.enable();
    else assuntoSelect.disable();
    if (assuntosValidosSelecionados.length) {
      assuntoSelect.setValue(
        assunto.multiple ? assuntosValidosSelecionados : assuntosValidosSelecionados[0],
        true
      );
    }
    assuntoSelect.refreshOptions(false);
    return;
  }

  assunto.replaceChildren();

  const opcaoVazia = document.createElement("option");
  opcaoVazia.value = "";
  opcaoVazia.textContent = disciplinaId ? textoOpcaoVazia : "Selecione um ou mais assuntos";
  assunto.append(opcaoVazia);

  opcoesValidas.forEach((opcao) => {
    const elemento = document.createElement("option");
    elemento.value = opcao.value;
    elemento.textContent = opcao.text;
    elemento.dataset.disciplinaId = opcao.disciplinaId;
    assunto.append(elemento);
  });

  assunto.disabled = !disciplinaId;
  if (assunto.multiple) {
    const selecionados = new Set(assuntosValidosSelecionados);
    Array.from(assunto.options).forEach((option) => {
      option.selected = selecionados.has(option.value);
    });
  } else {
    assunto.value = assuntosValidosSelecionados[0] || "";
  }
}

function inicializarFiltrosDeAssunto(container) {
  if (!container) return;

  const formularios = new Set();
  if (container.matches?.("form")) formularios.add(container);
  const formularioPai = container.closest?.("form");
  if (formularioPai) formularios.add(formularioPai);
  container.querySelectorAll?.("form").forEach((formulario) => formularios.add(formulario));

  formularios.forEach((formulario) => {
    const disciplina = formulario.querySelector("#id_disciplina");
    const assunto = formulario.querySelector("#id_assunto");
    if (disciplina && assunto && !disciplina.hasAttribute("data-htmx-assuntos")) {
      atualizarOpcoesAssunto(disciplina, assunto, "---------");
    }
  });
}

function atualizarAssuntosDoBloco(bloco) {
  const disciplina = bloco?.querySelector(".disciplina-select");
  const assunto = bloco?.querySelector(".assunto-select");
  if (!disciplina || !assunto) return;

  atualizarOpcoesAssunto(disciplina, assunto, "Todos");
}

function inicializarAssuntosDosBlocos(container) {
  if (!container) return;

  const blocos = [];
  if (container.matches?.(".bloco-item")) blocos.push(container);
  container.querySelectorAll?.(".bloco-item").forEach((bloco) => blocos.push(bloco));
  blocos.forEach(atualizarAssuntosDoBloco);
}

document.addEventListener("change", function (event) {
  if (event.target.matches("#id_disciplina")) {
    if (event.target.hasAttribute("data-htmx-assuntos")) return;

    const formulario = event.target.closest("form");
    const assunto = formulario?.querySelector("#id_assunto");
    if (assunto) atualizarOpcoesAssunto(event.target, assunto, "---------");
    return;
  }

  if (event.target.matches(".disciplina-select")) {
    atualizarAssuntosDoBloco(event.target.closest(".bloco-item"));
  }
});

document.addEventListener(
  "change",
  function (event) {
    if (!event.target.matches("#filtros-wrapper #id_disciplina")) return;

    const assunto = document.querySelector("#filtros-wrapper #id_assunto");
    if (assunto) atualizarAssuntosTomSelect(event.target, assunto);
  },
  true
);

document.addEventListener(
  "change",
  function (event) {
    if (!event.target.matches("#crud-form #id_disciplina[data-htmx-assuntos]")) return;

    const assunto = event.target.form?.querySelector("#id_assunto");
    if (!assunto?.tomselect) return;

    assunto.tomselect.clear(true);
    assunto.tomselect.clearOptions();
    assunto.tomselect.disable();
  },
  true
);

document.addEventListener("submit", function (event) {
  if (!event.target.matches("#crud-form")) return;
  inicializarAssuntosDosBlocos(event.target);
  event.target.querySelectorAll(".assunto-select").forEach((assunto) => {
    if (assunto.tomselect) assunto.tomselect.enable();
    else assunto.disabled = false;
  });
});

document.body.addEventListener("htmx:configRequest", function (event) {
  const botao = event.detail.elt;
  if (!botao?.matches("#btnAdicionarBloco, #adicionarBloco")) return;

  const container = obterContainerBlocos();
  if (!container) return;

  event.detail.parameters.index = container.querySelectorAll(".bloco-item").length;
});

document.addEventListener("click", function (event) {
  const btnPdf = event.target.closest?.("#btn-pdf");
  if (btnPdf) {
    event.preventDefault();

    const assunto = btnPdf.closest("form")?.querySelector("#id_assunto");
    if (!assunto || !assunto.value) {
      window.gabaritaToast?.error("Selecione um assunto antes de baixar o PDF!");
      return;
    }

    const form = btnPdf.closest("form");
    const params = new URLSearchParams(new FormData(form));
    const pdfUrl = new URL(btnPdf.href, window.location.origin);
    pdfUrl.search = params.toString();
    window.open(pdfUrl.toString(), "_blank");
    return;
  }

  const botao = event.target.closest("[data-acao='remover-bloco']");
  if (!botao) return;

  const bloco = botao.closest(".bloco-item");
  if (!bloco) return;

  const container = document.getElementById("containerBlocos");
  if (!container) return;

  const blocos = container.querySelectorAll(".bloco-item");
  if (blocos.length <= 1) return;

  bloco.remove();

  container.querySelectorAll(".bloco-item").forEach(function (b, i) {
    b.dataset.index = i;

    const titulo = b.querySelector(".titulo-bloco");
    if (titulo) titulo.textContent = "BLOCO " + (i + 1);

    const disciplinaSelect = b.querySelector(".disciplina-select");
    if (disciplinaSelect) {
      disciplinaSelect.name = `blocos[${i}][disciplina]`;
      disciplinaSelect.id = `disciplina_${i}`;
      const lbl = b.querySelector(`label[for]`);
      if (lbl && lbl.getAttribute("for") && lbl.getAttribute("for").toLowerCase().includes("disciplina")) {
        lbl.setAttribute("for", `disciplina_${i}`);
      }
    }

    const assuntoSelect = b.querySelector(".assunto-select");
    if (assuntoSelect) {
      assuntoSelect.name = `blocos[${i}][assuntos]`;
      assuntoSelect.id = `assunto_${i}`;
      const lblA = b.querySelectorAll(`label[for]`);
      lblA.forEach(function (l) {
        if (l.getAttribute("for") && l.getAttribute("for").toLowerCase().includes("assunto")) {
          l.setAttribute("for", `assunto_${i}`);
        }
      });
    }

    // Quantidade
    const inputQtd = b.querySelector(".input-qtd");
    if (inputQtd) {
      inputQtd.name = `blocos[${i}][quantidade]`;
    }
    const inputAno = b.querySelector("input[name$='[ano]']");
    if (inputAno) inputAno.name = `blocos[${i}][ano]`;
  });

  atualizarResumoCaderno();
});

document.addEventListener("click", function (event) {
  const mais = event.target.closest(".btn-qtd-plus");
  const menos = event.target.closest(".btn-qtd-minus");
  if (!mais && !menos) return;

  const input = event.target.closest(".input-group")?.querySelector(".input-qtd");
  if (!input) return;

  let valor = Number(input.value) || 0;
  if (mais) valor++;
  if (menos) valor--;
  if (valor < 0) valor = 0;
  if (valor > 100) valor = 100;

  input.value = valor;
  atualizarResumoCaderno();
});

function atualizarResumoCaderno() {
  const container = document.getElementById("containerBlocos");
  if (!container) return;

  const blocos = container.querySelectorAll(".bloco-item");
  const total = Array.from(blocos).reduce(function (soma, bloco) {
    const input = bloco.querySelector(".input-qtd");
    return soma + (Number(input?.value) || 0);
  }, 0);

  const totalEl = document.getElementById("resumoTotal");
  const blocosEl = document.getElementById("resumoBlocos");

  if (totalEl) totalEl.textContent = total;
  if (blocosEl) blocosEl.textContent = blocos.length + " Bloco(s)";
}

function carregarChartJS() {
  if (window.Chart) return Promise.resolve();
  if (window.gabaritaChartJsPromise) return window.gabaritaChartJsPromise;

  window.gabaritaChartJsPromise = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js";
    script.onload = () => {
      if (window.Chart) {
        resolve();
      } else {
        window.gabaritaChartJsPromise = null;
        reject(new Error("Chart.js indisponível."));
      }
    };
    script.onerror = () => {
      window.gabaritaChartJsPromise = null;
      script.remove();
      reject(new Error("Não foi possível carregar o Chart.js."));
    };
    document.head.appendChild(script);
  });

  return window.gabaritaChartJsPromise;
}

function dataNoInicioDaSemana(dataISO) {
  const data = new Date(`${dataISO}T00:00:00Z`);
  const deslocamento = (data.getUTCDay() + 6) % 7;
  data.setUTCDate(data.getUTCDate() - deslocamento);
  return data.toISOString().slice(0, 10);
}

function adicionarDias(dataISO, quantidade) {
  const data = new Date(`${dataISO}T00:00:00Z`);
  data.setUTCDate(data.getUTCDate() + quantidade);
  return data.toISOString().slice(0, 10);
}

function rotuloData(dataISO, comAno = false) {
  const [ano, mes, dia] = dataISO.split("-");
  return comAno ? `${dia}/${mes}/${ano}` : `${dia}/${mes}`;
}

function atualizarNavegacaoEstudoSemanal(state) {
  state.botaoAnterior.disabled =
    state.carregando || state.semanaAtual <= state.primeiraSemana;
  state.botaoProxima.disabled =
    state.carregando || state.semanaAtual >= state.semanaCorrente;
}

function dadosDaSemanaEstudoSemanal(state, inicioSemana) {
  const diasDaSemana = ["SEG", "TER", "QUA", "QUI", "SEX", "SÁB", "DOM"];
  return diasDaSemana.map((rotulo, indice) => {
    const data = adicionarDias(inicioSemana, indice);
    const resposta = state.respostasPorData.get(data);
    const total = resposta?.total || 0;
    const acertos = resposta?.correct || 0;
    return {
      date: data,
      date_label: resposta?.date_label || rotuloData(data, true),
      label: rotulo,
      total,
      correct: acertos,
      percentage: total ? Math.round((acertos / total) * 1000) / 10 : null,
    };
  });
}

function desenharEstudoSemanal(state) {
  const dias = dadosDaSemanaEstudoSemanal(state, state.semanaAtual);
  const canvas = state.root.querySelector("[data-weekly-chart]");
  state.dias = dias;
  state.root.querySelector("[data-week-label]").textContent =
    `${rotuloData(dias[0].date)} ~ ${rotuloData(dias[6].date)}`;
  state.root.querySelector("[data-weekly-empty]").hidden =
    dias.some((dia) => dia.total > 0);

  const dados = {
    labels: dias.map((dia) => dia.label),
    datasets: [
      {
        type: "bar",
        label: "Questões respondidas",
        data: dias.map((dia) => dia.total),
        yAxisID: "yQuestions",
        backgroundColor: "#4cc49e",
        borderColor: "#4cc49e",
        borderWidth: 1,
        borderRadius: 5,
        maxBarThickness: 34,
        order: 2,
      },
      {
        type: "line",
        label: "Percentual de acertos",
        data: dias.map((dia) => dia.percentage),
        yAxisID: "yPercent",
        borderColor: "#423f75",
        backgroundColor: "#423f75",
        pointBackgroundColor: "#423f75",
        pointBorderColor: "#ffffff",
        pointBorderWidth: 2,
        pointRadius: 4,
        pointHoverRadius: 6,
        pointHitRadius: 10,
        tension: 0.25,
        spanGaps: false,
        order: 1,
      },
    ],
  };

  if (!window.Chart) return;

  if (state.chart) {
    state.chart.data = dados;
    state.chart.update();
    return;
  }

  const chartExistente = window.Chart.getChart(canvas);
  if (chartExistente) chartExistente.destroy();

  state.chart = new window.Chart(canvas, {
    type: "bar",
    data: dados,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "nearest", intersect: true },
      plugins: {
        legend: {
          position: "bottom",
          align: "center",
          labels: { usePointStyle: true, boxWidth: 8 },
        },
        tooltip: {
          callbacks: {
            title(items) {
              return state.dias[items[0].dataIndex].date_label;
            },
            label(context) {
              const dia = state.dias[context.dataIndex];
              const percentual =
                dia.percentage === null
                  ? "—"
                  : `${dia.percentage.toLocaleString("pt-BR", { maximumFractionDigits: 1 })}%`;
              if (context.dataset.type === "line") {
                return `Percentual de acertos: ${percentual}`;
              }
              return `Questões respondidas: ${dia.total}`;
            },
          },
        },
      },
      scales: {
        x: {
          grid: { display: false },
          ticks: { color: "#6c757d" },
        },
        yQuestions: {
          type: "linear",
          position: "left",
          beginAtZero: true,
          ticks: { precision: 0, color: "#6c757d" },
          title: { display: true, text: "Questões" },
          grid: { color: "rgba(108, 117, 125, 0.18)", borderDash: [3, 4] },
        },
        yPercent: {
          type: "linear",
          position: "right",
          min: 0,
          max: 100,
          ticks: {
            color: "#423f75",
            callback(value) {
              return `${value}%`;
            },
          },
          title: { display: true, text: "Acertos", color: "#423f75" },
          grid: { drawOnChartArea: false },
        },
      },
    },
  });
}

function atualizarEstudoSemanal(state) {
  state.carregando = true;
  state.root.setAttribute("aria-busy", "true");
  state.erro.hidden = true;
  atualizarNavegacaoEstudoSemanal(state);
  desenharEstudoSemanal(state);

  carregarChartJS()
    .then(() => {
      if (state.destruido) return;
      if (!state.chart) desenharEstudoSemanal(state);
    })
    .catch((erro) => {
      if (!state.destruido) {
        state.erro.textContent = erro.message;
        state.erro.hidden = false;
      }
    })
    .finally(() => {
      if (state.destruido) return;
      state.carregando = false;
      state.root.setAttribute("aria-busy", "false");
      atualizarNavegacaoEstudoSemanal(state);
    });
}

function inicializarEstudoSemanal(elemento) {
  if (!elemento) return;
  const cartoes = [];
  if (elemento.matches?.("[data-weekly-study]")) cartoes.push(elemento);
  elemento.querySelectorAll?.("[data-weekly-study]").forEach((cartao) => cartoes.push(cartao));

  cartoes.forEach((root) => {
    if (root.__estudoSemanal) return;

    const dados = document.getElementById("dados-estudo-semanal");
    const respostas = dados ? JSON.parse(dados.textContent) : [];
    const semanaCorrente = root.dataset.currentWeek;
    const primeiraSemana = respostas.length
      ? dataNoInicioDaSemana(respostas[0].date)
      : semanaCorrente;
    const state = {
      root,
      chart: null,
      dias: [],
      semanaAtual: semanaCorrente,
      semanaCorrente,
      primeiraSemana,
      respostasPorData: new Map(respostas.map((resposta) => [resposta.date, resposta])),
      carregando: false,
      destruido: false,
      botaoAnterior: root.querySelector("[data-week-previous]"),
      botaoProxima: root.querySelector("[data-week-next]"),
      erro: root.querySelector("[data-weekly-error]"),
    };
    root.__estudoSemanal = state;
    state.botaoAnterior.addEventListener("click", () => {
      if (state.semanaAtual <= state.primeiraSemana) return;
      state.semanaAtual = adicionarDias(state.semanaAtual, -7);
      atualizarEstudoSemanal(state);
    });
    state.botaoProxima.addEventListener("click", () => {
      if (state.semanaAtual >= state.semanaCorrente) return;
      state.semanaAtual = adicionarDias(state.semanaAtual, 7);
      atualizarEstudoSemanal(state);
    });
    atualizarEstudoSemanal(state);
  });
}

function destruirEstudoSemanal(elemento) {
  if (!elemento) return;
  const cartoes = [];
  if (elemento.matches?.("[data-weekly-study]")) cartoes.push(elemento);
  elemento.querySelectorAll?.("[data-weekly-study]").forEach((cartao) => cartoes.push(cartao));
  cartoes.forEach((root) => {
    const state = root.__estudoSemanal;
    if (!state) return;
    state.destruido = true;
    if (state.chart) state.chart.destroy();
    delete root.__estudoSemanal;
  });
}

function lerDadosGrafico(id) {
  const elemento = document.getElementById(id);
  return elemento ? JSON.parse(elemento.textContent) : [];
}

function iniciarGraficoDesempenho(canvas, config) {
  const graficoExistente = window.Chart.getChart(canvas);
  if (graficoExistente) graficoExistente.destroy();
  new window.Chart(canvas, config);
}

function configurarGraficosDesempenho() {
  const acertosErros = lerDadosGrafico("dados-acertos-erros");
  const total = acertosErros.reduce((soma, valor) => soma + valor, 0);
  const acertosErrosCanvas = document.getElementById("acertosErrosChart");
  if (acertosErrosCanvas?.__gabaritaChartPending) {
    iniciarGraficoDesempenho(acertosErrosCanvas, {
      type: "doughnut",
      data: {
        labels: ["Acertos", "Erros"],
        datasets: [
          {
            data: acertosErros,
            backgroundColor: ["#4cc49e", "#ff7a71"],
            borderColor: ["#4cc49e", "#ff7a71"],
            borderWidth: 1,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: "bottom" },
          tooltip: {
            callbacks: {
              label(context) {
                const valor = context.raw || 0;
                const percentual = total ? Math.round((valor / total) * 100) : 0;
                return `${context.label || ""}: ${valor} (${percentual}%)`;
              },
            },
          },
        },
        cutout: "60%",
      },
    });
    acertosErrosCanvas.__gabaritaChartPending = false;
  }

  const avaliacoes = lerDadosGrafico("dados-avaliacoes");
  const avaliacoesCanvas = document.getElementById("desempenhoAvaliacoesChart");
  if (avaliacoes.length && avaliacoesCanvas?.__gabaritaChartPending) {
    iniciarGraficoDesempenho(avaliacoesCanvas, {
      type: "line",
      data: {
        labels: avaliacoes.map((avaliacao) => avaliacao.data),
        datasets: [
          {
            label: "Percentual de acertos",
            data: avaliacoes.map((avaliacao) => avaliacao.percentual),
            borderColor: "#4cc49e",
            backgroundColor: "#4cc49e",
            pointBackgroundColor: "#4cc49e",
            pointBorderColor: "#4cc49e",
            pointRadius: 5,
            pointHoverRadius: 7,
            pointHitRadius: 10,
            tension: 0.25,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          tooltip: {
            callbacks: {
              title(items) {
                const avaliacao = avaliacoes[items[0].dataIndex];
                return `${avaliacao.titulo} ${avaliacao.ano}`;
              },
              label(context) {
                const avaliacao = avaliacoes[context.dataIndex];
                return [
                  `Percentual de acertos: ${avaliacao.percentual}%`,
                  `Número de acertos: ${avaliacao.acertos}`,
                ];
              },
            },
          },
        },
        scales: {
          y: {
            min: 0,
            max: 100,
            title: { display: true, text: "Percentual de acertos" },
            ticks: {
              callback(value) {
                return `${value}%`;
              },
            },
          },
          x: {
            title: { display: true, text: "Data da avaliação" },
          },
        },
        onClick(event, elements, chart) {
          if (!elements.length) {
            chart.setActiveElements([]);
            chart.tooltip.setActiveElements([], { x: event.x, y: event.y });
            chart.update();
            return;
          }

          const { datasetIndex, index } = elements[0];
          const elementoAtivo = { datasetIndex, index };
          const ponto = chart.getDatasetMeta(datasetIndex).data[index];
          chart.setActiveElements([elementoAtivo]);
          chart.tooltip.setActiveElements([elementoAtivo], ponto.getCenterPoint());
          chart.update();
        },
      },
    });
    avaliacoesCanvas.__gabaritaChartPending = false;
  }

  const questoesPorDia = lerDadosGrafico("dados-questoes-dia");
  const questoesPorDiaCanvas = document.getElementById("questoesPorDiaChart");
  if (questoesPorDia.length && questoesPorDiaCanvas?.__gabaritaChartPending) {
    iniciarGraficoDesempenho(questoesPorDiaCanvas, {
      type: "bar",
      data: {
        labels: questoesPorDia.map((dia) => dia.rotulo),
        datasets: [
          {
            label: "Questões realizadas",
            data: questoesPorDia.map((dia) => dia.total),
            backgroundColor: "#4cc49e",
            borderColor: "#4cc49e",
            borderWidth: 1,
            borderRadius: 5,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              title(items) {
                return questoesPorDia[items[0].dataIndex].rotulo;
              },
              label(context) {
                return `Questões: ${context.raw}`;
              },
            },
          },
        },
        scales: {
          y: {
            beginAtZero: true,
            ticks: { precision: 0 },
            title: { display: true, text: "Questões realizadas" },
          },
        },
      },
    });
    questoesPorDiaCanvas.__gabaritaChartPending = false;
  }
}

function inicializarGraficosDesempenho(elemento) {
  if (!elemento) return;
  const seletor =
    "#acertosErrosChart, #desempenhoAvaliacoesChart, #questoesPorDiaChart";
  const canvases = [];
  if (elemento.matches?.(seletor)) canvases.push(elemento);
  elemento.querySelectorAll?.(seletor).forEach((canvas) => canvases.push(canvas));
  const novosCanvases = canvases.filter(
    (canvas) =>
      !canvas.__gabaritaChartPending &&
      !(window.Chart && window.Chart.getChart(canvas))
  );
  if (!novosCanvases.length) return;

  novosCanvases.forEach((canvas) => {
    canvas.__gabaritaChartPending = true;
  });
  carregarChartJS()
    .then(() => {
      if (!novosCanvases.some((canvas) => canvas.isConnected)) return;
      configurarGraficosDesempenho();
      const erro = document.querySelector("[data-desempenho-chart-error]");
      if (erro) erro.hidden = true;
    })
    .catch((erro) => {
      novosCanvases.forEach((canvas) => {
        canvas.__gabaritaChartPending = false;
      });
      const mensagem = document.querySelector("[data-desempenho-chart-error]");
      if (mensagem) {
        mensagem.textContent = "Não foi possível carregar os gráficos de desempenho.";
        mensagem.hidden = false;
      }
      console.error(erro);
    });
}

function destruirGraficosDesempenho(elemento) {
  if (!elemento) return;
  const seletor =
    "#acertosErrosChart, #desempenhoAvaliacoesChart, #questoesPorDiaChart";
  const canvases = [];
  if (elemento.matches?.(seletor)) canvases.push(elemento);
  elemento.querySelectorAll?.(seletor).forEach((canvas) => canvases.push(canvas));
  canvases.forEach((canvas) => {
    if (window.Chart) {
      const grafico = window.Chart.getChart(canvas);
      if (grafico) grafico.destroy();
    }
    canvas.__gabaritaChartPending = false;
  });
}
