"""Ferrari tarzı "YENİ YILDA BİZİM TELEFONCU" planı: yazı ve kesme listesi.
Ritim referanstan: 30 fps, vuruş = 13 kare (0,433 sn). Hook 131 kare, sonra her 13 karede bir kesme.
"""
FPS, W, H = 30, 1080, 1920
BEAT = 13
HOOK_BG = ("21_idkmih.mov", 0.0)           # (klip, başlangıç sn): turuncu raflar, yavaş yakınlaşma
# (satır, yazı, parça başlangıç, bitiş, vuruş no) -> vuruş no 1..9, kare = no*13
PARCALAR = [
    (0, "YENİ YILDA", 0, 4, 1), (0, "YENİ YILDA", 5, 10, 2),
    (1, "BİZİM", 0, 1, 3), (1, "BİZİM", 1, 2, 4), (1, "BİZİM", 2, 3, 5),
    (1, "BİZİM", 3, 4, 6), (1, "BİZİM", 4, 5, 7),
    (2, "TELEFONCU", 0, 9, 8),
    (3, "PENDİK · TUZLA", 0, 14, 9),
]
SATIR = {0: ("YENİ YILDA", (255, 214, 0), 0.80), 1: ("BİZİM", (255, 255, 255), 0.94),
         2: ("TELEFONCU", (255, 255, 255), 0.94), 3: ("PENDİK · TUZLA", (255, 255, 255), 0.50)}
# 13 kesme, her biri 13 kare, hook'tan (kare 131) sonra. (klip, başlangıç sn)
KESMELER = [("17_y8t9ug.mov", 3.4), ("08_mdzq49.mov", 2.2), ("09_ugoiv5.mov", 2.0), ("10_5tclc3.mov", 3.0),
            ("04_ydua9i.mov", 1.5), ("11_q0tb80.mov", 6.0), ("20_ahxdna.mov", 5.0), ("01_12iiqy.mov", 1.5),
            ("12_j8i9ih.mov", 2.0), ("02_spxop0.mov", 2.3), ("21_idkmih.mov", 3.0), ("18_2jbri7.mov", 2.0)]
