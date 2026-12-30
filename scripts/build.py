"""data/*.json -> packs-src/ (ids fixos, para reimportar sem duplicar)."""
import sys, os.path
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from revisao import revisar
import json, hashlib, shutil, os
M="fim_dos_tempos-t20"
ABC="0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
def nid(*p):
    n=int(hashlib.sha256("|".join(p).encode()).hexdigest(),16); s=""
    for _ in range(16): n,r=divmod(n,62); s+=ABC[r]
    return s
STATS={"systemId":"tormenta20","systemVersion":"1.6.7","coreVersion":"14.370"}
def grava(pack,doc): json.dump(doc,open(f"packs-src/{pack}/{doc['_id']}.json","w"),ensure_ascii=False,indent=1)
def item(i,*chave):
    i=dict(i,_id=nid(*chave,i["name"]))
    i.setdefault("img","icons/svg/item-bag.svg")
    i["effects"]=list(i.get("effects",[]))+efeitos_de(i["name"])
    i["effects"]=[dict(e,_id=nid(*chave,i["name"],e["name"])) for e in i["effects"]]
    return i
def cena(c,i,folder):
    """Parte de uma cena exportada do v14: o fundo fica em levels[0].background.src."""
    s=json.load(open("scripts/cena-v14-modelo.json",encoding="utf-8"))
    s.update(_id=i,name=c["name"],folder=folder,width=c["width"],height=c["height"],thumb=c["src"],flags={},_stats=STATS,sort=0)
    s["grid"].update(c["grid"])
    nivel=s["levels"][0]; nivel.update(name=c["name"],_stats=STATS); nivel["background"]["src"]=c["src"]
    return s
def pasta(nome,tipo,pai=None):
    return {"_id":nid("pasta",tipo,nome),"name":nome,"type":tipo,"folder":pai,"sorting":"a","color":"#6b0606"}
METAL="<p>Arma de metal arco-íris: +1 de dano de um elemento ao qual o alvo seja vulnerável; sem vulnerabilidade, sorteie o tipo. Contra habitantes das Colinas corrompidos pela Tormenta, +6 de dano.</p><p><em>Fim dos Tempos, Aventura 1.</em></p>"
def uso(nome,changes,tipos,desc="",upgrade=None):
    return {"name":nome,"type":"base","img":"icons/svg/aura.svg","transfer":False,"disabled":True,"description":desc,
      "system":{"changes":[{"key":k,"value":v,"type":"add","phase":"initial"} for k,v in changes],"onuse":True,
        "abilityUse":{"description":"","automatic":False,"aumenta":False,"custo":0,"names":[],"types":tipos},
        "upgrade":upgrade or {"type":None,"itemType":[]}},"flags":{},"_stats":STATS}
METAIS=[]
def material():
    mat={"type":"material","itemType":["weapon"]}
    base=uso("Metal Arco-Íris",[("dano","1")],["self"],METAL,mat); base.update(disabled=False); base["system"]["abilityUse"]["automatic"]=True
    return [base]
def efeitos_de(nome):
    if nome=="Nome do Grupo": return [uso("Auxílio do grupo",[("roll",1)],["skill","attack"])]
    if nome.startswith("Nadine"): return [uso("Nadine: +1 em ataque",[("ataque",1)],["attack"])]
    if nome.startswith("Vyrda"): return [uso("Vyrda: +1d8 de dano corpo a corpo",[("dano","1d8")],["attack"])]
    if nome.startswith("Plateia"): return [uso("Plateia: +1 em ataque",[("ataque",1)],["attack"])]
    if nome.startswith("Híbridos"): return [uso("Híbridos: +1d6 de dano à distância",[("dano","1d6")],["attack"])]
    if nome.startswith("Doran"): return [uso("Doran: Ataque Furtivo",[("dano","1d6")],["attack"])]
    if "metal arco-íris" in nome.lower() and not nome.startswith("Metal"): return material()
    return []
GATAL={i["name"] for i in json.load(open("data/gatal.json",encoding="utf-8"))["itens"]}
NPCS={a["name"] for a in json.load(open("data/personagens.json",encoding="utf-8"))["atores"] if not a["items"]}
SUB={"Actor":lambda n:"Fichas da base" if n=="Base do Grupo" else "Personagens" if n in NPCS else "Criaturas",
     "Item":lambda n:"Presentes de Gatal" if n in GATAL else "Parceiros" if "Parceiro" in n else "Armas" if "metal" in n else "Consumíveis" if n.startswith(("Poção","Essência")) else "Poderes de grupo",
     "JournalEntry":lambda n:"Regras" if n.startswith("Regras") else "Handouts","Macro":lambda n:"Macros do grupo","Scene":lambda n:"Mapas"}
MACRO='''const herois = game.actors.filter(a => a.type === "character" && a.hasPlayerOwner);
const base = game.actors.getName("Base do Grupo");
if (!herois.length || !base) return ui.notifications.warn("É preciso ter a ficha Base do Grupo e personagens de jogadores.");
const max = Math.floor(herois.reduce((t, a) => t + (a.system.attributes.pm.max ?? 0), 0) / herois.length);
await base.update({"system.attributes.pm.max": max, "system.attributes.pm.value": max});
ui.notifications.info(`Base do Grupo: ${max} PM.`);'''
shutil.rmtree("packs-src",ignore_errors=True)
for p in ("aventuras","itens","efeitos"): os.makedirs(f"packs-src/{p}")
FEITAS={}
IDS={}
def pasta_pack(pack,nome,tipo):
    if (pack,nome) not in FEITAS:
        i=nid("pack",pack,nome); FEITAS[pack,nome]=i
        grava(pack,dict(pasta(nome,tipo),_id=i,_key=f"!folders!{i}"))
    return FEITAS[pack,nome]
LISTA=[
 ("introducao","00 - Introdução","As Colinas Centrais de Zakharov","O ponto de partida da campanha. Traz o mapa regional das Colinas Centrais, usado para acompanhar as viagens do grupo, e o mapa do Forte Cabeça-de-Martelo, com grade, para os encontros dentro e em volta das muralhas. A grade do forte é uma estimativa: ajuste na configuração da cena se for preciso."),
 ("personagens","00 - Introdução","Personagens e vilões das Colinas","Os moradores e figuras das Colinas Centrais como fichas só com retrato, prontas para virar tokens, as fichas de Syvarian e Torgo e as ilustrações da introdução como handouts."),
 ("regras-de-grupo","00 - Introdução","Regras para Grupos","Três benefícios para o grupo de personagens: um nome, um líder e uma base. Inclui os poderes, um diário com o resumo, a ficha da Base do Grupo e a macro que calcula a reserva de PM. Use antes da primeira aventura."),
 ("aventura-01","Aventura 01","Tragam-me a cabeça de Bartram Zonnar","A primeira aventura do arco, que apresenta as Colinas Centrais e seus perigos. Traz as fichas das ameaças, dois parceiros que podem acompanhar o grupo, armas de um novo material especial e handouts. A narrativa e a condução das cenas estão no livro."),
 ("aventura-02","Aventura 02","Eu fui um lefou adolescente","A segunda aventura do arco, ambientada em torno de um circo itinerante. Traz seis fichas, três parceiros e handouts. A narrativa e a condução das cenas estão no livro."),
 ("aventura-03","Aventura 03","Cultistas puristas devem morrer","A terceira aventura do arco, com um confronto contra os puristas. Traz as fichas dos moradores, dos soldados e de sua líder, com magias e efeitos, e handouts. A narrativa e a condução das cenas estão no livro."),
 ("aventura-04","Aventura 04","O terror que veio do céu","A quarta aventura do arco leva o grupo aos ares. Traz o mapa da nave Harpia em escala, as fichas do bandoleiro e do cão do inferno e handouts. A narrativa e a condução das cenas estão no livro."),
 ("aventura-045","Aventura 04.5","Plano das Colinas Centrais","Um interlúdio entre a quarta e a quinta aventura. Não tem fichas nem itens próprios: traz os handouts ilustrados do capítulo. A narrativa e a condução das cenas estão no livro."),
 ("aventura-05","Aventura 05","A noite dos maníacos aberrantes","A quinta aventura do arco, com a defesa do Forte. Traz as fichas dos atacantes, a lista de parceiros com seus efeitos, um diário com as regras de parceiros e handouts. Use o mapa do Forte que está na Introdução. A narrativa e a condução das cenas estão no livro."),
 ("templo","Templo do Vácuo","Templo do Vácuo","A masmorra das Colinas Centrais. Traz as fichas de oito criaturas, com ataques, habilidades e efeitos, e handouts ilustrados. As salas, armadilhas, enigmas e a recompensa final estão no livro."),
 ("gatal","Aventura extra","Especial de Gatal","A aventura extra de feriado. Traz os seis presentes mágicos que o grupo pode receber e os handouts ilustrados. A narrativa e as regras de fabricação dos presentes estão no livro.")]
for ordem,(arq,grupo,titulo,resumo) in enumerate(LISTA):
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
    atores=[]; itens=[]; diarios=[]; macros=[]; cenas=[]
    for c in d.get("cenas",[]):
        cenas.append(cena(c,nid(k,"cena",c["name"]),destino("Scene",c["name"])))
    for a in d["atores"]:
        atores.append(revisar(dict(base,**a,_id=nid(k,"ator",a["name"]),folder=destino("Actor",a["name"])) | {"items":[item(i,k,a["name"]) for i in a["items"]]}))
    for i in d["itens"]:
        doc=item(i,*IDS.setdefault(i["name"],(k,"item"))); doc["folder"]=destino("Item",i["name"]); itens.append(doc)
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
    grava("aventuras",{"_id":i,"_key":f"!adventures!{i}","name":titulo,"img":f"modules/{M}/assets/capas/{k}.webp","folder":pasta_pack("aventuras",grupo,"Adventure"),
        "caption":f"Fim dos Tempos, Arco 1, {grupo} - {titulo}.","description":f"<p>{resumo}</p>","folders":pastas,"actors":atores,"items":itens,"journal":diarios,
        "macros":macros,"scenes":cenas,"tables":[],"combats":[],"playlists":[],"cards":[],"sort":ordem*1000,"flags":{},"_stats":STATS})
for e in material():
    i=nid("efeito",e["name"]); e.update(_id=i,_key=f"!effects!{i}",folder=pasta_pack("efeitos","Materiais","ActiveEffect"))
    grava("efeitos",e)

