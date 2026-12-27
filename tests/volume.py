#!/usr/bin/env python3
"""Compares bluthund with what the system says about a real NTFS volume, then breaks the volume on purpose.
Linux, as root, with ntfs-3g:  tests/volume.py ./bluthund"""
import os, random, struct, subprocess, sys, tempfile

exe = os.path.abspath(sys.argv[1])
random.seed(1)
tmp = tempfile.mkdtemp()
img, mnt = tmp + '/v.img', tmp + '/mnt'
os.mkdir(mnt)

def sh(*a): subprocess.run(a, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def bluthund(path, *words): return subprocess.run([exe, path, *words], capture_output=True)
def small(s): return ''.join(c.lower() if len(c.lower()) == 1 else c for c in s)

def write(name, size):
    os.makedirs(os.path.dirname(mnt + '/' + name), exist_ok=True)
    with open(mnt + '/' + name, 'wb') as f: f.write(os.urandom(size))

with open(img, 'wb') as f: f.truncate(200 << 20)
sh('mkntfs', '-q', '-F', '-c', '4096', img)
sh('ntfs-3g', img, mnt)
write('Fotos/Österreich/Wien/STRASSE Ärger.jpg', 300000)
write('Fotos/😀 lustig.png', 5000)
write('Rechnung 2026 März.pdf', 123456)
write('klein.txt', 100)
write('leer.txt', 0)
write('ПРИВЕТ Ωmega.txt', 7000)
write('x' * 200 + '.dat', 9000)
write('/'.join(f'tief{i}' for i in range(40)) + '/ganz unten.txt', 4097)
os.link(mnt + '/Rechnung 2026 März.pdf', mnt + '/Fotos/Kopie der Rechnung.pdf')
for i in range(200): os.link(mnt + '/klein.txt', mnt + f'/Fotos/noch ein langer Name für dieselbe Datei {i}.txt')
with open(mnt + '/sparse.bin', 'wb') as f:
    f.seek(50_000_000)
    f.write(b'x')
for i in range(5000): write(f'viele/Datei Nr {i}.TXT', i % 9000)
for i in range(0, 5000, 3): os.remove(mnt + f'/viele/Datei Nr {i}.TXT')
truth = {}
for folder, folders, files in os.walk(mnt):
    for n in folders + files:
        p = folder + '/' + n
        truth[p[len(mnt):].replace('/', '\\')] = None if n in folders else os.path.getsize(p)
sh('umount', mnt)

def compare(path, what):
    for words in ['txt', 'ärger strasse', 'ÄRGER', 'привет ωMEGA', '😀', 'nr 12', 'tief', 'datei langer 19', 'x' * 150, 'rechnung', 'bin', 'e', 'n', 'nothing has this']:
        want = {p: s for p, s in truth.items() if all(small(w) in small(p.split('\\')[-1]) for w in words.split())}
        r = bluthund(path, *words.split())
        assert r.returncode == 0, r.stderr
        lines = [l.split('\t') for l in r.stdout.decode().splitlines()]
        got = {p: int(s) for s, p in lines if not p.startswith('\\$')}
        assert len(got) == sum(not p.startswith('\\$') for _, p in lines), 'a path is there twice'
        assert got.keys() == want.keys(), (what, words, sorted(got.keys() ^ want.keys())[:5])
        for p, s in want.items(): assert s is None or got[p] == s, (what, p, got[p], s)
    print(f'{what}: {len(truth)} names agree')

compare(img, 'a new volume')

# A file table in many pieces, out of order, whose list goes on in other records, as on an old and full drive.
data = bytearray(open(img, 'rb').read())
mft = struct.unpack_from('<Q', data, 48)[0] * 4096

def repair(r):
    at, n = struct.unpack_from('<HH', r, 4)
    for i in range(1, n): r[i * 512 - 2:i * 512] = r[at + i * 2:at + i * 2 + 2]
def protect(r):
    at, n = struct.unpack_from('<HH', r, 4)
    for i in range(1, n):
        r[at + i * 2:at + i * 2 + 2] = r[i * 512 - 2:i * 512]
        r[i * 512 - 2:i * 512] = r[at:at + 2]
def attributes(r):
    at = struct.unpack_from('<H', r, 20)[0]
    while struct.unpack_from('<I', r, at)[0] != 0xffffffff:
        n = struct.unpack_from('<I', r, at + 4)[0]
        yield bytes(r[at:at + n])
        at += n
def runs(a):
    i, place = struct.unpack_from('<H', a, 32)[0], 0
    while a[i]:
        n, m = a[i] & 15, a[i] >> 4
        place += int.from_bytes(a[i + 1 + n:i + 1 + n + m], 'little', signed=True)
        yield from range(place, place + int.from_bytes(a[i + 1:i + 1 + n], 'little'))
        i += 1 + n + m
def outside(first, clusters, size):
    b, place = bytearray(), 0
    for c, n in clusters:
        step = (c - place).to_bytes(4, 'little', signed=True)
        b += bytes([0x41, n]) + step
        place = c
    b += b'\0'
    b += b'\0' * (-len(b) % 8)
    count = sum(n for _, n in clusters)
    return struct.pack('<IIBBHHHQQHHIQQQ', 0x80, 64 + len(b), 1, 0, 64, 0, 9, first, first + count - 1, 64, 0, 0, size, size, size) + b
def rebuild(r, attrs, base):
    at = struct.unpack_from('<H', r, 20)[0]
    body = b''.join(attrs) + b'\xff\xff\xff\xff\0\0\0\0'
    r[at:] = body + b'\0' * (1024 - at - len(body))
    struct.pack_into('<I', r, 24, at + len(body))
    struct.pack_into('<Q', r, 32, base)
    struct.pack_into('<H', r, 22, 1)

r0 = data[mft:mft + 1024]
repair(r0)
old = list(attributes(r0))
table = next(a for a in old if a[0] == 0x80)
size = struct.unpack_from('<Q', table, 48)[0]
clusters = list(runs(table))
used = (size + 4095) // 4096
# The first four clusters stay, since they hold the records with the rest of the list. All others move behind the volume.
end = len(data) // 4096
places = [(c, 1) for c in clusters[:4]]
each = (used - 4 + 479) // 480
slots = list(range(end, end + used - 4 + each, each))
random.shuffle(slots)
data += b'\0' * (4096 * (used + 2 * each))
for i in range(4, used, each):
    piece, to = clusters[i:min(i + each, used)], slots.pop()
    for k, c in enumerate(piece):
        data[(to + k) * 4096:(to + k + 1) * 4096] = data[c * 4096:c * 4096 + 4096]
        data[c * 4096:c * 4096 + 4096] = b'\xdd' * 4096
    places.append((to, len(piece)))
parts = [places[:4]] + [places[i:i + 120] for i in range(4, len(places), 120)]
spare = [12, 13, 14, 15][:len(parts) - 1]
assert len(spare) == len(parts) - 1
entries, first, new = b'', 0, []
for part, number in zip(parts, [0] + spare):
    new.append((number, outside(first, part, size if first == 0 else 0)))
    entries += struct.pack('<IHBBQQH6x', 0x80, 32, 0, 26, first, number | (1 << 48), 9)
    first += len(part)
listing = struct.pack('<IIBBHHHIHH', 0x20, 24 + len(entries), 0, 0, 24, 0, 8, len(entries), 24, 0) + entries
kept = [a for a in old if a[0] in (0x10, 0x30)]
rebuild(r0, kept[:1] + [listing] + kept[1:] + [new[0][1]], 0)
protect(r0)
data[mft:mft + 1024] = r0
for number, a in new[1:]:
    at = clusters[number // 4] * 4096 + number % 4 * 1024
    r = data[at:at + 1024]
    repair(r)
    rebuild(r, [a], 1 << 48)
    protect(r)
    data[at:at + 1024] = r
broken = tmp + '/pieces.img'
open(broken, 'wb').write(data)
compare(broken, f'a table in {len(places)} pieces')

# Damage must end in a message or in missing files, never in a crash.
with open(img, 'rb') as f: data = bytearray(f.read())
where = tmp + '/damaged.img'
open(where, 'wb').write(data)
ends = {}
with open(where, 'r+b') as f:
    for turn in range(int(os.environ.get('TURNS', 400))):
        spots = []
        for _ in range(random.choice([1, 5, 200])):
            area = random.choice([(0, 90), (mft, 1024), (mft, 65536), (mft, size)])
            spots.append(area[0] + random.randrange(area[1]))
        for s in spots:
            f.seek(s)
            f.write(bytes([random.choice([0, 1, 127, 128, 255, random.randrange(256)])]))
        f.flush()
        for words in [[], ['e']]:
            r = subprocess.run([exe, where, *words], capture_output=True, timeout=60)
            assert r.returncode in (0, 1), (turn, words, r.returncode, r.stderr[-600:])
            ends[r.returncode] = ends.get(r.returncode, 0) + 1
        for s in spots:
            f.seek(s)
            f.write(data[s:s + 1])
print('damaged volumes: read', ends.get(0, 0), 'refused', ends.get(1, 0))
sh('rm', '-r', tmp)
