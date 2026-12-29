// Na primeira importação o Foundry não oferece escolha do conteúdo; estas caixas suprem isso.
// Depois de importada, a janela já traz as caixas do próprio Foundry e nada é acrescentado.
const MOD = "fim_dos_tempos-t20";
const TIPOS = { Actor: ["actors", "Fichas"], Item: ["items", "Poderes, parceiros e itens"], Scene: ["scenes", "Cenas"],
  JournalEntry: ["journal", "Handouts e diários"], Macro: ["macros", "Macros"] };
const desmarcados = new Map();

function adicionarOpcoes(app, element) {
  const adventure = app.document ?? app.adventure ?? app.object;
  if (!adventure?.pack?.startsWith(`${MOD}.`)) return;
  const root = element instanceof HTMLElement ? element : element[0];
  root.querySelectorAll(".fdt-caixa").forEach((e) => e.remove());
  // Com caixas do próprio Foundry (aventura já importada), não há o que acrescentar.
  if (root.querySelector("input[type=checkbox]")) return desmarcados.delete(adventure.uuid);
  const fora = new Set();
  desmarcados.set(adventure.uuid, fora);

  const caixa = (aoMudar) => {
    const input = document.createElement("input");
    input.type = "checkbox";
    input.className = "fdt-caixa";
    input.checked = true;
    input.style.cssText = "width:16px;height:16px;margin:0 6px 0 0;vertical-align:middle";
    input.addEventListener("change", (ev) => { ev.stopPropagation(); aoMudar(input.checked); });
    return input;
  };
  const marcar = (tipo, ok) => ok ? fora.delete(tipo) : fora.add(tipo);

  // Cada linha da lista "Conteúdo" é reconhecida pelo ícone do tipo de documento.
  const linhas = [];
  for (const [tipo, [campo]] of Object.entries(TIPOS)) {
    if (!adventure[campo]?.size) continue;
    const classe = CONFIG[tipo].sidebarIcon.split(" ").pop();
    const icone = root.querySelector(`li i.${classe}`);
    if (icone) linhas.push({ tipo, icone, input: caixa((ok) => marcar(tipo, ok)) });
  }
  if (!linhas.length) return;
  for (const { icone, input } of linhas) icone.before(input);

  const tudo = document.createElement("label");
  tudo.className = "fdt-caixa";
  tudo.style.display = "block";
  tudo.append(caixa((ok) => {
    for (const { tipo, input } of linhas) { input.checked = ok; marcar(tipo, ok); }
  }), "Importar Tudo");
  linhas[0].icone.closest("li").parentElement.before(tudo);
}

Hooks.on("renderAdventureImporter", adicionarOpcoes);
Hooks.on("renderAdventureImporterV2", adicionarOpcoes);
Hooks.on("preImportAdventure", (adventure, options, toCreate, toUpdate) => {
  const fora = desmarcados.get(adventure.uuid);
  if (!fora?.size) return;
  for (const dados of [toCreate, toUpdate]) {
    for (const tipo of fora) delete dados[tipo];
    if (dados.Folder) dados.Folder = dados.Folder.filter((f) => !fora.has(f.type));
  }
});
