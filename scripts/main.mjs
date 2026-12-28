const RAIZ = "fim-dos-tempos-local";          // pasta em Data/, fora do módulo
const TITULO = "Fim dos Tempos";
const PARTES = [
  ["00-introducao", "00 - Introdução"], ["01-aventura", "01 - Aventura 1"], ["02-aventura", "02 - Aventura 2"],
  ["03-aventura", "03 - Aventura 3"], ["04-aventura", "04 - Aventura 4"], ["045-aventura", "04.5 - Aventura 4.5"],
  ["05-aventura", "05 - Aventura 5"], ["06-templo", "06 - Templo"], ["07-extra", "07 - Aventura extra"]
];
const TIPOS = ["mapas", "tokens", "handouts"];
const FP = () => foundry.applications.apps.FilePicker.implementation;

const nomeDe = (src) => decodeURIComponent(src.split("/").pop()).replace(/\.\w+$/, "").replace(/__\d+px$/, "").replace(/[-_]+/g, " ").trim();

async function criarPastas() {
  const caminhos = [RAIZ, ...PARTES.flatMap(([p]) => [`${RAIZ}/${p}`, ...TIPOS.map((t) => `${RAIZ}/${p}/${t}`)])];
  for (const c of caminhos) {
    try { await FP().createDirectory("data", c); }
    catch (e) { if (!String(e).includes("EEXIST")) throw e; }
  }
}

async function imagens(dir) {
  const r = await FP().browse("data", dir);
  return r.files.filter((f) => /\.(webp|png|jpe?g)$/i.test(f));
}

async function pasta(type, nome, pai = null) {
  const achada = game.folders.find((f) => f.type === type && f.name === nome && (f.folder?.id ?? null) === pai);
  return (achada ?? await Folder.create({ name: nome, type, folder: pai })).id;
}

const jaExiste = (colecao, src) => colecao.some((d) => d.getFlag("fim_dos_tempos-t20", "origem") === src);

function medir(src) {
  return new Promise((ok, erro) => {
    const img = new Image();
    img.onload = () => ok([img.naturalWidth, img.naturalHeight]);
    img.onerror = () => erro(new Error(`Imagem ilegível: ${src}`));
    img.src = src;
  });
}

async function criarCena(src, folder) {
  const [width, height] = await medir(src);
  // Tamanho da grade: sufixo "__140px" no nome do arquivo; sem sufixo, usa 100.
  const size = Number(decodeURIComponent(src).match(/__(\d+)px\.\w+$/)?.[1] ?? 100);
  await Scene.create({
    name: nomeDe(src), folder, width, height, padding: 0, navigation: false,
    grid: { type: 1, size, distance: 1.5, units: "m", alpha: 0.2 },
    levels: [{ _id: "defaultLevel0000", name: "Térreo", background: { src } }],
    initialLevel: "defaultLevel0000",
    flags: { "fim_dos_tempos-t20": { origem: src } }
  });
}

async function importarPacote(arquivo) {
  const r = await fetch(`modules/fim_dos_tempos-t20/data/${arquivo}.json`);
  if (!r.ok) throw new Error("Dados do módulo não encontrados.");
  const d = await r.json();
  const destino = async (type) => pasta(type, d.titulo, await pasta(type, TITULO));
  const novo = (colecao, chave) => !jaExiste(colecao, chave);
  const marca = (doc, chave) => ({ ...doc, flags: { "fim_dos_tempos-t20": { origem: chave } } });
  for (const a of d.atores) {
    const k = `${d.chave}:ator:${a.name}`;
    if (novo(game.actors, k)) await Actor.create(marca({ ...a, folder: await destino("Actor") }, k));
  }
  for (const i of d.itens) {
    const k = `${d.chave}:item:${i.name}`;
    if (novo(game.items, k)) await Item.create(marca({ ...i, folder: await destino("Item") }, k));
  }
  for (const [name, src] of d.handouts) {
    const k = `${d.chave}:handout:${name}`;
    if (novo(game.journal, k)) await JournalEntry.create(marca({ name, folder: await destino("JournalEntry"), pages: [{ name, type: "image", src }] }, k));
  }
  for (const [name, content] of d.diarios ?? []) {
    const k = `${d.chave}:diario:${name}`;
    if (novo(game.journal, k)) await JournalEntry.create(marca({ name, folder: await destino("JournalEntry"), pages: [{ name, type: "text", text: { content, format: 1 } }] }, k));
  }
}

async function atualizarBase() {
  if (!game.user.isGM) return;
  const herois = game.actors.filter((a) => a.type === "character" && a.hasPlayerOwner);
  if (!herois.length) return ui.notifications.warn("Nenhum personagem de jogador encontrado.");
  const max = Math.floor(herois.reduce((t, a) => t + (a.system.attributes.pm.max ?? 0), 0) / herois.length);
  const chave = "rg:base";
  const base = game.actors.find((a) => a.getFlag("fim_dos_tempos-t20", "origem") === chave);
  if (base) {
    await base.update({ "system.attributes.pm.max": max, "system.attributes.pm.value": Math.min(base.system.attributes.pm.value, max) });
  } else {
    await Actor.create({
      name: "Base do Grupo", type: "npc", ownership: { default: 3 },
      folder: await pasta("Actor", "00 - Regras para Grupos", await pasta("Actor", TITULO)),
      system: { attributes: { pm: { value: max, max } } },
      flags: { "fim_dos_tempos-t20": { origem: chave } }
    });
  }
  ui.notifications.info(`Base do Grupo: ${max} PM (média de ${herois.length} personagens).`);
}

async function importar() {
  if (!game.user.isGM) return;
  for (const arquivo of ["regras-de-grupo", "aventura-01"]) await importarPacote(arquivo);
  await criarPastas();
  const n = { cenas: 0, fichas: 0, handouts: 0 };
  for (const [dir, nome] of PARTES) {
    const [mapas, tokens, handouts] = await Promise.all(TIPOS.map((t) => imagens(`${RAIZ}/${dir}/${t}`)));
    const destino = async (type) => pasta(type, nome, await pasta(type, TITULO));
    for (const src of mapas) {
      if (jaExiste(game.scenes, src)) continue;
      await criarCena(src, await destino("Scene")); n.cenas++;
    }
    for (const src of tokens) {
      if (jaExiste(game.actors, src)) continue;
      await Actor.create({
        name: nomeDe(src), type: "npc", img: src, folder: await destino("Actor"),
        prototypeToken: { name: nomeDe(src), texture: { src } },
        flags: { "fim_dos_tempos-t20": { origem: src } }
      });
      n.fichas++;
    }
    for (const src of handouts) {
      if (jaExiste(game.journal, src)) continue;
      await JournalEntry.create({
        name: nomeDe(src), folder: await destino("JournalEntry"),
        pages: [{ name: nomeDe(src), type: "image", src }],
        flags: { "fim_dos_tempos-t20": { origem: src } }
      });
      n.handouts++;
    }
  }
  ui.notifications.info(`${TITULO}: ${n.cenas} cenas, ${n.fichas} fichas e ${n.handouts} handouts criados. Imagens em Data/${RAIZ}/.`);
}

Hooks.once("ready", () => { game.modules.get("fim_dos_tempos-t20").api = { importar, atualizarBase }; });

Hooks.on("renderSceneDirectory", (app, html) => {
  if (!game.user.isGM || html.querySelector(".fdt-importar")) return;
  const b = document.createElement("button");
  b.type = "button";
  b.className = "fdt-importar";
  b.innerHTML = `<i class="fa-solid fa-file-import"></i> Importar ${TITULO}`;
  b.addEventListener("click", () => importar().catch((e) => { console.error(e); ui.notifications.error(e.message); }));
  const c = document.createElement("button");
  c.type = "button";
  c.innerHTML = `<i class="fa-solid fa-house"></i> Atualizar Base do Grupo`;
  c.addEventListener("click", () => atualizarBase().catch((e) => { console.error(e); ui.notifications.error(e.message); }));
  html.querySelector(".directory-header")?.append(b, c);
});
