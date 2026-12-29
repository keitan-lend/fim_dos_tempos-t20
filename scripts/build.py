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
    i["effects"]=list(i.get("effects",[]))+efeitos_de(i["name"])
    i["effects"]=[dict(e,_id=nid(*chave,i["name"],e["name"])) for e in i["effects"]]
    return i
def pasta(nome,tipo,pai=None):
    return {"_id":nid("pasta",tipo,nome),"name":nome,"type":tipo,"folder":pai,"sorting":"a","color":"#6b0606"}
METAL="<p>Arma de metal arco-íris: +1 de dano de um elemento ao qual o alvo seja vulnerável; sem vulnerabilidade, sorteie o tipo. Contra habitantes das Colinas corrompidos pela Tormenta, +6 de dano.</p><p><em>Fim dos Tempos, Aventura 1.</em></p>"
def uso(nome,changes,tipos,desc="",upgrade=None):
    return {"name":nome,"type":"base","img":"icons/svg/aura.svg","transfer":False,"disabled":True,"description":desc,
      "system":{"changes":[{"key":k,"value":v,"type":"add","phase":"initial"} for k,v in changes],"onuse":True,
        "abilityUse":{"description":"","automatic":False,"aumenta":False,"custo":0,"names":[],"types":tipos},
        "upgrade":upgrade or {"type":None,"itemType":[]}},"flags":{},"_stats":STATS}
METAIS=[("Metal arco-íris: elemento",[("dano","1")]),("Metal arco-íris: contra as Colinas",[("dano","6")])]
def efeitos_de(nome):
    if nome=="Nome do Grupo": return [uso("Auxílio do grupo",[("roll",1)],["skill","attack"])]
    if nome.startswith("Nadine"): return [uso("Nadine: +2 em ataque",[("ataque",2)],["attack"])]
    if nome.startswith("Vyrda"): return [uso("Vyrda: +1d8 de dano corpo a corpo",[("dano","1d8")],["attack"])]
    if nome.startswith("Plateia"): return [uso("Plateia: +2 em ataque",[("ataque",2)],["attack"])]
    if nome.startswith("Híbridos"): return [uso("Híbridos: +1d6 de dano à distância",[("dano","1d6")],["attack"])]
    if nome.startswith("Doran"): return [uso("Doran: Ataque Furtivo",[("dano","1d6")],["attack"])]
    if "metal arco-íris" in nome: return [uso(n,c,["attack"]) for n,c in METAIS]
    return []
SUB={"Actor":lambda n:"Fichas da base" if n=="Base do Grupo" else "Criaturas",
     "Item":lambda n:"Parceiros" if "Parceiro" in n else "Armas" if "metal" in n else "Consumíveis" if n.startswith("Poção") else "Poderes de grupo",
     "JournalEntry":lambda n:"Regras" if n.startswith("Regras") else "Handouts","Macro":lambda n:"Macros do grupo"}
MACRO='''const herois = game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
const base = game.actors.getName("Base do Grupo");
if (!herois.length || !base) return ui.notifications.warn("É preciso ter a ficha Base do Grupo e personagens de jogadores.");
const max = Math.floor(herois.reduce((t, a) => t + (a.system.attributes.pm.max ?? 0), 0) / herois.length);
await base.update({"system.attributes.pm.max": max, "system.attributes.pm.value": max});
ui.notifications.info(`Base do Grupo: ${max} PM.`);'''
shutil.rmtree("packs-src",ignore_errors=True)
for p in ("aventuras","itens","efeitos"): os.makedirs(f"packs-src/{p}")
FEITAS={}
def pasta_pack(pack,nome,tipo):
    if (pack,nome) not in FEITAS:
        i=nid("pack",pack,nome); FEITAS[pack,nome]=i
        grava(pack,dict(pasta(nome,tipo),_id=i,_key=f"!folders!{i}"))
    return FEITAS[pack,nome]
for ordem,(arq,resumo) in enumerate([("regras-de-grupo","Regras de grupo: nome, líder e base, com a ficha da Base do Grupo e uma macro que calcula os PM."),
                                     ("aventura-01","Primeira aventura do arco: fichas, parceiros, armas de metal arco-íris e handouts."),
                                     ("aventura-02","Segunda aventura do arco: cinco fichas, três parceiros, uma poção e handouts."),
                                     ("aventura-03","Terceira aventura do arco: cinco fichas, uma poção e handouts.")]):
    d=json.load(open(f"data/{arq}.json")); t=d["titulo"]; k=d["chave"]
    pastas=[]
    def destino(tipo,nome):
        raiz=pasta("Fim dos Tempos",tipo); sub=pasta(t,tipo,raiz["_id"])
        for f in (raiz,sub):
            if f not in pastas: pastas.append(f)
        leaf=pasta(SUB[tipo](nome),tipo,sub["_id"]); leaf["_id"]=nid("pasta",tipo,t,leaf["name"])
        if leaf not in pastas: pastas.append(leaf)
        return leaf["_id"]
    base={"effects":[],"flags":{},"_stats":STATS}
    atores=[]; itens=[]; diarios=[]; macros=[]
    for a in d["atores"]:
        atores.append(dict(base,**a,_id=nid(k,"ator",a["name"]),folder=destino("Actor",a["name"])) | {"items":[item(i,k,a["name"]) for i in a["items"]]})
    for i in d["itens"]:
        doc=item(i,k,"item"); doc["folder"]=destino("Item",i["name"]); itens.append(doc)
        solto=json.loads(json.dumps(doc)); solto.update(folder=pasta_pack('itens',SUB['Item'](i['name']),'Item'),_key=f"!items!{doc['_id']}",_stats=STATS)
        for e in solto["effects"]: e["_key"]=f"!items.effects!{doc['_id']}.{e['_id']}"
        grava("itens",solto)
    def diario(nome,pagina):
        diarios.append({"_id":nid(k,"diario",nome),"name":nome,"folder":destino("JournalEntry",nome),"flags":{},"_stats":STATS,
                        "pages":[dict(pagina,_id=nid(k,"pagina",nome),name=nome)]})
    for nome,src in d["handouts"]: diario(nome,{"type":"image","src":src})
    for nome,html in d.get("diarios",[]): diario(nome,{"type":"text","text":{"content":html,"format":1}})
    if k=="rg":
        atores.append(dict(base,_id=nid(k,"base"),name="Base do Grupo",type="npc",img="icons/svg/house.svg",folder=destino("Actor","Base do Grupo"),
                           ownership={"default":3},items=[],system={"attributes":{"pm":{"value":0,"max":0}}}))
        macros.append({"_id":nid(k,"macro"),"name":"Atualizar Base do Grupo","type":"script","img":"icons/svg/house.svg",
                       "command":MACRO,"folder":destino("Macro",""),"flags":{},"_stats":STATS})
    i=nid("aventura",k)
    grava("aventuras",{"_id":i,"_key":f"!adventures!{i}","name":f"Fim dos Tempos {t}","img":f"modules/{M}/assets/capa.webp",
        "caption":f"Fim dos Tempos - {t}","description":f"<p>{resumo}</p>","folders":pastas,"actors":atores,"items":itens,"journal":diarios,
        "macros":macros,"scenes":[],"tables":[],"combats":[],"playlists":[],"cards":[],"sort":ordem*1000,"flags":{},"_stats":STATS})
for tipo_item,rotulo in [("weapon","Arma")]:
    for n,c in METAIS:
        e=uso(n,c,["attack"],METAL,{"type":"material","itemType":[tipo_item]}); i=nid("efeito",n,tipo_item)
        e.update(_id=i,_key=f"!effects!{i}",folder=pasta_pack("efeitos","Materiais","ActiveEffect"),transfer=True,disabled=False)
        grava("efeitos",e)
