"""Who lives in the city: every kind is the head of one avatar on the body of another of the same sex, with a look (skin tone, grey hair, age). Read by rocketfolk.py (the crowd) and rocketbox.py (the player)."""
M, F, BM, BF = 'Male_Adult_', 'Female_Adult_', 'Business_Male_', 'Business_Female_'
T1, T2, T3 = (.72, .585, .475), (.60, .465, .36), (.56, .43, .33)          # lighter, middle and dark brown, against pale skin
SA = lambda t=T1, **k: dict(tone=t, eyes=1, **k); OLD = lambda o=.9, g=1, **k: dict(old=o, grey=g, **k)
KINDS = []          # (id, head, body, look, role, age)
def add(role, age, *L):
    for id, h, b, *look in L: KINDS.append((id, h, b, look[0] if look else {}, role, age))
# ---- the town. y: young, a: grown up, o: elderly
add('town', 'y', *[('m' + n, M + n, M + n) for n in '01 04 06 08 09 10 11 12 16 17 18 19 20'.split()], ('wood', 'Wood_Male_01', 'Wood_Male_01'), ('runner', 'Sports_Male_04', 'Sports_Male_04'))
add('town', 'a', *[('m' + n, M + n, M + n) for n in '02 07 13 14 15 21'.split()], *[('b' + n, BM + n, BM + n) for n in '01 02 03 04 05 06'.split()], ('deliver', 'Delivery_Male_01', 'Delivery_Male_01'))
add('town', 'y', *[('f' + n, F + n, F + n) for n in '01 03 04 05 07 08 11 12 13 15 17'.split()], ('party', 'Female_Party_02', 'Female_Party_02'), ('gym', 'Sports_Female_02', 'Sports_Female_02'))
add('town', 'a', *[('f' + n, F + n, F + n) for n in '02 06 09 10 14'.split()], *[('g' + n, BF + n, BF + n) for n in '01 02 03 04'.split()])
# South Asian looks
add('town', 'y', ('sm1', M + '01', M + '08', SA(T1, hair=(.07, .06, .055))), ('sm2', BM + '03', M + '20', SA(T2, hair=(.06, .055, .05))), ('sm3', M + '02', M + '11', SA(T1, hair=(.07, .06, .055))), ('sm4', M + '08', M + '16', SA(T2, hair=(.06, .055, .05))), ('sf1', F + '08', F + '17', SA(T1, hair=(.075, .055, .05))), ('sf2', F + '12', F + '01', SA(T1, hair=(.07, .055, .05))), ('sf3', F + '15', F + '03', SA(T1, hair=(.07, .055, .05))), ('sf4', F + '05', F + '15', SA(T2, hair=(.07, .055, .05))))
add('town', 'a', ('sm5', M + '11', M + '15', SA(T1, hair=(.07, .06, .055))), ('sm6', M + '06', M + '14', SA(T2, hair=(.065, .058, .05))), ('sm7', BM + '06', BM + '06', SA(T1, hair=(.07, .06, .055))), ('sm8', M + '05', BM + '02', SA(T1, hair=(.07, .06, .055))), ('sf5', F + '07', F + '05', SA(T1, hair=(.07, .055, .05))), ('sf6', F + '14', BF + '04', SA(T1, hair=(.075, .055, .05))), ('sf7', F + '06', F + '06', SA(T1)))
# elderly
add('town', 'o', ('om1', M + '03', M + '03', OLD(.5, .8)), ('om2', M + '05', M + '05', OLD(.5, .8)), ('om3', BM + '07', BM + '07'), ('om4', 'Gardener_Male_01', M + '02', OLD(.6, 1)), ('om5', M + '13', M + '03', OLD(1, 1)), ('om6', M + '14', M + '15', OLD(1, 1, tone=T1, eyes=1)), ('om7', M + '07', M + '05', OLD(1, 1)), ('om8', BM + '04', BM + '07', OLD(1, 0, tone=T1, eyes=1)), ('om9', BM + '01', M + '14', OLD(1, 1, tone=T1, eyes=1)))
add('town', 'o', ('of1', F + '02', F + '02', OLD(1, 1)), ('of2', F + '09', F + '09', OLD(1, 1)), ('of3', F + '07', BF + '03', OLD(1, 1)), ('of4', F + '14', F + '14', OLD(1, 1)), ('of5', F + '05', F + '09', OLD(1, .9, tone=T1, eyes=1)), ('of6', BF + '04', F + '02', OLD(1, 1)), ('of7', BF + '03', F + '05', OLD(1, 1)), ('of8', F + '11', F + '09', OLD(1, .8, tone=T1, eyes=1)))
# ---- jobs
add('work', 'a', *[('w' + n, 'Construction_Male_' + n, 'Construction_Male_' + n) for n in '02 03 04 05 06 07 08'.split()], ('w01', 'Construction_Female_01', 'Construction_Female_01'), ('wg', 'Gardener_Male_01', 'Gardener_Male_01'))
add('cop', 'a', *[('p' + n, 'Police_Male_' + n, 'Police_Male_' + n) for n in '01 03 06 07'.split()], ('pf', 'Security_Female_01', 'Security_Female_01', dict(police=1)))
add('guard', 'a', ('s1', 'Security_Male_01', 'Security_Male_01'), ('s2', 'Police_Male_04', 'Police_Male_04'), ('sf', 'Security_Female_01', 'Security_Female_01'))
add('pilot', 'a', *[('c' + n, 'Pilot_Male_' + n, 'Pilot_Male_' + n) for n in '01 02 03'.split()], ('cf1', 'Pilot_Female_01', 'Pilot_Female_01'), ('cf2', 'Pilot_Female_02', 'Pilot_Female_02'))
add('cabin', 'y', ('h1', F + '15', BF + '03', dict(wear='navy')), ('h2', F + '08', BF + '04', dict(wear='navy', **SA(T1, hair=(.075, .055, .05)))), ('h3', BM + '06', 'Police_Male_05', dict(wear='navy')))
add('shop', 'a', ('k1', M + '16', 'Chef_Female_01' if 0 else M + '14', dict(wear='shop')), ('k2', F + '17', 'Chef_Female_01'), ('k3', M + '06', BM + '06', dict(wear='shop', **SA(T1, hair=(.065, .058, .05)))), ('k4', F + '13', F + '08', dict(wear='shop')))
add('medic', 'a', ('d1', 'Medical_Male_01', 'Medical_Male_01'), ('d2', 'Medical_Male_03', 'Medical_Male_03'), ('d3', 'Medical_Female_02' if 0 else BF + '04', 'Medical_Female_02'), ('d4', 'Medical_Female_01', 'Medical_Female_01'))
add('foot', 'y', ('t1', 'Sports_Male_02', 'Sports_Male_02'), ('t2', 'Sports_Male_03', 'Sports_Male_03'), ('t3', M + '09', 'Sports_Male_02'), ('t4', M + '12', 'Sports_Male_03', SA(T2, hair=(.06, .055, .05))), ('t5', M + '07', 'Sports_Male_02', SA(T1, hair=(.07, .06, .055))))
add('cric', 'y', ('q1', M + '01', M + '06', SA(T2, hair=(.07, .06, .055))), ('q2', M + '16', M + '06'), ('q3', M + '02', M + '06', SA(T1, hair=(.07, .06, .055))), ('q4', M + '20', M + '06'))
# ---- cloth. what may be dyed on a body: (upper, lower); 'auto' the main colour of the piece, 'all' the whole piece, 'flat' without its pattern
DYE = {'Delivery_Male_01': ('all', 'auto'), 'Sports_Male_02': ('flat', 'flat'), 'Sports_Male_03': ('flat', 'flat'), 'Female_Adult_10': ('auto', 'auto'), 'Female_Adult_11': ('auto', None), 'Male_Adult_17': (None, 'auto'), 'Male_Adult_13': (None, 'auto'), 'Female_Party_02': (None, 'auto'), 'Male_Adult_04': ('auto', 'auto'), 'Police_Male_05': (None, 'auto')}
def dyes(b): return (None, None) if b.split('_')[0] in ('Construction', 'Police', 'Pilot', 'Security', 'Medical', 'Chef', 'Gardener') and b not in DYE else DYE.get(b, ('auto', 'auto'))
h = lambda s: [tuple(int(x[i:i + 2], 16) / 255 for i in (0, 2, 4)) for x in s.split()]
SETS = dict(thobe=h('eeeae0 d9d4c6 cdd6dc c9bfa9 b9c2b4 dfd3cf 8f98a3'), tee=h('b8352f 2f5d8c e2dfd6 3f7d58 d9a441 2b2d33 7a3b57 c96f3d 5a86a8 8c8f94'), shirt=h('dfe3e6 a9bfd4 c9b79a 5f7387 e4cfc4 7d8f7a 39465a b98b7a'), jacket=h('2f3a45 4a3b2f 5c5f52 7a2e2a 26303f 6d6a62 3e4f43 8a7355'), suit=h('23262b 2c3548 4b4a47 3b332d 1c1d20 565b63'), kurta=h('ece7da e2d2a8 cfe0dc d7b9b0 b9c7dd c28f4e 7f4a4a 3f5f63 e6e1ef'), salwar=h('8c2f45 2f6b6b c9892f 5b3a72 b5533c 3c5d8f 7a7f3a d08a9a 2f4f3f'), blouse=h('c9566b 4f7fa3 e6dccb 7d5a8c 3f8073 d98e4a b7403a 5d6470 d9b3b8'), dark=h('17181b 2b2130 1d2a33 33231f 222c22 3a3a3f'), denim=h('3b5068 26334a 6d87a0 2a2c31 4b5560 8397a8'), chino=h('8a7a5f 4b4a45 2b3440 6d6353 a89a80 33302c 5a5f55'), trouser=h('26282c 3b3f46 2a3242 4a443c 5d5b57'), white=h('e6e4de d9d2c4 cfd6d6 b9b2a4'), navy=h('1f2c4d'), shop=h('2f5f4f 8c3a2e 2f4a72 a5702f'))
WEAR = {M + '01': 'tee chino', M + '02': 'shirt trouser', M + '03': 'jacket trouser', M + '04': 'jacket chino', M + '05': 'jacket chino', M + '06': 'tee denim', M + '07': 'jacket denim', M + '08': 'shirt trouser', M + '09': 'tee denim', M + '10': 'tee dark', M + '11': 'shirt denim', M + '12': 'jacket denim', M + '13': '- denim', M + '14': 'shirt chino', M + '15': 'kurta white', M + '16': 'tee denim', M + '17': '- denim', M + '18': 'tee dark', M + '19': 'thobe =', M + '20': 'tee denim', M + '21': 'thobe =',
    'Wood_Male_01': 'shirt denim', 'Sports_Male_04': 'tee dark', 'Delivery_Male_01': 'tee denim', **{BM + f'0{i}': 'suit =' for i in (1, 2, 3, 5)}, BM + '04': 'jacket trouser', BM + '06': 'shirt trouser', BM + '07': 'shirt denim',
    F + '01': 'blouse denim', F + '02': 'blouse trouser', F + '03': 'salwar dark', F + '04': 'jacket chino', F + '05': 'blouse denim', F + '06': 'salwar =', F + '07': 'jacket denim', F + '08': 'blouse denim', F + '09': 'jacket dark', F + '10': 'dark =', F + '11': 'blouse -', F + '12': 'tee denim', F + '13': 'blouse denim', F + '14': 'jacket denim', F + '15': 'blouse dark', F + '17': 'blouse denim', 'Female_Party_02': '- dark', 'Sports_Female_02': 'tee dark', **{BF + f'0{i}': 'suit =' for i in (1, 3, 4)}, BF + '02': 'jacket trouser'}
NV = 8          # sets of colours of every kind
def palette(i, body, cols, look):          # [[upper, lower], ...] in sRGB; the first are the colours of the picture itself
    import numpy as np
    r = np.random.default_rng(i * 7 + 3); w = look.get('wear'); a, b = (WEAR.get(body, '- -')).split(); a = w or a; own = [c or [.6, .6, .6] for c in cols]; o = [] if w else [own]; used = [np.array(own[0])]
    A = [] if a == '-' else [np.array(c) for c in SETS[a]]; L = SETS['navy' if w == 'navy' else b] if b not in '-=' else []; r.shuffle(A)
    for v in range(NV - len(o)):
        t = A[v % len(A)].tolist() if A else own[0]; l = t if b == '=' else list(L[r.integers(len(L))]) if L and (r.random() < .7 or w) else own[1]
        if b == '=' and w == 'navy': l = t
        o.append([[round(float(x), 3) for x in t], [round(float(x), 3) for x in l]])
    return o
HEAVY = ('w02', 'om3', 'om8', 'b04')          # they walk with weight
