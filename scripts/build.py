"""data/*.json -> packs-src/ (ids fixos, para reimportar sem duplicar)."""
import json, hashlib, shutil, os
M="fim_dos_tempos-t20"
ABC="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
def nid(*p):
    n=int(hashlib.sha256("|".join(p).encode()).hexdigest(),16); s=""
    for _ in range(16): n,r=divmod(n,62); s+=ABC[r]
    return s
STATS={"systemId":"tormenta20","systemVersion":"1.6.7","coreVersion":"14"}
def grava(pack,doc): json.dump(doc,open(f"packs-src/{pack}/{doc['_id']}.json","w"),ensure_ascii=False,indent=1)
def item(i,*chave):
    i=dict(i,_id=nid(*chave,i["name"]))
    i.setdefault("img","icons/svg/item-bag.svg")
    i["effects"]=[dict(e,_id=nid(*chave,i["name"],e["name"])) for e in i.get("effects",[])]
    return i
def pasta(nome,tipo,pai=None):
    return {"_id":nid("pasta",tipo,nome),"name":nome,"type":tipo,"folder":pai,"sorting":"a","color":"#6b0606"}
MACRO='''const herois = game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
const base = game.actors.getName("Base do Grupo");
if (!herois.length || !base) return ui.notifications.warn("É preciso ter a ficha Base do Grupo e personagens de jogadores.");
const max = Math.floor(herois.reduce((t, a) => t + (a.system.attributes.pm.max ?? 0), 0) / herois.length);
await base.update({"system.attributes.pm.max": max, "system.attributes.pm.value": max});
ui.notifications.info(`Base do Grupo: ${max} PM.`);'''
shutil.rmtree("packs-src",ignore_errors=True)
for p in ("aventuras","itens"): os.makedirs(f"packs-src/{p}")
for ordem,(arq,resumo) in enumerate([("regras-de-grupo","Regras de grupo: nome, líder e base, com a ficha da Base do Grupo e uma macro que calcula os PM."),
                                     ("aventura-01","Primeira aventura do arco: fichas, parceiros, armas de metal arco-íris e handouts.")]):
    d=json.load(open(f"data/{arq}.json")); t=d["titulo"]; k=d["chave"]
    pastas=[]
    def destino(tipo):
        raiz=pasta("Fim dos Tempos",tipo); sub=pasta(t,tipo,raiz["_id"])
        for f in (raiz,sub):
            if f not in pastas: pastas.append(f)
        return sub["_id"]
    base={"effects":[],"flags":{},"_stats":STATS}
    atores=[]; itens=[]; diarios=[]; macros=[]
    for a in d["atores"]:
        atores.append(dict(base,**a,_id=nid(k,"ator",a["name"]),folder=destino("Actor")) | {"items":[item(i,k,a["name"]) for i in a["items"]]})
    for i in d["itens"]:
        doc=item(i,k,"item"); doc["folder"]=destino("Item"); itens.append(doc)
        solto=json.loads(json.dumps(doc)); solto.update(folder=None,_key=f"!items!{doc['_id']}",_stats=STATS)
        for e in solto["effects"]: e["_key"]=f"!items.effects!{doc['_id']}.{e['_id']}"
        grava("itens",solto)
    def diario(nome,pagina):
        diarios.append({"_id":nid(k,"diario",nome),"name":nome,"folder":destino("JournalEntry"),"flags":{},"_stats":STATS,
                        "pages":[dict(pagina,_id=nid(k,"pagina",nome),name=nome)]})
    for nome,src in d["handouts"]: diario(nome,{"type":"image","src":src})
    for nome,html in d.get("diarios",[]): diario(nome,{"type":"text","text":{"content":html,"format":1}})
    if k=="rg":
        atores.append(dict(base,_id=nid(k,"base"),name="Base do Grupo",type="npc",img="icons/svg/house.svg",folder=destino("Actor"),
                           ownership={"default":3},items=[],system={"attributes":{"pm":{"value":0,"max":0}}}))
        macros.append({"_id":nid(k,"macro"),"name":"Atualizar Base do Grupo","type":"script","img":"icons/svg/house.svg",
                       "command":MACRO,"folder":destino("Macro"),"flags":{},"_stats":STATS})
    i=nid("aventura",k)
    grava("aventuras",{"_id":i,"_key":f"!adventures!{i}","name":f"Fim dos Tempos {t}","img":f"modules/{M}/assets/capa.webp",
        "caption":f"Fim dos Tempos - {t}","description":f"<p>{resumo}</p>","folders":pastas,"actors":atores,"items":itens,"journal":diarios,
        "macros":macros,"scenes":[],"tables":[],"combats":[],"playlists":[],"cards":[],"sort":ordem*1000,"flags":{},"_stats":STATS})
