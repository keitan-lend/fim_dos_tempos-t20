"""Ajustes finais das fichas, conforme o modelo de dados do Tormenta20 1.6.7 e o tormenta20-correcoes."""
import re
TAMANHO={"peq":1,"med":1,"gra":2,"eno":3}
# ficha: (imunidades a condição, dano: (valor, exceção), imune, vulnerável, RD por tipo)
DEFESAS={
 "Aharadak":(["cansaco","medo"],None,[],[],{}),
 "X'illirienn":(["atordoado","metabolismo","movimento"],(5,"frio"),["fogo"],["frio"],{}),
 "Zagar, Cobaia “purificada”":(["metamorfose"],None,[],[],{}),
 "Lorelei Wulff":(["medo"],None,[],[],{}),
 "Cão do Inferno":(["ofuscado"],(10,"magico"),["fogo"],["frio"],{}),
 "Bandoleiro":(["ofuscado"],None,[],[],{}),
 "Syvarian":(["atordoado"],(5,""),[],[],{}),
 "Syvarian (Forma Final)":(["atordoado"],(5,""),[],[],{}),
 "Torgo":(["cansaco","metabolismo","veneno"],(5,""),[],[],{}),
 "Ameba Gigante Jovem":(["metamorfose"],(5,""),["eletricidade"],["fogo"],{}),
 "Ameba Gigante Adulta":(["metamorfose"],(10,""),["eletricidade"],["fogo"],{}),
 "Mecanículo":(["cansaco","metabolismo","veneno"],None,[],[],{"acido":5,"eletricidade":5,"fogo":5}),
}
INT_NULA={"Ameba Gigante Jovem","Ameba Gigante Adulta","Mecanículo"}
# (ficha, habilidade): execução, alcance, área, resistência, dano
def h(exe="",alcance="",area="",txt="",dano=None): return (exe,alcance,area,txt,dano)
HAB={
 ("Cão do Inferno","Sopro"):h("action","none","cone 6m","Reflexos reduz à metade",("4d6+4","fogo")),
 ("Gronko","Regurgitar"):h("action","none","cone 9m","Reflexos reduz à metade",("4d4","acido")),
 ("Zardu","Bombas Ilusórias"):h("action","short","","Reflexos reduz à metade",("4d6","impacto")),
 ("Irmão da Companhia","Bomba"):h("full","short","raio 3m","Reflexos reduz à metade",("6d6","impacto")),
 ("Bando Desesperado","Bomba"):h("full","short","raio 4,5m","Reflexos reduz à metade",("12d6","impacto")),
 ("Syvarian","Granada Sônica"):h("action","medium","raio 3m","Reflexos reduz à metade",("4d6","impacto")),
 ("Syvarian (Forma Final)","Transformação Enlouquecedora"):h("free","","","Vontade evita"),
 ("Torgo","Olhar Elétrico"):h("move","short","linha","Reflexos reduz à metade",("4d6","eletricidade")),
 ("X'illirienn","Incendiar"):h("","","","Reflexos evita"),
 ("Gaspar","Golpe Avassalador"):h("free","","","Fortitude evita"),
}
def revisar(a):
    s=a.get("system") or {}
    if not a.get("items"): return a
    nome=a["name"]; tr=s.setdefault("tracos",{}); at=s.setdefault("attributes",{})
    n=TAMANHO.get(tr.get("tamanho","med"),1); a.setdefault("prototypeToken",{}).update(width=n,height=n)
    # O sistema soma o modificador de tamanho em Furtividade; o valor do livro já o inclui.
    furt=s.get("pericias",{}).get("furt")
    if furt and tr.get("tamanho")=="gra": s["pericias"]=dict(s["pericias"],furt=dict(furt,outros=furt["outros"]+2))
    if nome in DEFESAS:
        ic,rd,imune,vuln,porTipo=DEFESAS[nome]
        tr["ic"]={"value":ic}; r={}
        if rd: r["dano"]={"base":rd[0],"excecao":rd[1]}
        for k in imune: r.setdefault(k,{})["imunidade"]=True
        for k in vuln: r.setdefault(k,{})["vulnerabilidade"]=True
        for k,v in porTipo.items(): r.setdefault(k,{})["base"]=v
        tr["resistencias"]=r
    if nome in INT_NULA: a["flags"]={"tormenta20-correcoes":{"intNula":True}}
    cds=[]
    for i in a["items"]:
        if i["type"]!="poder": continue
        d=i["system"].get("description",{})
        if nome=="Cão do Inferno" and i["name"]=="Sopro":
            d["value"]=d["value"].replace("Recarga: movimento.","Recarga (movimento).")
        m=re.search(r"\bCD (\d{2})\b",d.get("value",""))
        if m: cds.append(int(m[1]))
        if (nome,i["name"]) in HAB:
            exe,alc,area,txt,dano=HAB[nome,i["name"]]
            if exe: i["system"]["ativacao"]={"execucao":exe,"custo":0}
            if alc: i["system"]["alcance"]=alc
            if area: i["system"]["area"]=area
            if txt: i["system"]["resistencia"]={"txt":txt,"bonus":0}
            if dano: i["system"]["rolls"]=[{"name":"Dano","key":"dano0","type":"dano","parts":[[dano[0],dano[1],""]]}]
    if nome=="Lorelei Wulff": at["cd"]=18; at["conjuracao"]="sab"
    elif cds: at["cd"]=cds[0]
    return a
