"""Whole-call comparison, private outputs only. No token slicing or text repair."""
from collections import Counter
from html import escape
import json
import re
import zipfile

from src.task_b_final_review import ROOT, inspect_bundle, review, table, sha, encode, require
from src.task_b_t2 import jobs, read, CONFIG
from src.task_b_t2_audit import t2_review

DIGEST="23f33014660d97d4656d78a692b29187916ff6d9557406d280048271fc3935ca"
COMMIT="2ed2f1b100c26519ef3c7b52cd82c4e7cc3d044d"

# Post-hoc agent coding, never used by generation. One entry per T2 call.
# call | proposed link contributions (+/- in prompt order; . for corpus)
# | numeric checks (+/- per quantity or inseparable estimate) | comparison
# | atomic facets in reading order S/P/U/C, M = scope | evidence checked | reason
AUDIT="""s0-A|.|.|-|M:scope|.|Derleme amacı, bilimsel bulgu değil
s0-B|.|++|-|M:sampling|.|Örnekleme çerçevesi ve dönem
s1-A|++|.|partial|S:GBA1 lysosome P:TMEM175 causality S:ceramidase flux P:levels vs aggregation S:agonist function S:agonist aggregation|11.5.6.8.10 295.4.6.7.9|Varyant nedenselliği aşırı kesin, düzey ve agregasyon ayrımı
s1-B|++|.|method|S:oxidative pathways S:PKM2-Nrf2 S:neuronal protection S:MT1-cAMP S:astrocytic senescence S:neuroprotection|262.3.5.7 298.4.12.13|Deneysel mekanizma karşılaştırması, insan tedavi etkisi değil
s1-C|++|.|partial|S:cortistatin glia P:Atsttrin glia U:dosing difference S:markers|82.6.9 100.5.6.8|Atsttrin glia özgüllüğü ve farklı dozlama yolları doğrulanamadı
s1-D|++|.|partial|S:nasal mobility S:graft locomotion P:Hippo modulation S:knockdown S:preclinical potential|96.6.7.9.11.12 128.8.9.10.11|Hippo ve hippocampal terminolojisi belirsiz
s1-E|+|.|-|S:catalytic dyad null|136.3.4|Simülasyon ve katalitik çift ile sınırlı
s2-A|++|.|partial|U:shared burden increase S:design contrast S:UK pandemic S:Dutch scope|2.3.4.5.6 42.5.6.19|İki çalışmada ortak bir yük artışı gösterilmedi
s2-B|++|.|false|S:first mortality U:second control S:age S:sex U:design explanation|55.6.7.8 168.2.5.7|İkinci kohortta aynı kontrol kıyası yok, neden açıklaması desteklenmiyor
s2-D|+|+|-|S:milestone null|44.3.10|PPMI ilişkisi, tedavi etkinliği iddiası yok
s2-E|+|-|-|U:age U:employment P:subgroup fraction|208.5.6.7.11|Ölçüm yanlılığı ve tüm örneklemin oranı alt gruba taşınmış
s2-F|+|.|-|S:baseline association S:multicenter need|254.9.11.12|Retrospektif ilişki ve çok merkezli çalışma gereksinimi
s2-Z|+|++|-|P:ON null P:OFF null S:individual response|21.5.9.11.13.14|Grup testi ve bireysel yanıt ayrımı, eşdeğerlik olarak okunmamalı
s3-A|++|.|false|S:IPX203 good ON C:second comparator P:switch S:pramipexole|50.4.9.11 214.1.2.7.8|İkinci çalışma uzatılmış ve hızlı salım kıyası değil
s3-B|++|.|partial|S:robot mobility P:Dance Well significance S:robot design S:artistic design|149.5.12.13 165.3.4.5.9.10|İkinci çalışmada ortak anlamlılık desteklenmiyor
s3-C|++|.|false|C:both postoperative associations S:ventricles S:width P:fluency|181.4.6.7 217.7.9.10|NBM altıncı ayda ilişkisiz, farklı ölçümler karışmış
s3-E|+|.|-|S:motor null S:quality null|276.4.10|Tedavisiz Parkinson kontrolü
s3-F|+|+|-|S:early voice S:inverse correlation|219.3.8.9.10|Zaman ve korelasyon yönü doğrulandı
s4-A|++|.|false|S:FA first C:FA second S:atrophy detection|158.6 270.8.9|İkinci çalışmada hacim, FA değil
s4-B|++|+-|partial|S:ML classification S:diarization S:test accuracy P:AUROC scope P:across languages|92.7.8.9 144.6.11.14|Prompt kalıntısı ve erken evre sınırlaması kaybı
s4-C|++|.|partial|S:first odds S:second odds S:direction S:sample size U:outcome difference|226.4.5.10.11 233.2.4.8|İki odds sonucunun farklı sonlanım olduğu desteklenmiyor
s4-D|+|+|-|S:nDNA S:mtDNA copies S:deletions|142.7|Üç plazma ölçümü
s4-E|+|.|-|S:EV null S:motor association|73.6.7|Üriner skor null sonucu eksik, aktarılan iki ilişki destekli
s4-F|-+|.|-|S:preliminary accuracy S:external validation|284.11 300.13.14.15|ABNORMAL yalnız ikinci makalede, eşleme değiştirilmiyor
s4-Z|+|-|-|S:architecture S:ranking P:average accuracy|143.4.5.6.7.8|Birinci veri setinin ortalaması genelleştirilmiş
s5-A|++|.|false|S:first association S:second association C:consistent HR S:design difference S:sample difference|81.3.5.7 126.3.8.9.10|İkinci araştırmada OR var, ortak HR yok
s5-B|++|.|partial|P:global significance S:pooled increase S:global driver U:pooled driver|246.4.5.8.9 264.3.5.9|Tek bir nüfus açıklaması iki çalışmaya genellenmiş
s5-C|+|+|-|S:overall null P:amlodipine S:other dihydropyridines S:cohort|257.2.7.8.10.11.12.14|Gecikmesiz amlodipin sonucu farklı, beş yıllık gecikme belirtilmemiş
s5-D|.|++-|-|S:2023 share S:2025 share S:increase C:2026 peak|.|Kısmi yıl zirve değil
s5-E|.|++|-|S:2023 share S:2026 share S:endpoint increase U:sampling attribution U:classification attribution U:date attribution|.|Örnekleme ve etiketleme sınırlılıkları neden olarak sunulmuş
s5-F|+|.|-|S:stage difference U:metabolic explanation S:adjustment S:reverse causality risk S:validation|259.10.13.14.15|Metabolik açıklama desteklenmiyor
s5-Z|+|+|-|P:prevalence P:incidence C:aging driver P:mortality|297.6.7.15.19|Yaş standardizasyonu eksik, vaka ve ölüm sürücüleri karışmış
s6-A|+|.|-|S:MRI validation|166.4.9.11.12|STN DBS tahminleri ile sınırlı
s6-B|.|-|-|P:sample year S:theme diversity U:validation deficit|.|Örneklem dönemi ve doğrulama kapsamı belirsiz"""

def annotate(d,raw):
    rows=[]
    for line in AUDIT.splitlines():
        k,link,num,cmp,atoms,checked,note=line.split("|")
        call=raw[k]
        text=call["raw"]
        require(call["eos"] and text and text==text.strip() and text.endswith(".") and
                not re.search(r"[.!?]\s+[A-Z]",text),"Not a single complete sentence")
        # Resolve all locked planner addresses, even noncontributing ones.
        papers=list(dict.fromkeys(key[:4] for key in call["anchors"]))
        require(len(link.replace(".",""))==len(papers),"link denominator")
        pmids=[d["cards"][p]["pmid"] for p in papers]
        ev=[]
        for group in checked.split():
            if group==".":
                ev=[str({y:v["value"] for y,v in d["stats"].items() if y.endswith("-epidemiology")}),
                    "Plan 003 release and Plan 006 S4 sample metadata"]
                continue
            i,*ns=map(int,group.split("."))
            p=f"P{i:03}"
            require(p in papers,"unassigned source")
            for n in ns:
                s=d["cards"][p]["sentences"][n-1]
                require(s["text"] in call["chat"],"outside prompt")
                ev.append(s["sid"]+" "+s["text"])
        atoms=re.split(r" (?=[SPUCM]:)",atoms)
        require(all(a[:2] in ("S:","P:","U:","C:","M:") for a in atoms),"atom code")
        labels=[a[0] for a in atoms]
        keep=set(labels)<={"S","M"} and "-" not in link and "-" not in num
        citation="[PMID: "+", ".join(pmids)+"]" if papers else (
            "[Corpus methods]" if k.startswith("s0") else "[Corpus statistics]")
        rows.append(dict(id=k,call_id=call["call"],tier="T2",commit=COMMIT,
            model=read(CONFIG)["model"]["revision"],prompt_sha=call["chat_sha"],
            raw_sha=sha(text.encode()),start=0,end=len(text),text=text,words=len(text.split()),
            citation=citation,pmids=pmids,planner_anchors=list(call["anchors"]),
            evidence="\n".join(ev),context="\n".join(d["cards"][p]["title"]+"\n"+
                " ".join(s["text"] for s in d["cards"][p]["sentences"]) for p in papers),
            themes=sorted({d["cards"][p]["primary_theme"] for p in papers}),
            kind=cmp,atoms=atoms,numeric=num,link=link,agent=note,
            inclusion="keep" if keep else "remove",researcher="",review_note="",
            errors=[],risks=[note," / ".join(atoms)]))
    require([r["id"] for r in rows]==[k for k,j in jobs(d)],"locked job order")
    return rows


def render(d,rows):
    parts=[]
    for section in d["sections"]:
        lines=[r["text"]+" "+r["citation"] for r in rows if r["id"][:2]==section["key"]]
        if lines:
            parts.extend(["## "+section["title"]," ".join(lines)])
    return "\n\n".join(parts)+"\n"


def metrics(rows):
    pmids={p for r in rows for p in r["pmids"]}
    themes={t for r in rows for t in r["themes"]}
    labels=Counter(a[0] for r in rows for a in r["atoms"])
    n=sum(labels[x] for x in "SPUC")
    bio=[r for r in rows if r["pmids"]]
    links="".join(r["link"] for r in bio)
    num="".join(r["numeric"] for r in rows if not r["id"].startswith("s0")).replace(".","")
    def ratio(a,b):
        return f"{a}/{b} ({a/b:.2%})" if b else "N/A"
    comp=[r for r in rows if r["kind"]!="-"]
    nulls={"s1-E","s2-D","s3-E","s4-D","s5-C"}
    ids={r["id"] for r in rows}
    # Diagnostic only. C03 and C06 merge distinct findings. C11 was not regenerated.
    divergent={"s3-A","s3-C","s3-D"}
    return dict(divergence_attempts=ratio(len(ids & divergent),3),
        divergence_preserved=ratio(sum(r["id"] in divergent and r["inclusion"]=="keep" for r in rows),3),
        scientific_sections=len({r["id"][:2] for r in rows if r["id"][1] in "12345"}),
        citation_correctness=ratio(sum(all(a.startswith("S:") for a in r["atoms"]) and
            "-" not in r["link"] for r in bio),len(bio)),
        sentences=len(rows),words=sum(r["words"] for r in rows),
        scientific_atoms=n,**{x:labels[x] for x in "SPUC"},
        support=ratio(labels["S"],n),unique_pmids=len(pmids),theme_coverage=ratio(len(themes),8),
        themes=sorted(themes),pmid_coverage=ratio(len(pmids),300),
        completeness=ratio(sum(len(r["atoms"]) for r in bio),
            sum(len(r["atoms"]) for r in rows if not r["id"].startswith(("s0","s6-B","s5-D","s5-E")))),
        artifact_linkage=ratio(sum(len(r["atoms"]) for r in rows if r["citation"] and r["evidence"]
            and not r["id"].startswith("s0")),n),link_contribution=ratio(links.count("+"),len(links)),
        full_sentence_links=ratio(sum(len(r["pmids"]) for r in bio if
            all(a.startswith("S:") for a in r["atoms"]) and "-" not in r["link"]),len(links)),
        numeric=ratio(num.count("+"),len(num)),comparisons=len(comp),
        supported_comparisons=ratio(sum(r["kind"]=="method" for r in comp),len(comp)),
        null_mentions=ratio(sum(r["id"] in nulls for r in rows),5),
        qualified_nulls=ratio(sum(r["id"] in nulls and r["inclusion"]=="keep" for r in rows),5),
        licensed_pairs=ratio(len(comp),16),direct_contradiction_retention="N/A",
        provenance=ratio(len(rows),len(rows)))


def build():
    path=ROOT/"plan006-b0-v4-t2-share.zip"
    require(sha(path.read_bytes())==DIGEST,"Unexpected export")
    t2_review(path)
    d,earlier,old=inspect_bundle(ROOT)
    out=ROOT/DIGEST[:16]/"whole_sentences"
    out.mkdir(exist_ok=True)
    with zipfile.ZipFile(path) as z:
        state=json.loads(z.read("state.json"))["data"]
        require(state["commit"]==COMMIT and state["config"]==old["config"] and
                state["assets"]==old["assets"] and len(state["completed"])==34
                and sorted(state["completed"])==sorted(dict(jobs(d))),"binding")
        raw={k:json.loads(z.read("batch-"+k+".json"))["data"] for k in state["completed"]}
    # A uses only the locked queue and call data, before scientific assessment.
    direct=[]
    for k,j in jobs(d):
        ps=list(dict.fromkeys(t[:4] for t in j["anchors"]))
        tag="[PMID: "+", ".join(d["cards"][p]["pmid"] for p in ps)+"]" if ps else (
            "[Corpus methods]" if k.startswith("s0") else "[Corpus statistics]")
        direct.append(dict(id=k,text=raw[k]["raw"],citation=tag))
    first=render(d,direct)
    rows=annotate(d,raw)
    require(first==render(d,rows),"scientific intervention in A")
    kept=[r for r in rows if r["inclusion"]=="keep"]
    lost=[r for r in rows if r["inclusion"]=="remove"]
    require(all(raw[r["id"]]["raw"]==r["text"] for r in kept),"modified")
    second=render(d,kept)
    for name,body in [("A_unfiltered",first),("B_verified_pending_review",second)]:
        (out/(name+".md")).write_bytes(body.encode())
    table(out/"sentence_audit.csv",rows)
    table(out/"excluded.csv",lost)
    table(out/"accepted_provenance.csv",kept)
    table(out/"claim_audit.csv",[dict(call=r["id"],atom=i,facet=a[2:],label=a[0],
          in_B=r["inclusion"]=="keep",sentence=r["text"],agent_note=r["agent"],researcher="")
          for r in rows for i,a in enumerate(r["atoms"],1)])
    empty=[b for k,b in earlier.items() if "-T1-" in k and k.replace("-T1","") not in raw]
    require(len(empty)==4 and all(b["rows"][0]["errors"] for b in empty),"fallback")
    table(out/"missing_slots.csv",[dict(call=b["call"],raw=b["raw"],errors=b["rows"][0]["errors"]) for b in empty])
    a,b=metrics(rows),metrics(kept)
    m=dict(A=a,B=b,deleted=len(lost),removed_words=a["words"]-b["words"],
           removed_fraction=1-b["words"]/a["words"],agent_scientific_words=0,
           within_sentence_edits=0,hash_A=sha(first.encode()),hash_B=sha(second.encode()))
    table(out/"metrics.csv",[dict(metric=k,A=v,B=b[k]) for k,v in a.items()])
    (out/"metrics.json").write_bytes(encode(m))
    (out/"statistics.json").write_bytes(encode(d["stats"]))
    page=review(rows).replace("decisions.json","whole_decisions.json")
    page=page.replace("<article ","<details><summary>A · Unfiltered</summary><pre>"+escape(first)+
        "</pre></details><details><summary>B · Agent-filtered, pending review</summary><pre>"+
        escape(second)+"</pre></details><article ",1)
    (out/"review.html").write_bytes(page.encode())
    print(m)
    return rows


if __name__=="__main__":
    build()
