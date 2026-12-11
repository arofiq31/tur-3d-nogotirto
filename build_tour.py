# Builds the 360 walk-through page (Pannellum) from the panoramas rendered by b_room2/b_interior2 (PANO mode, image centre = -z, right = -x).
import json, math, os, shutil
from PIL import Image
Y2 = 4.5
S = {  # id: (title, floor, cam x, z, eye y, floor y, look-at (x, z))
 'foyer': ('Foyer & tangga', 1, 10.6, 6.2, 1.5, 0.0, (9.6, 9.5)), 'tamu': ('Ruang tamu (void)', 1, 9.8, 9.2, 1.5, 0.0, (10.0, 13.2)),
 'mush': ('Mushola', 1, 5.8, 8.7, 1.5, 0.0, (5.8, 7.3)), 'makan': ('Dapur & ruang makan', 1, 3.2, 12.55, 1.5, 0.0, (0.6, 10.8)),
 'tidurtamu': ('Kamar tamu', 1, 3.9, 8.6, 1.5, 0.0, (1.4, 7.8)), 'teras': ('Teras belakang', 1, 7.2, 15.6, 1.5, 0.0, (6.6, 18.6)),
 'jakuzi': ('Jakuzi', 1, 11.45, 18.8, 1.5, 0.0, (9.0, 18.6)),
 'selasar': ('R. keluarga (dekat tangga)', 2, 6.2, 10.0, 6.05, Y2, (6.3, 16.8)), 'balkondepan': ('Balkon depan', 2, 4.8, 3.0, 5.99, 4.49, (4.8, 0.0)), 'kmatas': ('KM/WC 3 (dekat kamar anak)', 2, 10.95, 16.3, 6.0, Y2, (11.9, 17.0)), 'wic': ('Walk-in closet', 2, 2.3, 16.2, 6.0, Y2, (2.3, 17.8)), 'kmutama': ('KM utama', 2, 1.95, 18.6, 6.0, Y2, (2.7, 18.9)), 'teras2u': ('Teras samping utara', 2, 0.65, 8.6, 6.0, Y2, (0.65, 5.0)), 'depan': ('Teras depan (portico)', 1, 11.07, 3.35, 1.95, 0.4, (11.07, 0.0)), 'halaman': ('Halaman depan', 1, 8.6, 3.1, 1.6, 0.0, (8.6, 6.0)), 'carportdpn': ('Carport depan', 1, 4.2, 3.4, 1.55, 0.0, (4.2, 0.0)), 'kmbawah1': ('KM/WC 1', 1, 10.6, 13.8, 1.5, 0.0, (11.9, 13.8)), 'kmbawah': ('KM/WC 2', 1, 10.6, 14.9, 1.5, 0.0, (11.9, 14.9)), 'gudang': ('Gudang', 1, 10.4, 16.72, 1.5, 0.0, (11.9, 16.7)), 'carportblk': ('Carport belakang', 1, 3.0, 16.2, 1.5, 0.0, (3.0, 19.5)), 'keluarga': ('R. keluarga (TV & balkon)', 2, 6.3, 16.35, 6.0, Y2, (5.0, 14.8)),
 'balkonblk': ('Balkon belakang', 2, 6.5, 17.3, 6.0, Y2, (7.2, 19.4)), 'servis': ('Area servis', 2, 4.6, 18.3, 6.0, Y2, (6.8, 18.9)),
 'tidurutama': ('Kamar utama', 2, 3.9, 11.0, 6.0, Y2, (1.2, 12.6)), 'anak1': ('Kamar anak 1', 2, 8.4, 17.95, 6.0, Y2, (11.2, 18.9)),
 'anak2': ('Kamar anak 2', 2, 9.6, 15.35, 6.0, Y2, (11.5, 14.2)), 'anak3': ('Kamar anak 3', 2, 4.0, 9.8, 6.0, Y2, (2.0, 8.6)),
 'office': ('Office', 2, 4.0, 6.85, 6.0, Y2, (2.9, 4.4))}
L = [  # (from, to, door point x, z, height above that floor)
 ('foyer', 'tamu', 9.9, 8.4, 0.9), ('foyer', 'mush', 6.9, 8.1, 0.9), ('foyer', 'selasar', 8.9, 6.3, 2.6),
 ('tamu', 'foyer', 10.6, 6.6, 0.9), ('tamu', 'mush', 6.9, 8.6, 0.9), ('tamu', 'makan', 5.6, 11.4, 0.9), ('tamu', 'teras', 7.2, 13.25, 0.9),
 ('mush', 'foyer', 7.2, 7.6, 0.9), ('mush', 'makan', 4.6, 10.4, 0.9),
 ('makan', 'mush', 5.3, 9.3, 0.9), ('makan', 'tamu', 8.2, 10.6, 0.9), ('makan', 'teras', 6.2, 13.25, 0.9), ('makan', 'tidurtamu', 3.9, 9.1, 0.9),
 ('tidurtamu', 'makan', 3.9, 9.15, 0.9), ('teras', 'tamu', 6.7, 13.3, 0.9), ('teras', 'jakuzi', 8.67, 17.95, 0.9), ('jakuzi', 'teras', 8.67, 17.95, 0.9),
 ('selasar', 'foyer', 8.2, 8.9, -0.8), ('selasar', 'office', 4.52, 6.87, 0.9), ('selasar', 'anak3', 4.52, 9.82, 0.9),
 ('selasar', 'tidurutama', 4.52, 10.94, 0.9), ('selasar', 'balkondepan', 5.785, 6.28, 0.9), ('keluarga', 'kmatas', 9.075, 16.52, 0.9), ('kmatas', 'keluarga', 10.4, 16.3, 0.9), ('tidurutama', 'wic', 0.96, 14.56, 0.9), ('wic', 'tidurutama', 0.96, 14.56, 0.9), ('wic', 'kmutama', 1.89, 17.89, 0.9), ('kmutama', 'wic', 1.89, 17.89, 0.9), ('tidurutama', 'teras2u', 0.9, 10.375, 0.9), ('teras2u', 'tidurutama', 0.9, 10.375, 0.9), ('foyer', 'depan', 10.6, 4.45, 0.9), ('depan', 'carportdpn', 7.6, 3.0, 0.9), ('depan', 'halaman', 9.7, 3.1, 0.5), ('halaman', 'depan', 10.3, 3.3, 0.9), ('halaman', 'carportdpn', 6.9, 3.4, 0.9), ('carportdpn', 'halaman', 6.9, 3.4, 0.9), ('carportdpn', 'depan', 8.6, 2.8, 0.9), ('depan', 'foyer', 10.6, 4.45, 0.9), ('teras', 'kmbawah1', 9.095, 13.68, 0.9), ('kmbawah1', 'teras', 9.095, 13.68, 0.9), ('teras', 'kmbawah', 9.095, 14.9, 0.9), ('kmbawah', 'teras', 9.095, 14.9, 0.9), ('teras', 'gudang', 9.095, 17.28, 0.9), ('gudang', 'teras', 9.095, 17.28, 0.9), ('teras', 'carportblk', 5.3, 15.2, 0.9), ('carportblk', 'teras', 5.6, 15.2, 0.9), ('balkondepan', 'selasar', 5.785, 6.28, 0.9), ('selasar', 'keluarga', 6.3, 14.6, 0.9),
 ('keluarga', 'selasar', 6.2, 11.8, 0.9), ('keluarga', 'balkonblk', 6.75, 16.85, 0.9), ('keluarga', 'anak2', 9.0, 15.37, 0.9),
 ('keluarga', 'anak1', 8.47, 16.925, 0.9), ('keluarga', 'servis', 5.1, 16.85, 0.9),
 ('balkonblk', 'keluarga', 6.75, 16.85, 0.9), ('servis', 'keluarga', 5.1, 17.6, 0.9), ('tidurutama', 'selasar', 4.52, 10.94, 0.9),
 ('anak1', 'keluarga', 8.47, 16.925, 0.9), ('anak2', 'keluarga', 9.15, 15.37, 0.9), ('anak3', 'selasar', 4.52, 9.82, 0.9), ('office', 'selasar', 4.52, 6.87, 0.9)]
def yp(sid, x, z, h):
    t, fl, cx, cz, cy, fy, _ = S[sid]
    yaw = math.degrees(math.atan2(cx - x, cz - z)); d = math.hypot(cx - x, cz - z)
    return round(yaw, 1), round(math.degrees(math.atan2(fy + h - cy, max(d, 0.3))), 1)
SRC = '/home/claude/work/r3d/pano'; OUT = '/home/claude/work/tour'
scenes = {}; have = []
for sid, (t, fl, cx, cz, cy, fy, lk) in S.items():
    src = f'{SRC}/{sid}.jpg'
    if not os.path.exists(src): continue
    Image.open(src).convert('RGB').save(f'{OUT}/pano/{sid}.jpg', quality=84, optimize=True, progressive=True); have.append(sid)
for sid in have:
    t, fl, cx, cz, cy, fy, lk = S[sid]
    hs = []
    for a, b, x, z, h in L:
        if a == sid and b in have:
            yw, pt = yp(sid, x, z, h); hs.append({'pitch': pt, 'yaw': yw, 'type': 'scene', 'text': S[b][0], 'sceneId': b, 'targetYaw': 'sameAzimuth'})
    scenes[sid] = {'title': t, 'floor': fl, 'panorama': f'pano/{sid}.jpg', 'type': 'equirectangular', 'yaw': yp(sid, lk[0], lk[1], 1.5)[0], 'pitch': -4, 'hfov': 105, 'hotSpots': hs}
html = open(f'{OUT}/template.html').read().replace('/*SCENES*/{}', json.dumps(scenes, ensure_ascii=False))
open(f'{OUT}/index.html', 'w').write(html)
print('scenes', len(scenes), sorted(have), 'size MB', round(sum(os.path.getsize(f'{OUT}/pano/{s}.jpg') for s in have) / 1e6, 1))
