const menuBotao = document.querySelector("[data-menu-botao]");
const menu = document.querySelector("[data-menu]");

if (menuBotao && menu) {
  menuBotao.addEventListener("click", () => {
    const aberto = menu.classList.toggle("aberto");
    menuBotao.setAttribute("aria-expanded", String(aberto));
  });

  menu.addEventListener("click", (evento) => {
    if (evento.target.closest("a")) {
      menu.classList.remove("aberto");
      menuBotao.setAttribute("aria-expanded", "false");
    }
  });
}

document.querySelectorAll("[data-fechar-mensagem]").forEach((botao) => {
  botao.addEventListener("click", () => botao.closest(".mensagem")?.remove());
});

document.querySelectorAll(".mensagem").forEach((mensagem) => {
  window.setTimeout(() => {
    mensagem.style.opacity = "0";
    mensagem.style.transform = "translateY(-8px)";
    window.setTimeout(() => mensagem.remove(), 200);
  }, 6500);
});

document.querySelectorAll("[data-filtro-automatico]").forEach((formulario) => {
  let temporizador;
  const aplicarFiltro = () => {
    window.clearTimeout(temporizador);
    temporizador = window.setTimeout(() => formulario.requestSubmit(), 250);
  };

  formulario.querySelectorAll("select").forEach((campo) => {
    campo.addEventListener("change", aplicarFiltro);
  });

  formulario.querySelectorAll('input:not([type="hidden"])').forEach((campo) => {
    campo.addEventListener("input", aplicarFiltro);
  });
});

document.querySelectorAll("form").forEach((formulario) => {
  formulario.addEventListener("submit", () => {
    const botao = formulario.querySelector('button[type="submit"]');
    if (botao && formulario.checkValidity()) {
      botao.classList.add("carregando");
      botao.setAttribute("aria-busy", "true");
      botao.textContent = "Processando...";
    }
  });
});

const atualizarContadores = () => {
  document.querySelectorAll("[data-contador]").forEach((elemento) => {
    const total = Number(elemento.dataset.contador);
    if (!Number.isFinite(total) || total === 0) {
      elemento.textContent = String(total);
      return;
    }

    const inicio = performance.now();
    const duracao = 650;
    const animar = (agora) => {
      const progresso = Math.min((agora - inicio) / duracao, 1);
      elemento.textContent = String(Math.round(total * (1 - (1 - progresso) ** 3)));
      if (progresso < 1) requestAnimationFrame(animar);
    };
    requestAnimationFrame(animar);
  });
};

if (!window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  atualizarContadores();
}
