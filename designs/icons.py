"""Draws the map icons and the item. Run it again after changing a drawing: python3 designs/icons.py"""
import json
import struct
import sys
import zlib
from pathlib import Path

COLOURS = {'k': 0x2B1A12, 'w': 0xFFFCF5, 'r': 0xD0312D, 'b': 0x2F5FC4, 'y': 0xF2C230, 'g': 0x2F9A45, 'o': 0xE07A2A,
           'n': 0x8A5A34, 's': 0x9A9A9A, 'd': 0x5A5A5A, 'c': 0x7FD4E8, 'p': 0xF0A0B0, 'v': 0x8A4FC0, 'l': 0xD0D0D0,
           't': 0xE3C596, 'u': 0xC49A62, 'm': 0x6B4A2C, 'e': 0x5AA0E0}

# Six pixels square; an outline is added around them
ICONS = {
    'town_hall':       '..yy.. .wwww. wwwwww .l..l. .l..l. wwwwww',
    'central_station': '.llll. .cccc. .llll. .yddy. .dddd. .s..s.',
    'hospital':        '..gg.. ..gg.. gggggg gggggg ..gg.. ..gg..',
    'police_station':  'b.bb.b bbbbbb bbyybb bbyybb .bbbb. ..bb..',
    'fire_station':    '..r... ..rr.. .rorr. rroyor royyor .oyyo.',
    'school':          'wy.... nyy... .yyy.. ..yyy. ...ypp ....pp',
    'library':         'ww..ww wswwsw wwwwww wswwsw bwwwwb .bbbb.',
    'market_hall':     'rwrwrw rwrwrw r.r.r. .n..n. nnnnnn n....n',
    'shopping_mall':   '..vv.. .v..v. vvvvvv vvyyvv vvvvvv vvvvvv',
    'power_plant':     '...yy. ..yy.. .yyyy. ...yy. ..yy.. .yy...',
    'prison':          'llllll l.l.l. l.l.l. l.l.l. l.l.l. llllll',
    'docks':           '..ll.. .l..l. ..ll.. l.ll.l l.ll.l .llll.',
    'fish_market':     '...... .eee.e eweeee eeeeee .eee.e ......',
    'mine_headframe':  'lll... ..lll. ..nll. .n..l. n...l. n.....',
    'smelter':         'dddddd .dood. .doyd. .dood. ddyydd dddddd',
    'rail_yard':       '.l..l. nnnnnn .l..l. .l..l. nnnnnn .l..l.',
    'factory':         '.s...s .s...s o..o.o oo.ooo oooooo owowoo',
    'campus':          '...... ..dd.. dddddd .dddd. .ddd.y .....y',
    'parliament':      '..gg.. .gggg. gggggg wwwwww w.ww.w wwwwww',
    'grand_hotel':     'n..... n.ww.. nwrrrr nrrrrr nnnnnn n....n',
    'bath_house':      '.w..w. w..w.. .w..w. ...... eeeeee .eeee.',
    'pleasure_pier':   '..rr.. .ryyr. ry..yr ry..yr .ryyr. .n..n.',
    'cathedral':       '..yy.. .yyyy. ..yy.. ..yy.. ..yy.. ..yy..',
    'stadium':         '.wwww. wwddww wdwwdw wdwwdw wwddww .wwww.',
    'zoo':             '.o..o. o.oo.o ...... .oooo. oooooo .oooo.',
    'airport':         '..ww.. ..ww.. wwwwww wwwwww ..ww.. .wwww.',
    'observatory':     '.s.... sss.y. .sss.. ..sss. ..ns.. .n..n.',
    'opera_house':     'yyyyyy ykyyky yyyyyy ykkkky .ykky. ..yy..',
    'lighthouse':      'y.rr.y .yyyy. y.ww.y ..rr.. ..ww.. .rrrr.',
    'tribunal':            '..dd.. yyyyyy y.dd.y yy..yy ..dd.. .dddd.',
    'soul_registry':       'wwww.. wccw.. wwwwr. wccrr. wwrrw. wwww..',
    'garrison':            'r....r .r..r. ..rr.. ..rr.. .d..d. d....d',
    'house_of_correction': 'd.d... .d.d.. ..d... ..dddd ..dood ..dddd',
    'bone_market':         'ww..ww wwwwww ..ww.. ..ww.. wwwwww ww..ww',
    'infernal_engine':     '.d.dd. dddddd .doodd ddoyd. dddddd .dd.d.',
    'soul_foundry':        'd....d d.cc.d dcwwcd dcwwcd .dccd. ..dd..',
    'lava_docks':          '...w.. ..ww.. .www.. ...n.. nnnnnn oyooyo',
    'portal_terminal':     'dddddd dvvpvd dvpvvd dvvvpd dpvvvd dddddd',
    'overlord_palace':     'y.yy.y y.yy.y yyyyyy yryyry yyyyyy rrrrrr',
    'gambling_den':        'rrrrrr rwrrwr rrwwrr rrwwrr rwrrwr rrrrrr',
    'ossuary':             '.wwww. wwwwww wkwwkw wwkkww .wwww. .w..w.',
    'black_cathedral':     '..dd.. ..dd.. ..dd.. ..dd.. dddddd ..dd..',
    'blood_arena':         '.rrrr. rruurr ruuuur ruuuur rruurr .rrrr.',
    'watcher':             '...... .oooo. oykkyo oykkyo .oooo. ......',
    'square':          '...... ..yy.. .yyyy. .yyyy. ..yy.. ......',
    'station':         '...... ..bb.. .bwwb. .bwwb. ..bb.. ......',
    'interchange':     '.rrrr. rwwwwr rwbbwr rwbbwr rwwwwr .rrrr.',
}

# A folded street map
ITEM = '''
................
.kkkk....kkkk...
.kttkkkkkkttkkk.
.kttuuwutettuuk.
.kttuuwuteetuuk.
.kwwwwwwwwewwwk.
.kttuuwutteeuuk.
.kttrrwutttteuk.
.kttrrwuttttuek.
.kwwwwwwwwwwwwk.
.kggguwuttttuuk.
.kggguwutggtuuk.
.kttuuwutggtuuk.
.kttkkkkkkttkkk.
.kkkk....kkkk...
................
'''.split()


# A road map of the whole region, folded the other way
REGION_ITEM = '''
................
.kkkkkkkkkkkkkk.
.kttttttttuuuuk.
.ktrtttttuuuuuk.
.krwrttttttuuuk.
.kmrrmmmmmmmmmk.
.ktterrtttttttk.
.kttterrrttrttk.
.ktttttterrwrtk.
.kmmmmmmmmmrmmk.
.kggtttttttertk.
.kgggttttterttk.
.kggttttterrttk.
.kttttttttetttk.
.kkkkkkkkkkkkkk.
................
'''.split()


# Records, lying at a slant. The label of each has colours of its own, and so has the light in its grooves
DISC = '''
................
....00000000....
..001111122100..
.01112222331110.
0112211111133110
0122111441111310
0122114554111210
0121145kk5411210
0121144554411220
0112111441111220
0113311111122110
.01133222221110.
..001221111100..
....00000000....
................
................
'''.split()

DISCS = {
    'terminus': {'0': 0x14131A, '1': 0x2B2A35, '2': 0x403F4E, '3': 0x6A687C, '4': 0xC8322B, '5': 0xF4EBD6},
    'fathom': {'0': 0x081A24, '1': 0x12343F, '2': 0x1C5560, '3': 0x46B5A8, '4': 0x8FE6CF, '5': 0xE8FFF4},
    'lamplight': {'0': 0x2A140E, '1': 0x4A2618, '2': 0x6E3B20, '3': 0xC97A35, '4': 0xFFC65C, '5': 0xFFF1C2},
}


def png(path, rows, colours=COLOURS):
    raw = b''
    for row in rows:
        raw += b'\0' + b''.join(bytes(((colours[c] >> 16) & 255, (colours[c] >> 8) & 255, colours[c] & 255, 255)) if c != '.'
                                else bytes(4) for c in row)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', len(rows[0]), len(rows), 8, 6, 0, 0, 0))
                     + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


def outlined(rows):
    size = 8
    grid = [['.'] * size for _ in range(size)]
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            grid[y + 1][x + 1] = c
    result = [row[:] for row in grid]
    for y in range(size):
        for x in range(size):
            near = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
            if grid[y][x] == '.' and any(0 <= a < size and 0 <= b < size and grid[b][a] != '.' for a, b in near):
                result[y][x] = 'k'
    return result


if __name__ == '__main__':
    textures = Path(sys.argv[1]) if len(sys.argv) > 1 else (
        Path(__file__).parent.parent / 'common/src/main/resources/assets/abandonedcities/textures')
    data = Path(__file__).parent.parent / 'planner/src/main/resources/abandonedcities/planner'
    landmarks = [landmark for file in ('landmarks.json', 'nether/landmarks.json') for landmark in json.loads((data / file).read_text())]
    missing = {landmark['id'] for landmark in landmarks} - ICONS.keys()
    assert not missing, f'No icon for {missing}'
    for name, drawing in ICONS.items():
        rows = drawing.split()
        assert len(rows) == 6 and all(len(row) == 6 for row in rows), name
        png(textures / 'map/decorations' / f'{name}.png', outlined(rows))
    for name, item in {'city_map': ITEM, 'region_map': REGION_ITEM}.items():
        assert len(item) == 16 and all(len(row) == 16 for row in item), name
        png(textures / 'item' / f'{name}.png', item)
    assert len(DISC) == 16 and all(len(row) == 16 for row in DISC), [len(row) for row in DISC]
    for name, colours in DISCS.items():
        png(textures / 'item' / f'music_disc_{name}.png', DISC, COLOURS | colours)
