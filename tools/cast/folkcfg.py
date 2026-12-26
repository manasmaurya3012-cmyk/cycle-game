"""Who lives in the city: invented people in the clothes of our own wardrobe. The order counts: stories, workers (8-14) and police (15, 16) are named by number.
look: as in src/wardrobe.js (slot:piece/colour). Slots in 'dye' take their colours from pal (four sets; top, low, out = jacket or dress, hair multiplies)"""
BLK, DBR, BRN, LBR, BLO, RED, GRY, WHT = 0, 1, 2, 3, 5, 6, 7, 8
W, B, G, S, O, R, M, T, K, N, L, Y, P = (.86, .85, .83), (.17, .28, .52), (.20, .33, .25), (.74, .66, .52), (.36, .38, .24), (.58, .13, .13), (.42, .13, .19), (.13, .40, .42), (.115, .115, .125), (.13, .17, .29), (.55, .68, .80), (.80, .60, .20), (.80, .50, .56)
IND, WASH, ICE, CHA, GREY, CAM, CHO = (.155, .185, .26), (.36, .43, .52), (.62, .68, .74), (.255, .25, .255), (.58, .59, .61), (.63, .50, .36), (.24, .16, .12)
c = lambda *a: [dict(zip(('top', 'low', 'out', 'hair'), x)) for x in a]
_ = None
def p(id, k, seed, skin, hair, hc, look, pal, **o): return dict(id=id, k=k, seed=seed, skin=skin, hair=hair, hc=hc, look=look, pal=pal, **o)
CA, AF, AS = dict(caucasian=1.), dict(african=1.), dict(asian=1.); IN = dict(caucasian=.70, asian=.15, african=.15)
NAVY = 'top:shirt/Navy low:cargo/Navy shoes:boots/Black'; WK = 'top:sweat low:cargo shoes:boots/Brown'
HV = dict(hivis=(.98, .36, .03))
FOLK = [
 p('suit', 'm', 3, 'middleage_caucasian_male', 'slick', DBR, 'top:shirt/White jacket:blazer low:trouser shoes:oxford/Black wrist:steel/Silver', c((W, CHA, CHA), (L, N, N), (W, K, K), (W, CAM, CAM)), race=CA, old=.3),
 p('cardigan', 'f', 11, 'young_caucasian_female', 'waves', BRN, 'top:fit low:skinny jacket:denim shoes:ankle/Brown', c((W, K, IND), (K, IND, WASH), (P, CHA, ICE), (W, IND, K, (1.8, 1.6, 1.4))), race=dict(caucasian=.8, african=.2)),
 p('polo', 'm', 21, 'young_african_male', 'buzz', BLK, 'top:polo low:jeans shoes:runner/White wrist:digital/Black', c((B, S), (W, IND), (Y, CHA), (R, WASH)), race=AF, muscle=.7),
 p('hoodie girl', 'f', 31, 'young_asian_female', 'bob', BLK, 'top:hoodie low:jogger shoes:retro/White', c((P, K), (Y, CHA), (GREY, N), (T, CHA)), race=AS),
 p('shirt', 'm', 47, 'young_caucasian_male2', 'wavy', LBR, 'top:shirt low:jeans shoes:slip/Navy', c((G, IND), (L, CHA), (W, S, _, (.4, .35, .35)), (R, WASH)), race=CA, beard='stubble', eye='bluegreen'),
 p('office lady', 'f', 52, 'middleage_african_female', 'bun', BLK, 'top:roll low:skirt shoes:flats/Black wrist:steel/Gold', c((W, K), (M, CHA), (T, K), (Y, N)), race=AF, old=.25, weight=.5),
 p('grandfather', 'm', 61, 'old_caucasian_male', 'crop', GRY, 'top:polo low:trouser shoes:oxford/Brown glasses:thin/Gold', c((CAM, CHA), (N, S), (G, K), (M, CHA)), race=CA, old=.95, muscle=.35, weight=.62, height=.42, clear=1),
 p('grandmother', 'f', 73, 'old_caucasian_female', 'bun', WHT, 'top:roll jacket:blazer low:skirt shoes:flats/Black bag:handbag/Tan', c((W, CHA, P), (P, N, N), (W, (.42, .38, .34), M), (GREY, G, G)), race=CA, old=.95, muscle=.35, weight=.66, height=.45, eye='lightblue'),
 # ---- workers: helmet and signal vest over work clothes
 p('worker rafael', 'm', 81, 'young_caucasian_male', 'buzz', BLK, WK, c(((.13, .17, .29), (.13, .17, .29), (.97, .74, .05))), race=dict(caucasian=.75, african=.25), tone=(.86, .76, .68), muscle=.65, beard='stubble', work=1, **HV),
 p('worker samuel', 'm', 92, 'middleage_african_male', 'buzz', BLK, WK, c((CHA, O, (.97, .74, .05))), race=AF, old=.35, muscle=.7, weight=.55, beard='beard', work=1, **HV),
 p('worker walter', 'm', 103, 'old_caucasian_male', 'buzz', GRY, WK, c(((.13, .17, .29), CHA, (.97, .74, .05)), (O, S, (.94, .94, .92))), race=CA, old=.85, weight=.62, beard='tache', work=1, **HV),
 p('worker chen', 'm', 114, 'young_asian_male', 'buzz', BLK, WK, c((GREY, (.13, .17, .29), (.97, .74, .05))), race=AS, muscle=.6, work=1, **HV),
 p('worker dana', 'f', 125, 'middleage_caucasian_female', 'bun', BRN, WK, c(((.13, .17, .29), (.13, .17, .29), (.94, .94, .92)), (S, O, (.97, .74, .05))), race=dict(caucasian=.8, asian=.2), muscle=.6, work=1, **HV),
 p('worker iqbal', 'm', 136, 'middleage_caucasian_male', 'buzz', BLK, WK, c((O, CHA, (.97, .74, .05))), race=dict(asian=.35, caucasian=.35, african=.3), tone=(.70, .55, .43), old=.3, weight=.82, beard='beard', work=1, hivis=(.72, .90, .10)),
 p('mechanic', 'm', 147, 'middleage_caucasian_male', 'crop', BRN, 'top:shirt low:cargo shoes:boots/Black cap:cap/Navy', c((N, N), (GREY, GREY), (R, CHA), (B, B)), race=CA, old=.5, beard='stubble'),
 p('policeman', 'm', 158, 'young_caucasian_male', 'crop', DBR, NAVY + ' jacket:vest/Black cap:peaked/Navy', c((_, _, _)), race=CA, muscle=.68, fixed=1, badge='POLICE'),
 p('policewoman', 'f', 169, 'young_african_female', 'bun', BLK, NAVY + ' jacket:vest/Black cap:peaked/Navy', c((_, _, _)), race=dict(african=.7, caucasian=.3), tone=(1.25, 1.2, 1.15), muscle=.6, fixed=1, badge='POLICE'),
 # ---- more people of the town
 p('sweatshirt boy', 'm', 171, 'young_caucasian_male2', 'curls', DBR, 'top:sweat low:jogger shoes:retro/Red', c((S, CHA), (GREY, K), (G, CHA), (B, GREY)), race=dict(caucasian=.7, asian=.3), tone=(.9, .82, .75)),
 p('sweatshirt girl', 'f', 182, 'young_caucasian_female2', 'pony', BLO, 'top:sweat low:skinny shoes:low/White', c((P, CHA), (W, N), (T, K, _, (.3, .25, .25)), (S, O)), race=CA, eye='green'),
 p('blouse', 'f', 193, 'cutoff3d_indian_female_skin', 'long', BLK, 'top:wrap low:trouser shoes:flats/Gold wrist:bracelet/Gold', c((W, M), (Y, K), (P, N), (T, S)), race=IN),
 p('striped shirt', 'm', 204, 'middleage_caucasian_male', 'slick', BLK, 'top:shirt.check/Red low:jeans shoes:boots/Brown wrist:leather/Brown', c((_, IND), (_, CHA), (_, WASH), (_, S)), race=dict(asian=.35, caucasian=.35, african=.3), tone=(.72, .56, .44), weight=.58, old=.3, beard='tache', keep=['top']),
 p('big man', 'm', 215, 'middleage_caucasian_male', 'buzz', BRN, 'top:tee low:cargo shoes:runner/Black', c((K, S), (R, IND), (O, CHA), (W, WASH)), race=CA, weight=.95, muscle=.55, beard='beard'),
 p('fedora man', 'm', 226, 'old_asian_male', 'crop', WHT, 'top:roll jacket:bomber low:trouser shoes:oxford/Tan cap:bucket/Sand', c((N, (.42, .40, .37), CHA), (W, CHA, M), (G, S, CAM), (GREY, N, N)), race=AS, old=.95, muscle=.35, height=.4),
 p('long skirt', 'f', 237, 'old_african_female', 'afro', GRY, 'dress:dress shoes:flats/Black bag:handbag/Black', c((_, _, G), (_, _, Y), (_, _, T), (_, _, M)), race=AF, old=.85, weight=.7, muscle=.4),
 p('blonde', 'f', 248, 'middleage_caucasian_female', 'bob', BLO, 'top:shirt low:trouser shoes:ankle/Black bag:tote/Cream', c((L, K), (K, S), (R, N, _, (.4, .35, .3)), (W, GREY)), race=CA, old=.2, height=.6, eye='blue'),
 p('skirt girl', 'f', 259, 'young_asian_female', 'long', DBR, 'top:tee.sun/White low:skirt shoes:flats/White', c((W, L), (Y, N), (K, R), (L, S)), race=AS),
 p('afro', 'f', 260, 'young_african_female', 'afro', BLK, 'top:fit low:baggy shoes:retro/Orange glasses:round/Gold', c((Y, IND), (W, WASH), (T, K), (R, W)), race=AF),
 p('cap boy', 'm', 271, 'young_african_male', 'buzz', BLK, 'top:hoodie low:baggy shoes:low/White cap:cap/Red', c((GREY, IND), (B, CHA), (G, S), (K, WASH)), race=dict(african=.5, caucasian=.5), tone=(1.35, 1.28, 1.2), muscle=.4, weight=.36),
 p('dress', 'f', 282, 'toigo_light_skin_female_freckles', 'curly', RED, 'dress:dress shoes:flats/Red wrist:bracelet/Silver', c((_, _, N), (_, _, R), (_, _, CHA), (_, _, S)), race=CA, eye='green'),
 p('field jacket', 'm', 293, 'middleage_caucasian_male', 'crop', GRY, 'top:tee jacket:denim low:cargo shoes:boots/Brown', c((W, K, IND), (GREY, S, K), (K, CHA, O), (W, O, WASH)), race=CA, old=.55, beard='stubble', eye='grey'),
 p('tie', 'm', 304, 'middleage_african_male', 'buzz', BLK, 'top:shirt low:trouser shoes:oxford/Black glasses:square/Black bag:case/Black', c((W, CHA), (L, N), (W, S), (P, K)), race=AF, old=.3, height=.45, clear=1),
 p('grandmother li', 'f', 315, 'old_asian_female', 'bob', GRY, 'top:sweat low:trouser shoes:slip/Black', c((M, K), (B, CHA), (G, K), (R, N)), race=AS, old=.9, height=.38, muscle=.35),
 p('curls', 'f', 326, 'young_caucasian_female', 'curly', DBR, 'top:hoodie.city low:jogger shoes:runner/White', c((K, K), (M, S), (T, N), (O, CHA)), race=dict(caucasian=.6, african=.4), tone=(.82, .70, .60), weight=.72, old=.2),
 # ---- new in town
 p('court', 'm', 337, 'young_african_male', 'afro', BLK, 'top:jersey.ball low:shorts shoes:retro/White cap:band/White', c((K, K), (R, R), (B, W), (Y, K)), race=AF, muscle=.7, ink=1),
 p('ink hoodie', 'm', 348, 'young_caucasian_male', 'topknot', DBR, 'top:hoodie.ink low:baggy shoes:canvas/White', c((O, IND), (K, CHA), (S, WASH), (M, K)), race=dict(caucasian=.6, asian=.4), beard='beard'),
 p('winter coat', 'f', 359, 'young_caucasian_female2', 'waves', DBR, 'top:roll jacket:coat low:skinny shoes:ankle/Brown bag:handbag/White', c((W, IND, CHO), (K, K, CAM), (W, CHA, K), (S, IND, M)), race=CA),
 p('file', 'f', 360, 'young_asian_female', 'pony', BLK, 'top:shirt low:trouser shoes:ankle/Black bag:folder/Blue', c((W, K), (L, CHA), (P, N), (W, CAM)), race=AS),
 p('white top', 'f', 371, 'young_caucasian_female', 'braid', LBR, 'top:wrap low:skinny shoes:flats/Black glasses:cat/Black', c((W, IND), (K, ICE), (T, K), (R, WASH)), race=dict(caucasian=.7, african=.3), tone=(.92, .84, .78)),
 p('guard', 'm', 382, 'middleage_caucasian_male', 'crop', BLK, 'top:polo/Black jacket:vest/Black low:cargo/Black shoes:boots/Black cap:cap/Black glasses:sport/Black', c((_, _, _)), race=dict(caucasian=.5, asian=.3, african=.2), tone=(.78, .66, .56), muscle=.8, weight=.55, fixed=1, beard='stubble', badge='GUARD'),
 p('soldier', 'm', 393, 'young_caucasian_male', 'buzz', DBR, 'top:shirt.wood/Grey jacket:vest/Olive low:cargo.wood/Grey shoes:boots/Brown cap:helmet/Olive', c((_, _, _)), race=CA, muscle=.75, fixed=1),
 p('soldier two', 'f', 404, 'young_african_female', 'bun', BLK, 'top:shirt.sand/Grey jacket:vest/Sand low:cargo.sand/Grey shoes:boots/Brown cap:helmet/Sand', c((_, _, _)), race=AF, muscle=.65, fixed=1),
 p('puffer', 'f', 415, 'young_african_female', 'long', BLK, 'top:roll jacket:puffer low:jogger shoes:runner/White', c((K, K, Y), (W, CHA, R), (K, GREY, B), (W, K, P)), race=dict(african=.6, caucasian=.4), tone=(1.2, 1.12, 1.05)),
 p('bomber', 'm', 426, 'young_asian_male', 'quiff', BLK, 'top:fit jacket:bomber low:jeans shoes:low/White glasses:aviator/Gold', c((W, IND, O), (K, K, N), (W, CHA, M), (GREY, WASH, K)), race=AS),
 p('long coat', 'm', 437, 'middleage_caucasian_male', 'wavy', GRY, 'top:roll jacket:coat low:trouser shoes:ankle/Brown', c((K, CHA, CAM), (W, K, N), (GREY, CHA, K), (M, K, CHA)), race=CA, old=.45, beard='beard'),
 p('party', 'm', 448, 'young_caucasian_male2', 'slick', BLK, 'top:shirt/White jacket:blazer low:trouser shoes:oxford/Black', c((K, K, (.33, .18, .31)), (W, K, G), (K, K, M), (W, N, B)), race=IN, tone=(.76, .64, .54), beard='stubble'),
 p('track', 'f', 459, 'middleage_caucasian_female', 'pixie', RED, 'top:tee low:shorts shoes:runner/Orange cap:band/White wrist:digital/White', c((L, K), (P, N), (K, GREY), (Y, CHA)), race=CA, muscle=.62),
]
