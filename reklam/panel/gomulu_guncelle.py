"""veri.json'u index.html içindeki gömülü kopyaya yazar (panel dosyadan açıldığında da güncel görünsün)."""
import json, pathlib, re
d = pathlib.Path(__file__).parent
veri = json.dumps(json.loads((d / "veri.json").read_text(encoding="utf-8")), ensure_ascii=False)
html = (d / "index.html").read_text(encoding="utf-8")
html, n = re.subn(r'(<script type="application/json" id="gomulu">).*?(</script>)',
                  lambda m: m.group(1) + veri.replace("</", "<\\/") + m.group(2), html, flags=re.S)
assert n == 1, "gömülü veri bloğu bulunamadı"
(d / "index.html").write_text(html, encoding="utf-8")
print("index.html güncellendi")
