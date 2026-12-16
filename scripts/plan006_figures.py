"""Report figures from local Plan 006 tables. Optional offline plotting environment."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

root=Path("results/plan006/report_handoff")
navy,teal,blue,gold,red,gray="#152f49","#00796f","#365581","#f2bd62","#ac3951","#53687c"
plt.rcParams.update({"font.family":"DejaVu Sans","text.color":navy,"svg.fonttype":"none","svg.hashsalt":"006"})
def read(name):
    with (root/(name+".csv")).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def txt(x,y,t,size=12,c=navy,b=False,align="left"):
    return ax.text(x,y,t,fontsize=size,color=c,weight="bold" if b else "normal",ha=align,va="center")

def page(n,title,sub,foot):
    global fig,ax
    fig=plt.figure(figsize=(12,6.75))
    ax=fig.add_axes([0,0,1,1],xlim=(0,100),ylim=(0,100))
    ax.axis("off")
    txt(5,94,f"PARKINSON    /    GÖREV B                                      0{n}    ·    06",10,teal,True)
    txt(5,85,title,21,navy,True)
    txt(5,78,sub,11,gray)
    ax.plot([5,95],[10,10],color="#d9e4e9")
    txt(5,5.5,foot,10,gray)

def save(name):
    for ext in ("png","svg"):
        fig.savefig(root/(name+"."+ext),dpi=300,metadata={"Date":None} if ext=="svg" else {})
    svg=root/(name+".svg")
    svg.write_text("\n".join(line.rstrip() for line in svg.read_text(encoding="utf8").splitlines())+"\n",encoding="utf8")
    with Image.open(root/(name+".png")) as im:
        assert im.size==(3600,2025) and abs(im.info["dpi"][0]-300)<1
    fig.canvas.draw()
    for t in ax.texts:
        assert t.get_window_extent().x1<fig.bbox.x1,t.get_text()
    plt.close(fig)

def bar(x,y,length,height,color):
    ax.barh(y,length,left=x,height=height,color=color)

page(1,"Özgün kaynaklardan doğrulanabilir cümlelere","Qwen2.5-7B-Instruct  ·  NF4  ·  L4  ·  Greedy decoding","Her kabul edilen cümle ham üretime bağlıdır. Bilimsel destek ve metin kökeni ayrı denetlenir.")
for i,(name,note) in enumerate([
("Kaynaklar","300 özgün abstract  ·  8 birincil tema  ·  23 alt küme"),
("Qwen ön taraması","300 girdi  ·  105 geçerli seçim  ·  195 eksik kayıt"),
("Kanıt planı","Model adayları + konu, tasarım ve null bulgu denetimi"),
("Özgün kaynağa dönüş","B0-v5 için 32 ana ve 8 yedek tam abstract"),
("Bağımsız üretim","Tekil bulgular ve ilişki ayrı çağrılar  ·  54 görev + 7 retry"),
("Denetim ve birleştirme","Tam cümle filtresi  ·  PMID eşlemesi  ·  D ve ayrı post-hoc E")]):
    y=68-i*10
    if i==0: ax.plot([7,7],[18,68],color="#c5d8df",zorder=0)
    ax.scatter(7,y,s=420,color=teal if i in (1,4) else navy)
    txt(7,y,str(i+1),11,"white",True,"center")
    txt(11,y,name,12,navy,True)
    txt(41,y,note,11)
save("01_architecture")

page(2,"Geçerli şema, bilimsel bağlamı garanti etmedi","Aynı 10 geliştirme abstract’ı ve önceden kaydedilmiş 26 bilgi birimi","V1 tam korunumuna ID yedeği dahildir. Prompt ve decoding birlikte değişti. Değerlendirme agent tabanlıdır.")
for i,row in enumerate(read("pilots")):
    y=65-i*19
    txt(5,y-3,row["pilot"],13,navy,True)
    for j,(k,n,c) in enumerate([("schema",10,blue),("retained",26,teal)]):
        val=int(row[k])
        bar(33,y-6*j,51,4,"#edf2f5")
        bar(33,y-6*j,51*val/n,4,c)
        txt(17,y-6*j,["İlk şema","Tam korunum"][j],11,c)
        txt(86,y-6*j,f"{val}/{n}",12,c,True)
save("02_pilots")

page(3,"Bilimsel önerme desteği","B0-v4 son T2 ile B0-v5 ilk ana çağrılar  ·  B0-v5’te üç korpus istatistiği hariç","Farklı görev ve kaynaklar kullanıldı. Betimsel oranlar nedensel üstünlük veya atıf doğruluğu göstermez.")
for j,(label,c) in enumerate(zip(["Tam destek","Kısmi","Desteksiz","Çelişen"],[teal,gold,blue,red])):
    bar(5+j*22,68,2,3,c)
    txt(8+j*22,68,label,11)
for i,row in enumerate(read("support")):
    y=51-i*26
    nums=[int(row[k]) for k in ("S","P","U","C")]
    txt(5,y+8,row["arm"]+"    •    n = "+str(sum(nums)),12,navy,True)
    txt(95,y+8,f"{100*nums[0]/sum(nums):.1f}% tam destek",12,teal,True,"right")
    x=5
    for k,c in zip(nums,[teal,gold,blue,red]):
        w=90*k/sum(nums)
        bar(x,y,w,8,c)
        if w>=3:txt(x+w/2,y,str(k),11,navy if c==gold else "white",True,"center")
        else:txt(x+w/2,y-6,str(k),11,c,True,"center")
        x+=w
save("03_support")

page(4,"Kaynak kapsamı aşamaya göre değişiyor","Benzersiz PMID sayıları  ·  Her satır 300 özgün çalışma üzerinden","Doğrusal eleme zinciri yok. V5’in 40 kaynağından 19’u geçerli Stage A seçimidir. D ve E aynı 22 çalışmaya dayanır.")
counts={r["stage"]:int(r["n"]) for r in read("coverage")}
for i,(k,label) in enumerate([("processed","Korpus"),("stage_A","Qwen ön tarama girdisi"),("selection","Geçerli bireysel seçim"),("v4_T0","B0-v4 ilk bölüm girdisi"),("v4_T2","B0-v4 T2 girdisi"),("v5_actual","B0-v5 ana + yedek"),("cited","D ve E atıfları")]):
    y=68-i*8.1
    txt(5,y,label,11)
    bar(34,y,52,4.6,"#edf2f5")
    bar(34,y,52*counts[k]/300,4.6,blue if i<3 else teal)
    txt(93,y,str(counts[k]),12,navy,True,"right")
save("04_coverage")

page(5,"Yayın yılına göre birincil tema payları","Hücreler yıl içi yüzdeyi gösterir  ·  Otomatik sınıflar  ·  Yıl tabakalı, açık erişim ve lisans filtreli örneklem","* 2026 verisi 8 Kasım’da kesildi. Yayın yılı çalışma zamanı değildir. Dağılım tüm literatüre genellenemez.")
data=read("themes")
for i,label in enumerate(["2023 · 75","2024 · 71","2025 · 75","2026* · 79","Toplam"]):
    txt(40+i*12,70,label,11,navy,True,"center")
for j,(k,label) in enumerate(zip("genetics symptoms treatment diagnosis computational rehabilitation epidemiology progression".split(),["Genetik ve mekanizmalar","Belirtiler","Tedavi","Tanı ve biyobelirteçler","Görüntüleme ve hesaplama","Rehabilitasyon","Epidemiyoloji","İlerleme ve prognoz"])):
    y=63-j*6.4
    txt(5,y,label,11)
    cells=[r for r in data if r["theme"]==k]
    for i,r in enumerate(cells):
        v=float(r["percent"])
        bar(34.2+12*i,y,11.6,5.9,plt.cm.BuGn(0.08+v/45))
        txt(40+i*12,y,f"%{v:.1f}",11,"white" if v>22 else navy,False,"center")
    txt(88,y,str(sum(int(r["n"]) for r in cells)),11,navy,True,"center")
save("05_themes")

page(6,"Ham üretim ile editoryal seçimi ayrı okuyun","Bilimsel metin Qwen üretimidir. Seçim, sıralama ve kaynak kontrolü sonradan yapılmıştır.","Kilitli RELATION sonucu 0/8. E’de yalnız talamus karşılaştırması iki öncülüyle birlikte incelendi.")
for i,(k,name,n,detail) in enumerate([
("A","Ham model çıktısı","61 çağrı","46 ana + 8 yedek + 7 retry"),
("B","Mekanik birleştirme","33 cümle","Ana görevlerin son teknik geçişleri"),
("C","B0-v5 seçimi","382 kelime","17 tam cümle  ·  16 PMID"),
("D","Bütünleşik taslak","589 kelime","C + 9 önceki Qwen cümlesi  ·  22 PMID"),
("E","Post-hoc duyarlılık","624 kelime","D + 1 bağlama bağlı ilişki  ·  22 PMID")]):
    y=66-11.5*i
    bar(5,y,90,9,"#e5f3f0" if i==4 else "#edf2f5")
    txt(7,y,k,15,teal,True)
    txt(12,y,name,12,navy,True)
    txt(42,y,n,12,teal,True)
    txt(60,y,detail,10)
save("06_versions")
