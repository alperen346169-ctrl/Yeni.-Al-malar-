import json, datetime, os
# Dükkan Reels (müşteri iletişimi), 3 hikâye, Alperen'in günlük edit videosu.
# Kural: taksit, fiyat, indirim, garanti, takas yok. Müşteri yüzü yalnız onayla.
REELS = [
 ("Müşteri yeni telefonunu alıyor: ilk tepki","Kapıdan giriş, telefon seçimi, kutu açılışı, müşterinin tepkisi (onaylı)"),
 ("Hangi rengi seçsem?","Çalışan 3 rengi elinde tutar, müşteriye sorar, müşteri seçer"),
 ("Yılbaşı hediyesi arayan müşteriye öneri","Müşteri hediye için gelir, çalışan öneri yapar, hediye telefonu seçilir"),
 ("Kutu açılışı müşteriyle","Kutu açılır, kurulum, müşteri gülümser"),
 ("Kılıf ve cam seçimi","Aksesuar duvarı, çalışan telefona uygun kılıf gösterir"),
 ("iPhone 16 mı 17 mi? Çalışan anlatıyor","Müşteri sorar, çalışan iki telefonu yan yana anlatır"),
 ("Hediye kutusu hazırlığı","Telefon kutusu hediye paketlenir, kurdele, not kartı"),
 ("Pendik şubesinde bir gün","Açılış, vitrin, ilk müşteri, öğle yoğunluğu"),
 ("Tuzla şubesinde bir gün","Açılış, vitrin, müşteri, ekip"),
 ("Hediye alıp giden müşteriler","Kapıdan hediye kutusuyla çıkış, mutlu müşteriler (onaylı)"),
 ("Vitrin hazırlığı: yılbaşı köşesi","Vitrin süslemesi, telefonların dizilişi"),
 ("WhatsApp'tan yazan müşteri dükkanda","Müşteri WhatsApp'tan yazıp geldi, çalışan telefonu hazır bekletmiş"),
 ("Müşteri sorusu: eski telefonumdan veri aktarılır mı?","Çalışan kurulum sırasında verileri taşır"),
 ("Ekip tanıtımı: 6 kişi, tek aile","Çalışanlar tek tek kendini tanıtır"),
 ("Yılbaşına son günler: hediye aradığın telefon burada","Vitrin, çalışanlar, müşteri cümleleri"),
 ("Son gün hediye alanlar","Kapıda yoğunluk, paketleme, çıkış"),
 ("Yılbaşı gecesi öncesi son telefonlar","Vitrinin son hali, çalışan mesajı"),
 ("2027'ye girerken: teşekkürler","Ekip toplu, teşekkür mesajı"),
 ("Yeni yıl ilk müşterisi","İlk müşteri, ilk telefon"),
 ("Müşteri yorumları","Mutlu müşteri cümleleri (onaylı)"),
 ("Haftanın en çok sorulan sorusu","Müşteri sorusu, çalışan cevabı"),
]
EDIT = [
 ("2: Hepsi bir arada (telefon, ikinci el, aksesuar)","Vitrin, çekmeceli ikinci el bölümü, aksesuar duvarı, kasa"),
 ("3: Rengini seç, kutusundan çıksın","Renkli kutular hızlı sıra, telefon çevirme"),
 ("1: 2009'dan beri aynı adres","Tabela, vitrin, kapı açılışı (hazır sahneler)"),
 ("4: Yerinde teslim, anında kurulum","Kutu açılır, kurulum (çekim lazım, onaylı müşteri)"),
 ("Yapay zekâ: hediye kutusu açılır, telefon yükselir","Blender ya da yapay zekâ videosu + dükkân görüntüsü"),
 ("7: İki şube, tek ekip (Pendik, Tuzla)","İki şubenin dış çekimi (Tuzla çekimi lazım)"),
 ("8: Her saat WhatsApp'tan yaz","WhatsApp ekran kaydı, müşteri bilgisi gizli"),
 ("Yılbaşı geri sayım: vitrinde 10 renk","Renk sıralaması, geri sayım yazısı"),
 ("Yapay zekâ: kar yağan Pendik vitrin","Yapay zekâ sahne + gerçek vitrin"),
 ("Sinematik: telefonun kutudan çıkışı","Makro çekim, yavaş çekim (çekim lazım)"),
 ("Ferrari ritmi: yeni yıl listesi","Harf düşüşü, hazır klipler"),
 ("Mercedes sade lüks: hayalindeki iPhone","Seçilmiş en iyi sahneler"),
 ("Hediye rehberi: kime hangi telefon?","Anne, baba, sevgili, çocuk için 4 kısa kesit"),
 ("Yapay zekâ: 2027 geliyor, yeni telefon","Yapay zekâ geçiş + vitrin"),
 ("Müşteri teslim kurgusu #2","Teslim sahneleri (onaylı müşteri)"),
 ("Ekip kısa montaj: sabahtan akşama","Zaman hızlandırma, açılıştan kapanışa"),
 ("Yılbaşı gecesi mesajı","Sade, sıcak, teşekkür"),
 ("2026 özet: bu yıl neler oldu","Yıl içindeki en iyi anlar"),
 ("Yeni yıl, yeni telefon","İlk hafta teması"),
 ("Müşteri yorumları montajı","Onaylı yorumlar"),
 ("Haftanın en iyi 5 sahnesi","Haftalık derleme"),
]
STORY = [
 ["Sabah: vitrin ve açılış","Öğlen: bugünün telefonu / rengi","Akşam: WhatsApp'tan yaz, hediye telefonu bul"],
 ["Sabah: dükkân açılış","Öğlen: bir müşteri sorusu ve cevabı","Akşam: yarın için bir ipucu + WhatsApp"],
 ["Sabah: renkli kutular","Öğlen: çalışan telefonu tanıtıyor","Akşam: yarının ürünü + WhatsApp"],
]
GUN = ["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"]
CEKIM_GUNU = {2,6}  # Çarşamba, Pazar: Alperen çekim günü (B-roll + yapay zekâ girdisi)
start = datetime.date(2026,12,14)
out=[]
for i in range(21):
    d = start+datetime.timedelta(days=i)
    r = REELS[i%len(REELS)]; e = EDIT[i%len(EDIT)]; s = STORY[i%3]
    kalan = (datetime.date(2026,12,31)-d).days
    tema = "Yılbaşı hediyesi" if kalan>=0 else "Yeni yıl"
    doc = {
      "tarih": d.isoformat(), "gun": GUN[d.weekday()],
      "yilbasinaKalan": kalan, "tema": tema,
      "reels": {"baslik": r[0], "sahne": r[1], "kim": "Dükkan ekibi", "durum": "bekliyor"},
      "hikaye": {"kim": "Dükkan ekibi", "metin": s, "yapilan": 0},
      "edit": {"baslik": e[0], "kaynak": e[1], "kim": "Alperen", "durum": "bekliyor"},
      "cekimGunu": d.weekday() in CEKIM_GUNU,
      "cekimListesi": ["Dükkân: vitrin ve renkli kutular (dikey, 4K)","Çalışan + müşteri anları (onaylı)","Yapay zekâ videosu için dükkân girdisi: sade arka plan, telefon elde"] if d.weekday() in CEKIM_GUNU else [],
      "not": "",
    }
    out.append(doc)
    json.dump(doc, open(f"takvim/{d.isoformat()}.json","w"), ensure_ascii=False, indent=1)
print(len(out))
