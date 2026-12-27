"""Escenarios y actuacion de la v0.2.
Uso: python escenas.py <ciudad|cuarto|hospital|muni|concejo|sala> [opciones de motor.py]
Unidades: un personaje mide 5 de alto y 4 de ancho. Los personajes miran a +Y con giro 0 y a -Y con giro 180."""
import math, os, sys
from motor import *
T = city.T
CAOBA = {'wood': (.23, .105, .055)}
INCLINA = (0, 0, -10)      # torso inclinado hacia Kevin
CARTEL_BRAZOS = {'Left Upper Arm': (-66, 0, 12), 'Right Upper Arm': (-66, 0, -12), 'Left Lower Arm': (-14, 0, 0), 'Right Lower Arm': (-14, 0, 0)}

def poste(e, k, x, y, w, alto, rot, ancho=.22):
    """letrero de calle: poste, respaldo y lamina"""
    im = G.dibujar(k).size; h = w * im[1] / im[0]; a = math.radians(rot)
    R.box('poste', (ancho, ancho, alto), (x, y, alto / 2), R.flat_mat('poste', (.35, .37, .4), .5))
    R.box('respaldo', (w + .16, .1, h + .16), (x - .08 * math.sin(a), y + .06 * math.cos(a), alto + h / 2 - .2), R.flat_mat('resp', (.2, .22, .25), .6), rot)
    return e.lamina(k, (x + .13 * math.sin(a), y - .13 * math.cos(a), alto + h / 2 - .2), w, rot, emite=.35)

def banderines(x0, x1, y, z, n=15, cae=1.1, alto=1.15):
    """guirnalda de cumpleanos: un cordel que cuelga y triangulos de colores"""
    cols = [R.flat_mat(f'band{i}', c, .8) for i, c in enumerate([(.82, .10, .22), (.98, .62, .06), (.06, .36, .72), (.94, .93, .88)])]
    zz = lambda u: z - cae * (1 - (2 * u - 1) ** 2); w = (x1 - x0) / n
    for i in range(n):
        u = (i + .5) / n; x = x0 + (x1 - x0) * u; za, zb = zz(i / n), zz((i + 1) / n); me = bpy.data.meshes.new('band')
        me.from_pydata([(x - w * .46, y, za), (x + w * .46, y, zb), (x, y, (za + zb) / 2 - alto)], [], [(0, 1, 2)]); me.materials.append(cols[i % 4])
        o = bpy.data.objects.new('band', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False

def mira(p, ch, *kv):
    """giros de cabeza: (t, inclinacion, giro)"""
    for t, x, y in kv: p.pose(ch, t, Head=(x, y, 0))

def parpadea(p, ch, base, ciego, *ts):
    for t in ts: p.cara(ch, (t, ciego), (t + .12, base))

# ------------------------------------------------------------------------------------------ CIUDAD
def ciudad():
    e = Escena('ciudad', True); e.luzsol = city.sky(sun_elev=40, sun_az=210)
    city.build_neighborhood(seed=11, y_from=-3, y_to=16, cross_at=6)
    n, k, al = e.actor(NAR()), e.actor(KEV()), e.actor(ALC(True)); v = [e.actor(C.make_npc(i)) for i in range(5)]
    def LIN(p, ch, x, y0, d, vel, fa=0.0): p.camina(ch, (x, y0), (x, y0 + d * vel * p.d['dur']), 0 if d > 0 else 180, fase=fa)
    car = e.prop(city.inst(city.proto('car/suv', city.CAR_S), (0, 0, 0), 180)); tax = e.prop(city.inst(city.proto('car/taxi', city.CAR_S), (0, 0, 0), 0))
    # mobiliario urbano por suscripcion
    BX, BY = -.425 * T, 2.35 * T
    e.mueble('bench', BX - .6, BY, 90, 9)
    for s_ in (-1, 1): R.box('poste', (.18, .18, 6.6), (BX - 2.0, BY + s_ * 1.7, 3.3), R.flat_mat('poste', (.35, .37, .4), .5))
    R.box('respaldo', (4.5, .1, 3.5), (BX - 1.98, BY, 8.1), R.flat_mat('resp', (.2, .22, .25), .6), 90); e.lamina('banca', (BX - 1.9, BY, 8.1), 4.4, 90, emite=.35)
    poste(e, 'arbol', -.70 * T, 3.25 * T, 3.4, 2.6, 25); poste(e, 'cruce', .40 * T, 5.25 * T, 3.6, 4.4, 0); poste(e, 'vagod_v', -.40 * T, 4.05 * T, 4.4, 1.2, 14)
    poste(e, 'sol', .44 * T, 10.2 * T, 3.6, 5.4, -12)
    # control de acceso (solo en C1)
    CY = 9.2 * T; m = R.flat_mat('portico', (.20, .24, .30), .5)
    acc = [e.prop(e.lamina('acceso', (0, CY - .3, 11.0), 11.4, 0, emite=.35)), e.prop(R.box('p1', (.7, .7, 13), (-7.4, CY, 6.5), m)), e.prop(R.box('p2', (.7, .7, 13), (7.4, CY, 6.5), m)), e.prop(R.box('p3', (15.5, .7, 5.2), (0, CY + .1, 11.0), m))]
    rojo, blanco = R.flat_mat('rojo', (.75, .05, .05), .5), R.flat_mat('blanco', (.92, .92, .92), .5)
    for sx in (-1, 1):
        for j in range(4): acc.append(e.prop(R.box('barra', (1.15, .22, .5), (sx * (6.4 - j * 1.15), CY, 3.2), rojo if j % 2 else blanco)))

    p = e.plano('A1'); p.sol(210); D = p.d['dur']
    LIN(p, n, .40 * T, 2.1 * T, -1, 6, 0); LIN(p, k, .40 * T - 4.4, 2.2 * T, -1, 6, 1.4); p.cara(n, (0, 'calm')); p.cara(k, (0, 'dead'))
    for i, (x, y, d, s_) in enumerate([(-.405 * T, 1.0 * T, 1, 7), (-.405 * T, 4.6 * T, -1, 6.5), (.405 * T, 8.5 * T, -1, 7.2), (-.405 * T + 4, 9.6 * T, 1, 6.8)]): LIN(p, v[i], x, y, d, s_, i * .9)
    p.obj(car, 0, (-.2 * T, 9 * T, 0), 180); p.obj(car, D, (-.2 * T, 9 * T - 30 * D, 0), 180)
    p.camara((0, (3, -1.1 * T, 44), (3, 3.5 * T, 0), 26), (D, (2.2, -.35 * T, 30), (1.5, 3.6 * T, 1), 27))

    # la banca con plan basico: el vecino mira de reojo cuanto tiempo le queda
    p = e.plano('A2'); p.sol(48, 42); z = e.alto_sentado(v[1], 2.2); D = p.d['dur']
    p.en(v[1], BX - .75, BY, -90, z); p.pose(v[1], 0, **SENT, **RODILLAS); mira(p, v[1], (0, 0, 0), (.45, 0, 0), (.62, 9, 0), (1.05, 9, 0), (1.2, 0, 0))
    p.cara(v[1], (0, 'dead'), (.36, 'dead_blink'), (.48, 'awk_r'), (1.05, 'dead_blink'), (1.17, 'dead'))
    p.camina(v[0], (BX - 4.6, BY - 6.5), (BX - 4.6, BY + .5), 0, fase=.6); p.cara(v[0], (0, 'calm'))
    p.obj(tax, 0, (-.2 * T + 1, BY + 16, 0), 0); p.obj(tax, D, (-.2 * T + 1, BY + 40, 0), 0)
    p.camara((0, (BX + 16.5, BY - 4.2, 5.6), (BX - .6, BY, 5.5), 47))

    p = e.plano('C1'); p.usa(*acc); p.sol(-32, 42); D = p.d['dur']
    p.camina(k, (0, CY + 5), (0, CY - 9.5), 180, periodo=.66); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', 1.2, 2.5)
    for i, x, f in ((0, -4.4, 'side_r'), (4, 4.4, 'side_l')):
        p.en(v[i], x, CY + 2.6, 180); p.pose(v[i], 0, **PARADO); p.cara(v[i], (0, 'dead'), (.75, f), (1.9, 'dead_blink'), (2.0, f))
        s_ = 1 if x < 0 else -1; mira(p, v[i], (.7, 0, 0), (1.0, 0, 0), (1.7, -2, s_ * 30))
    p.en(v[3], 4.9, CY + 7.4, 180); p.pose(v[3], 0, **PARADO); p.cara(v[3], (0, 'tired'))
    p.camara((0, (0, CY - 25, 6.6), (0, CY, 5.5), 40))

    # el alcalde llega vestido de vecino
    HY = 10.8
    p = e.plano('O1'); p.sol(52, 44); p.camina(al, (-.44 * T, HY), (-.44 * T - 5.4, HY), 90, periodo=.7, amp=20); p.espalda(al)
    p.camara((0, (.02 * T, HY - 6.5, 6.6), (-.86 * T, HY + 1.2, 4.6), 37))
    p = e.plano('O2'); p.sol(-60, 62); AX = -.44 * T; HY -= 2.2; D = p.d['dur']
    p.en(al, AX, HY, 90); p.pose(al, 0, **PARADO); p.cara(al, (0, 'stern')); parpadea(p, al, 'stern', 'dead_blink', 1.02)
    LIN(p, v[2], .40 * T, HY + 7, -1, 4.5)
    p.camara((0, (AX - 8.4, HY - 1.6, 1.5), (AX, HY, 1.0), 44), (.10, (AX - 8.4, HY - 1.6, 1.5), (AX, HY, 1.0), 44), (.88, (AX - 9.2, HY - 1.2, 5.0), (AX, HY, 3.95), 44), (D, (AX - 8.6, HY - 1.0, 5.1), (AX, HY, 4.1), 44))
    e.listo()

# ------------------------------------------------------------------------------------------ CUARTO DEL NARRADOR
def cuarto():
    e = Escena('cuarto'); R.interior_world((.45, .5, .6), .5)
    R.room_shell(30, 24, 11, (.36, .52, .50), floor_mat=R.tile_floor_material((.55, .38, .24), (.50, .34, .21), .08), origin=(0, 6)); BY = 17.85; TOP = .384 * 9
    R.tint(city.proto('furniture/desk', 9), 'wood', (.52, .30, .17)); R.fur('desk', (3.3, -.9, 0), 180, 9); R.fur('computerKeyboard', (.64, -1.4, TOP), 180, 9); R.fur('chairDesk', (.92, .75, 0), 180, 5.5)
    R.fur('lampSquareTable', (3, -3, TOP), 200, 8); R.fur('speakerSmall', (-3.1, -3.3, TOP), 170, 8)
    R.fur('bookcaseOpen', (-9.0, BY - 2, 0), 0, 8); R.fur('books', (-8.7, BY - 1.6, 3.9), 0, 8); R.fur('pottedPlant', (-12, BY - 1.6, 0), 0, 8)
    R.box('wf', (6.6, .2, 5), (1.2, BY - .05, 6.4), R.flat_mat('wframe', (.93, .92, .9))); R.box('wg', (5.8, .22, 4.2), (1.2, BY - .06, 6.4), R.flat_mat('cielo', (.98, .55, .30), .1, emit=.6)); R.box('wb', (.15, .25, 4.2), (1.2, BY - .08, 6.4), R.flat_mat('wf2', (.93, .92, .9)))
    R.fur('rugRounded', (-4, 1.5, .02), 0, 8); e.mueble('bedSingle', 12.2, BY - 4, 0, 8)
    e.lamina('vagod_v', (-3.9, BY - .12, 6.7), 2.4, emite=.35); cal = e.prop(e.lamina('manana', (7.0, BY - .14, 8.05), 3.3, emite=.35))
    n, k = e.actor(NAR()), e.actor(KEV()); Z = e.alto_sentado(n, .357 * 5.5 + .01); H = Z + 5
    p = e.plano('B1'); r = p.rel; p.en(n, 0, 0, 180, Z); p.pose(n, 0, **SENT, **MESA)
    p.cara(n, (0, 'calm')); p.habla(n, r(E.pal(1, 'Excepto')), r(E.pal(1, 'yo')) - .06, 'calm', 'calm_talk'); p.habla(n, r(E.pal(1, 'yo')), r(E.fin(1)) - .05, 'smug', 'smug_talk'); p.cara(n, (r(E.fin(1)), 'smug'))
    p.pose(n, .45, Head=(0, 0, 0)); p.pose(n, .75, Head=(-3, 8, 5)); p.huss(n, 2, cara='smug_huss', luego='smug', cabeza=(-2, 7, 4))
    p.camara((0, (.1, -8.2, H + .7), (0, 0, H - 1.05), 40)); p.dof = (n.o['Head'], 2.8)
    p = e.plano('D1'); p.usa(cal); p.en(k, 5.5, 13.4, 180); p.pose(k, 0, **PARADO); p.cara(k, (0, 'dead'), (1.12, 'awk_r'), (1.5, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .5)
    p.camara((0, (5.9, .4, 5.4), (6.15, 13.6, 5.05), 46))
    p = e.plano('D2'); p.usa(cal); p.en(n, 3.0, 14.1, 180); p.en(k, 6.4, 13.2, 180); p.pose(n, 0, **PARADO); p.pose(k, 0, **PARADO)
    p.cara(n, (0, 'dead'), (.62, 'side_r'), (1.42, 'dead')); p.cara(k, (0, 'dead'), (1.0, 'side_l'), (1.46, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .35)
    mira(p, n, (.5, 0, 0), (.72, 0, 32), (1.28, 0, 32), (1.48, 0, 0)); mira(p, k, (.9, 0, 0), (1.1, 0, -32), (1.32, 0, -32), (1.52, 0, 0))
    p.camara((0, (4.7, -2.0, 5.7), (4.7, 13.6, 4.75), 44))
    e.luz((1.2, BY - 1, 6.4), 6, 500, (1, .7, .45), (-90, 0, 0), False); e.luz((0, -5.2, 6.2), 4, 260, (.78, .88, 1), (90, 0, 0), False)
    e.luz((-7, -6, 10.5), 6, 900, (1, .93, .85), (35, 0, -40)); e.luz((6, 4, 10.8), 10, 900, (1, .85, .7), (0, 0, 0), False); e.luz((4, 3, 9), 5, 800, (1, .92, .84), (50, 0, 0))
    e.listo()

# ------------------------------------------------------------------------------------------ HOSPITAL
def hospital():
    e = Escena('hospital'); R.interior_world((.7, .72, .75), .55)
    R.room_shell(30, 26, 11, (.74, .86, .84), wainscot=(.36, .58, .56), floor_mat=R.tile_floor_material((.86, .88, .86), (.70, .78, .76), .2), origin=(0, 5)); BY = 17.85
    e.lamina('madre', (0, BY - .15, 8.5), 9.8, emite=.35)
    e.mueble('bedSingle', -3.5, 13.2, 0, 9); e.mueble('sideTable', 2.75, 8.6, 0, 9); zt = 2.92; e.mueble('cardboardBoxOpen', 2.75, 8.6, 0, 8, z=zt)
    e.mueble('lampSquareFloor', -10.5, 16, 0, 8); e.mueble('pottedPlant', 8.2, 16, 0, 8)
    e.lamina('promo', (2.75, 8.6 - 1.42, zt + .62), 1.9, emite=.35)
    R.box('wf', (5, .2, 4.4), (-10, BY - .05, 6.2), R.flat_mat('wf', (.95, .95, .94))); R.box('wg', (4.3, .22, 3.7), (-10, BY - .06, 6.2), R.flat_mat('g', (.45, .68, .95), .1, emit=.8))
    k = e.actor(KEV()); m = e.actor(C.Character('mama', C.STYLES['mama'], hair=dict(kind='dream', color_hex='#3a2a1e'), seed=31)); d = e.actor(C.Character('doc', C.STYLES['doctor'], hair=dict(kind='shell', color_hex='#1f1a17', front=.72, side=.5, back=.3, part=.3), seed=33))
    zm = e.alto_sentado(m, 2.36)
    def base(p):
        p.en(k, 2.75, 8.75, 180, zt + .25, esc=.40); p.pose(k, 0, **PARADO); p.en(m, -2.9, 9.7, 180, zm); p.pose(m, 0, **SENT, **RODILLAS)
        p.en(d, .15, 13.6, 180); p.pose(d, 0, **PARADO); p.pose(d, 0, **{'Left Upper Arm': (-50, 0, 6), 'Right Upper Arm': (-50, 0, -6), 'Left Lower Arm': (-40, 0, 0), 'Right Lower Arm': (-40, 0, 0)})
    p = e.plano('H1'); base(p); p.cara(m, (0, 'calm'), (1.15, 'side_r')); parpadea(p, m, 'calm', 'blink', .7); p.cara(d, (0, 'dead'), (.95, 'side_r')); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', 1.3)
    mira(p, m, (.95, 0, 0), (1.25, 0, 26)); mira(p, d, (.75, 0, 0), (1.05, -6, 24)); p.camara((0, (.1, -7.4, 6.3), (.05, 11, 4.75), 34))
    p = e.plano('H2'); base(p); p.cara(k, (0, 'dead'), (1.02, 'awk_r')); parpadea(p, k, 'dead', 'dead_blink', .5); p.cara(d, (0, 'side_r')); p.cara(m, (0, 'calm'))
    p.camara((0, (2.75, .9, zt + 2.7), (2.75, 8.7, zt + 1.3), 62)); p.dof = (k.o['Head'], 4)
    e.luz((0, 4, 10.8), 14, 1900, (1, .98, .95)); e.luz((-6, -6, 8), 8, 900, (1, .95, .88), (55, 0, -25), False); e.luz((8, 12, 10.6), 8, 600, sombra=False)
    e.listo()

# ------------------------------------------------------------------------------------------ MUNICIPALIDAD
def muni():
    e = Escena('muni'); R.interior_world((.6, .65, .72), .55); TOP = .384 * 9
    R.room_shell(46, 36, 11.5, (.86, .83, .72), wainscot=(.42, .30, .20), floor_mat=R.tile_floor_material((.82, .80, .74), (.62, .60, .55), .2), origin=(3, 8), front=True)
    FY, BY, RX = -9.85, 25.85, 25.85
    R.tint(city.proto('furniture/desk', 9), 'wood', (.52, .30, .17)); R.fur('desk', (3.3, -.9, 0), 180, 9); mon = R.fur('computerScreen', (1.57, -3.15, TOP), 180, 8); R.fur('computerKeyboard', (1.13, -1.45, TOP), 180, 8); R.fur('computerMouse', (-1.75, -1.5, TOP), 180, 8)
    R.fur('books', (2.9, -2.2, TOP), 200, 8); R.fur('plantSmall2', (2.75, -3.7, TOP), 0, 8); R.fur('chairDesk', (.92, .75, 0), 180, 5.5)
    scr = R.screen_plane(R.screen_material('muni', 1.3), (0, 0, 0), 2.84, 1.66, tilt=8); e.fijo(mon); e.fijo(scr); scr.parent = mon; scr.location = (1.57, .31, 1.45)
    wf, gl = R.flat_mat('wframe', (.95, .95, .94)), R.flat_mat('glass', (.45, .68, .95), .1, emit=.7)
    for x in (-9, 9): R.box('wf', (7.4, .2, 5.4), (x, FY + .05, 6.2), wf); R.box('wg', (6.6, .22, 4.6), (x, FY + .06, 6.2), gl)
    for x in (-12, 20): R.box('wf', (6.4, .2, 5.4), (x, BY - .05, 6.2), wf); R.box('wg', (5.6, .22, 4.6), (x, BY - .06, 6.2), gl)
    pm = R.flat_mat('poster', (.98, .80, .22), .6)
    for x in (-2.6, 15.2):
        ob = [R.box('poster', (4.2, .1, 5.6), (x, FY + .08, 6.6 if x > 0 else 6), pm)] + [R.text_sign(t, (x, FY + .16, z + (.6 if x > 0 else 0)), s_, c, rot=(90, 0, 180), font=f) for t, z, s_, c, f in (('PREMIUM', 7.6, .95, (.45, .22, .02), R.FONT_B), ('Hazte ciudadano', 6.3, .48, (.30, .16, .02), R.FONT_R), ('7 días gratis', 4.9, .62, (.85, .10, .15), R.FONT_B))]
        if x > 0: pos2 = [e.prop(o) for o in ob]
    R.text_sign('MUNICIPALIDAD', (12, BY - .1, 9.2), 1.35, (.12, .22, .42)); R.box('board', (15.5, .15, 2.2), (12, BY - .02, 9.2), R.flat_mat('board', (.95, .93, .86)))
    for x in (-6, -1.6, 3.2): R.fur('bookcaseClosedDoors', (x, BY - 2.1, 0), 180, 8)
    R.fur('pottedPlant', (18.2, BY - 1.6, 0), 0, 8); R.fur('pottedPlant', (5.6, BY - 1.6, 0), 0, 8)
    for q in range(4): R.fur('chair', (RX - 2.4, 3.3 + q * 3.2, 0), -90, 9)
    e.lamina('turno', (RX - .2, 7.2, 8.4), 5.0, -90, emite=1.0)
    # despacho del alcalde (madera oscura)
    des = [e.fijo(e.mueble('desk', 12.0, 10.8, 180, 9, var='alc', tinte=CAOBA)[0]), e.fijo(R.fur('computerScreen', (10.6, 11.2, TOP), 150, 8)), e.fijo(R.fur('chairDesk', (12.95, 14.2, 0), 180, 5.5)), e.fijo(R.fur('books', (15.0, 11.2, TOP), 200, 8))]
    R.box('mastil', (.15, .15, 8.5), (7.6, BY - 3, 4.25), R.flat_mat('pole', (.75, .62, .25), .3))
    for j, c in enumerate([(.12, .33, .70), (.95, .95, .95), (.12, .33, .70)]): R.box('flag', (3.0, .05, .8), (6.0, BY - 3, 7.9 - j * .8), R.flat_mat('flag', c, .8))
    pro = e.prop(e.lamina('prohibido', (15.2, FY + .3, 8.25), 4.4, 180, emite=.35))
    d25, d24 = e.prop(e.lamina('dni25', (0, 0, 0), 2.7, 0, 8, emite=.35)), e.prop(e.lamina('dni24', (0, 0, 0), 2.7, 0, 8, emite=.35))
    n, k, al, c1, w1, w3 = [e.actor(x) for x in (NAR(), KEV(), ALC(), C.make_npc(4), C.make_npc(1), C.make_npc(3))]
    ZK = e.alto_sentado(k, .357 * 5.5 + .01); ZA = e.alto_sentado(al, .357 * 5.5 + .01); ZS = {ch: e.alto_sentado(ch, .24 * 9 - .01) for ch in (n, k, w1, w3)}
    def silla(p, ch, q): p.en(ch, RX - 1.3 - .55 * (q % 2), 2.4 + q * 3.2, 90, ZS[ch]); p.pose(ch, 0, **SENT, **RODILLAS)   # alternados en profundidad: las mangas no se cruzan
    def despacho(p): p.en(al, 12.0, 13.45, 180, ZA); p.pose(al, 0, **SENT, **MESA)
    def fondo(p):                                            # vecinos que esperan turno: uno se va quedando dormido
        silla(p, w1, 0); silla(p, w3, 3); p.cara(w1, (0, 'tired'), (p.d['dur'] * .5, 'dead_blink')); mira(p, w1, (0, 0, 0), (p.d['dur'] * .8, -20, 0)); p.cara(w3, (0, 'dead')); parpadea(p, w3, 'dead', 'dead_blink', 1.0)
    AN, AK = (10.35, 7.6), (13.75, 7.0)

    p = e.plano('E1'); fondo(p); p.usa(*pos2); D = p.d['dur']; p.camina(n, (16.3, -4.7), (16.3, 2.6), 0, .66); p.camina(k, (19.9, -4.9), (19.9, 2.4), 0, .66, fase=math.pi)
    p.cara(n, (0, 'calm')); parpadea(p, n, 'calm', 'blink', 1.1); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .6); p.camara((0, (18.3, 13.2, 6.0), (18.1, -2, 4.9), 40), (D, (18.0, 15.0, 5.8), (18.1, 0, 4.5), 40))
    p = e.plano('E2'); fondo(p); silla(p, n, 1); silla(p, k, 2); p.cara(n, (0, 'dead'), (.7, 'side_r'), (1.2, 'dead')); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .45, 1.25)
    p.camara((0, (10.6, 7.2, 6.4), (RX, 7.2, 5.9), 44))
    # el alcalde explica: por encima de los hombros de los dos
    p = e.plano('F1'); r = p.rel; despacho(p); p.en(n, 10.2, 6.9, 0); p.en(k, 13.8, 7.5, 0); p.pose(n, 0, **PARADO); p.pose(k, 0, **PARADO); p.espalda(n, k)
    p.habla(al, .1, p.d['dur'], 'stern', 'stern_talk'); U, L_ = 'Right Upper Arm', 'Right Lower Arm'
    for t, a, b in ((.5, MESA[U], MESA[L_]), (.75, (-78, 0, 16), (-52, 0, 0)), (1.5, (-78, 0, 16), (-52, 0, 0)), (1.75, MESA[U], MESA[L_])): p.pose(al, t, **{U: a, L_: b})
    p.pose(al, .8, Head=(0, 0, 0)); p.pose(al, 1.1, Head=(4, 0, 4)); mira(p, k, (1.1, 0, 0), (1.4, 0, 14)); p.camara((0, (12.0, -.4, 7.0), (12.0, 13.6, 5.25), 42))
    p = e.plano('F2'); p.usa(*pos2); p.quita(*des); p.en(n, 13.7, 7.0, 0); p.en(k, 16.9, 7.7, 0); p.pose(n, 0, **PARADO); p.pose(k, 0, **PARADO); fondo(p)
    p.cara(n, (0, 'dead'), (.72, 'side_l')); parpadea(p, n, 'dead', 'dead_blink', .55); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', 1.0); mira(p, n, (.7, 0, 0), (.95, 0, -26))
    p.camina(c1, (22.6, -5.5), (17.8, -5.5), 90, .7, 20); p.cara(c1, (0, 'tired')); p.camara((0, (15.3, 21.6, 5.9), (15.3, 7, 5.0), 42))

    def compu(p): p.en(k, 0, 0, 180, ZK); p.pose(k, 0, **SENT, **MESA, Head=(-8, 0, 0))
    p = e.plano('G1'); compu(p); p.espalda(k); D = p.d['dur']; t = 0; q = 1
    while t < D - .2: p.pose(k, t, **{'Left Lower Arm': (-35 + 5 * q, 0, 0), 'Right Lower Arm': (-35 - 5 * q, 0, 0)}); t += .14; q = -q
    p.camara((0, (4.6, 5.6, 8.6), (-.1, -3.4, 4.7), 33), (D, (3.0, 2.9, 7.6), (0, -3.4, 4.9), 37)); p.dof = (scr, 4)
    p = e.plano('G2'); compu(p); p.quita(mon, scr); p.en(n, -2.7, 4.4, 180); p.pose(n, 0, **PARADO); p.cara(n, (0, 'dead')); parpadea(p, n, 'dead', 'dead_blink', .6); p.cara(k, (0, 'dead')); p.huss(k, 10, cara='flat_huss', luego='dead', cabeza=(-4, 0, 0))
    p.en(c1, 2.0, 5.6, 180); p.pose(c1, 0, **PARADO); p.cara(c1, (0, 'tired')); p.en(w1, 3.0, 10.5, 180); p.pose(w1, 0, **PARADO); p.cara(w1, (0, 'dead')); mira(p, c1, (.5, 0, 0), (.8, -8, 6))
    p.camara((0, (1.1, -8.2, ZK + 5.8), (.05, 0, ZK + 3.95), 40)); p.dof = (k.o['Head'], 2.8); frente = p
    # credencial: de 25 a 24 justo en la palabra
    p = e.plano('I1'); r = p.rel; sw = r(E.pal(11, '24')) - .04; p.en(k, 13.2, 3.6, 180); p.pose(k, 0, **{**PARADO, **CARTEL_BRAZOS}); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .5, sw + .9)
    p.en(n, 10.6, 7.4, 180); p.pose(n, 0, **PARADO); p.cara(n, (0, 'dead'), (sw + .3, 'side_r'), (sw + 1.15, 'dead')); mira(p, n, (sw + .15, 0, 0), (sw + .4, -4, 26), (sw + 1.05, -4, 26), (sw + 1.3, 0, 0))
    for o, v in ((d25, ((0, 1), (sw, 0))), (d24, ((0, 0), (sw, 1)))): p.obj(o, 0, (13.2, .85, 3.0)); p.ver(o, *v)
    p.pose(k, sw - .08, **CARTEL_BRAZOS); p.camara((0, (12.9, -8.6, 5.1), (12.9, 3.6, 3.15), 43))
    # el alcalde lo descubre
    p = e.plano('J1'); despacho(p); p.cara(al, (0, 'stern_r'), (.5, 'dead_blink'), (.62, 'stare'), (1.3, 'dead_blink'), (1.42, 'stern')); mira(p, al, (0, -6, 24), (.85, -6, 24), (1.25, 0, 0))
    p.en(c1, 15.6, 17.6, 180); p.pose(c1, 0, **PARADO); p.cara(c1, (0, 'dead'), (.95, 'side_l')); mira(p, c1, (.8, 0, 0), (1.05, 0, -24)); p.camara((0, (13.4, .6, 6.5), (12.5, 13.6, 5.5), 48))
    p = e.plano('J2'); p.usa(pro); p.en(al, 13.4, -7.0, 0); p.pose(al, 0, **PARADO); p.cara(al, (0, 'stern'), (.95, 'stern_r')); parpadea(p, al, 'stern', 'dead_blink', .55); mira(p, al, (.85, 0, 0), (1.1, 0, 22))
    p.en(c1, 17.1, -7.5, 0); p.pose(c1, 0, **PARADO); p.cara(c1, (0, 'dead'), (.5, 'side_r'), (1.15, 'dead')); p.camara((0, (15.2, 9.0, 5.9), (15.2, -8, 5.4), 42))
    techo = e.luz((2, 2, 11.2), 16, 2600); e.luz((14, 12, 11.2), 16, 2400); e.luz((-6, -9, 7), 6, 600, (1, .95, .88), (60, 0, -30), False); e.luz((14, 19, 9), 6, 1500, (1, .95, .88), (-50, 0, 0), False); e.luz((13, -7, 9), 7, 650, (1, .95, .88), (55, 0, 0), False); pant = e.luz((0, -2.9, TOP + 1.5), 2.6, 120, (.75, .85, 1), (90, 0, 0), False)
    frente.tono(techo, (0, 1500, (1, .97, .92))); frente.tono(pant, (0, 45, (.75, .85, 1)))
    e.listo()

# ------------------------------------------------------------------------------------------ CONCEJO MUNICIPAL
def concejo():
    e = Escena('concejo'); R.interior_world((.5, .52, .58), .5); TOP = .384 * 9
    R.room_shell(44, 34, 14, (.50, .36, .26), wainscot=(.24, .14, .09), floor_mat=R.tile_floor_material((.46, .16, .16), (.42, .14, .14), .2), origin=(0, 5)); BY = 21.85
    R.box('marco', (13.6, .2, 8.8), (0, BY - .05, 9.2), R.flat_mat('marco', (.08, .08, .1), .5))
    ps = {q: e.prop(e.lamina('clave' + q, (0, BY - .2, 9.2), 13.0, emite=1.0)) for q in ('', '13', '14', '15', '16')}
    X = (-7.8, -3.9, 0, 3.9, 7.8)
    for x in X: e.mueble('desk', x, 9.4, 180, 9, tinte=CAOBA); R.fur('chairDesk', (x + .92, 13.05, 0), 180, 5.5)
    for x in (-15, 15): e.mueble('pottedPlant', x, BY - 2, 0, 9); e.mueble('bookcaseClosedDoors', x * 1.25, BY - 1.6, 180, 9)
    for sx in (-1, 1):
        for j, c in enumerate([(.12, .33, .70), (.95, .95, .95), (.12, .33, .70)]): R.box('fl', (2.6, .06, .8), (sx * 10.2, BY - 1.4, 9.4 - j * .8), R.flat_mat('fl', c, .8))
        R.box('ma', (.15, .15, 10), (sx * 8.9, BY - 1.4, 5), R.flat_mat('pole', (.75, .62, .25), .3))
    e.mueble('computerKeyboard', 0, 10.4, 180, 8, TOP)
    for x in (-7.2, -3.3, 4.6, 8.4): e.mueble('books', x, 9.2, 200, 7, TOP)
    al = e.actor(ALC()); co = [e.actor(C.make_concejal(i)) for i in range(4)]; fila = [co[0], co[1], al, co[2], co[3]]; Z = [e.alto_sentado(c, 1.97) for c in fila]
    def base(p, pant):
        for c, x, z in zip(fila, X, Z): p.en(c, x, 12.3, 180, z); p.pose(c, 0, **SENT, **MESA); p.cara(c, (0, 'stern' if c is al else 'dead'))
        if pant is not None: p.usa(ps[pant])
    def gira(p, c, t0, yaw, t1=None, f=None):
        mira(p, c, (t0 - .18, 0, 0), (t0, 0, yaw))
        if t1: mira(p, c, (t1, 0, yaw), (t1 + .18, 0, 0))
        if f: p.cara(c, (t0 - .1, f), *(((t1 + .1, 'dead'),) if t1 else ()))
    p = e.plano('L1'); base(p, ''); gira(p, co[1], .9, 24, 1.7, 'side_r'); parpadea(p, co[2], 'dead', 'dead_blink', 1.1); parpadea(p, al, 'stern', 'dead_blink', .6); mira(p, al, (.9, 0, 0), (1.2, -8, 0)); p.camara((0, (0, -11.6, 9.4), (0, 14, 6.3), 40))
    p = e.plano('L2'); base(p, ''); D = p.d['dur']; gira(p, co[0], .55, 28, None, 'side_r'); gira(p, co[1], .95, -28, None, 'side_l'); p.cara(co[2], (1.2, 'side_l'))
    p.camara((0, (-10.4, 1.6, 5.9), (-6.6, 12.3, 4.95), 42), (D, (-5.6, 1.2, 5.9), (-2.9, 12.3, 4.95), 42))
    p = e.plano('M1'); base(p, '13'); gira(p, co[1], .55, 26, None, 'side_r'); gira(p, co[2], .75, -26, None, 'side_l'); parpadea(p, al, 'stern', 'dead_blink', 1.0); p.camara((0, (0, -7.4, 7.0), (0, 14, 6.2), 40))
    p = e.plano('M2'); base(p, None); h = [p.rel(x) for x in E.HITS[16]]
    for q, a, b in (('13', 0, h[0]), ('14', h[0], h[1]), ('15', h[1], h[2]), ('16', h[2], None)): p.ver(ps[q], (0, a == 0), *(((a, 1),) if a else ()), *(((b, 0),) if b else ()))
    p.huss(al, 16, cara='flat_huss', luego='stern'); p.cara(co[1], (0, 'side_r')); p.cara(co[2], (0, 'side_l')); mira(p, co[1], (0, 0, 24)); mira(p, co[2], (0, 0, -24)); p.camara((0, (0, -2.6, 7.6), (0, 13, 5.95), 41))
    e.luz((0, 4, 13.5), 16, 3600, (1, .93, .84)); e.luz((0, -7, 9), 9, 1700, (1, .92, .84), (62, 0, 0), False); e.luz((0, 17, 12), 10, 700, (.8, .88, 1), (0, 0, 0), False)
    e.listo()

# ------------------------------------------------------------------------------------------ SALA DE LA CASA
def sala():
    e = Escena('sala'); R.interior_world((.55, .55, .6), .5); FOTO = os.path.exists(os.path.join(ROOT, 'assets/propios/foto_kevin.png'))
    R.room_shell(34, 28, 11, (.66, .52, .40), floor_mat=R.tile_floor_material((.50, .34, .22), (.45, .30, .19), .08), origin=(0, 4), front=True); BY, FY = 17.85, -9.85
    e.mueble('loungeSofa', 0, 13.2, 0, 12.6, tinte={'carpet': (.16, .30, .36), 'wood': (.20, .12, .07)}); zt = e.mueble('tableCoffee', 0, 7.4, 0, 9, tinte={'wood': (.30, .17, .09)})[1]; e.mueble('rugRectangle', 0, 7.4, 0, 11, .02)
    e.mueble('lampRoundFloor', 8.9, 15.6, 0, 8.5); e.mueble('pottedPlant', -8.9, 15.6, 0, 8.5); e.mueble('bookcaseOpen', 13.4, 16.2, 0, 8.5)
    R.box('wf', (5.2, .2, 4.4), (-5.9, BY - .05, 8.0), R.flat_mat('wf', (.95, .94, .92))); R.box('wg', (4.5, .22, 3.7), (-5.9, BY - .06, 8.0), R.flat_mat('vid', (.55, .75, .95), .1, emit=.75)); R.box('wb', (.14, .25, 3.7), (-5.9, BY - .08, 8.0), R.flat_mat('wf2', (.95, .94, .92)))
    banderines(-7.6, 7.6, 7.0, 10.95, 15, .75, .95)
    # television con la suscripcion del cumpleanos
    zc = e.mueble('cabinetTelevision', 0, FY + 2.0, 180, 8)[1]; e.mueble('televisionModern', 0, FY + 2.0, 180, 9.4, zc)
    r0, r1 = [e.prop(e.lamina(q, (0, FY + 2.55, zc + 2.52), 5.75, 180, emite=1.0)) for q in ('renov0', 'renov1')]
    anio = [e.prop(e.lamina(f'anio{j}', (-.35, BY - .14, 9.0), 2.5, emite=.35)) for j in range(1, 10)]
    fotos = [e.prop(e.lamina('foto', (1.95 + (j % 3) * 1.36, BY - .14, 9.95 - (j // 3) * 1.52), 1.18, emite=.35)) for j in range(9)] if FOTO else []
    bando = e.prop(e.lamina('prohibido', (-1.0, BY - .14, 8.7), 2.5, emite=.35))          # el bando que prohibe las pruebas, firmado por el propio alcalde
    # pastel con velas de numero
    tz = e.mueble('cake-birthday', 0, 7.2, 15, 4.2, zt, True, 'food')[0]; cera = R.text_sign('24', (0, 7.1, zt + 1.62), 1.35, (1, .72, .10), extrude=.09); borde = R.text_sign('24', (0, 7.16, zt + 1.62), 1.35, (.80, .12, .22), extrude=.05); borde.data.offset = .055
    mesa = bpy.data.objects.new('tarta', None); e.sc.collection.objects.link(mesa); e.props.append(mesa)
    for o in (tz, cera, borde): o.parent = mesa
    tarta = [tz, e.prop(cera), e.prop(borde)]
    def pastel(p, dx=0.0): p.usa(*tarta); p.obj(mesa, 0, (dx, 0, 0))
    kb1 = e.prop(e.mueble('computerKeyboard', 0, 0, 180, 7.4)[0]); kb0 = kb1.location.copy()
    n, k, al = e.actor(NAR()), e.actor(KEV()), e.actor(ALC(True)); Z = {c: e.alto_sentado(c, 2.9) for c in (n, k, al)}; ZP = e.alto_sentado(k, .06); SY = 13.6
    def sof(p, c, x, dy=0.0, brazos=RODILLAS): p.en(c, x, SY + dy, 180, Z[c]); p.pose(c, 0, **SENT, **brazos)
    def teclado(p, x, y, z): p.obj(kb1, 0, (kb0.x + x, kb0.y + y, kb0.z + z), 180)

    # Kevin, sentado en el piso como un nino, activa la renovacion con una tecla
    p = e.plano('K1'); r = p.rel; sw = r(E.pal(13, 'activado')); p.en(k, -1.5, -2.6, 180, ZP); p.pose(k, 0, **SENT, **MESA); p.espalda(k); p.usa(r0, r1); p.ver(r0, (0, 1), (sw, 0)); p.ver(r1, (0, 0), (sw, 1)); teclado(p, -1.5, -4.35, 1.12)
    U, L_ = 'Right Upper Arm', 'Right Lower Arm'
    for t, a, b in ((sw - .34, MESA[U], MESA[L_]), (sw - .14, (-84, 0, 44), (-65, 0, 0)), (sw, (-54, 0, 4), (-29, 0, 0)), (sw + .18, MESA[U], MESA[L_])): p.pose(k, t, **{U: a, L_: b})
    p.unos.append((sw - .36, sw + .2)); mira(p, k, (sw + .3, 0, 0), (sw + .6, 10, 0)); p.camara((0, (.15, 8.8, 6.6), (0, -7.4, 4.1), 45))
    p = e.plano('K2'); sof(p, k, 2.0); sof(p, n, -2.0); pastel(p); p.usa(*fotos[:1]); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .6); p.cara(n, (0, 'side_r'), (.85, 'dead')); mira(p, n, (0, 0, 24), (.7, 0, 24), (.92, 0, 0)); p.camara((0, (0, -5.6, 7.0), (0, 13, 5.2), 42))
    # nueve anos: Kevin no se mueve; todo lo demas salta
    p = e.plano('N1'); sof(p, k, 2.0); pastel(p); D = p.d['dur']; st = (D - .35) / 8; p.cara(k, (0, 'dead')); p.en(n, -2.0, SY, 180, Z[n]); p.pose(n, 0, **SENT)
    POS = [('calm', 0, RODILLAS), ('side_r', 24, MESA), ('tired', -10, RODILLAS), ('blink', 0, MESA), ('awk_r', 30, RODILLAS), ('dead', -24, MESA), ('surprised', 8, RODILLAS), ('tired', 16, MESA), ('dead', 0, RODILLAS)]
    TON = [(1, .92, .82), (.80, .88, 1), (1, .84, .66), (.86, .95, .88)]
    for j in range(9):
        t = j * st; f, y, br = POS[j]
        for a in [t] + ([t + st - .001] if j < 8 else []): p.pose(n, a, Head=(0, y, 0), **br)
        p.cara(n, (t, f)); p.ver(anio[j], (0, j == 0), *(((t, 1),) if j else ()), *(((t + st, 0),) if j < 8 else ()))
        if FOTO: p.ver(fotos[j], (0, j == 0), *(((t, 1),) if j else ()))
    p.camara((0, (0, -6.2, 7.1), (0, 13, 5.45), 41)); tonos = p
    p = e.plano('N2'); sof(p, k, 2.0); sof(p, n, -2.0); p.usa(*fotos, anio[8]); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', .85, 1.75); p.cara(n, (0, 'dead')); p.camara((0, (2.0, .2, 6.4), (2.0, 13.6, 6.15), 46))
    # la visita: el narrador sigue sentado en medio
    def trio(p):
        sof(p, al, -3.35, -.7); sof(p, n, 0); sof(p, k, 3.35, -.7, MESA); p.usa(*fotos, bando); pastel(p, 1.9); teclado(p, 3.35, SY - 2.45, 2.9 + 1.06)
    p = e.plano('P1'); trio(p); p.cara(k, (0, 'dead')); parpadea(p, k, 'dead', 'dead_blink', 1.3); p.cara(n, (0, 'dead'), (1.3, 'side_l')); p.cara(al, (0, 'stern'), (.65, 'stern_r')); mira(p, al, (0, 0, 0), (.55, 0, 0), (.8, 0, 30)); p.camara((0, (0, -6.6, 7.0), (0, 13, 4.7), 35))
    p = e.plano('P2'); trio(p); r = p.rel; p.cara(al, (0, 'stern_r')); p.habla(al, r(E.ini(22)), r(E.fin(22)), 'stern', 'stern_talk'); p.cara(al, (r(E.fin(22)), 'awk_r')); mira(p, al, (0, 0, 30), (.25, 0, 16)); p.pose(al, 0, **{'Upper Torso': (0, 0, 0)}); p.pose(al, .55, **{'Upper Torso': INCLINA}); p.cara(n, (0, 'side_l'), (1.25, 'dead')); parpadea(p, n, 'dead', 'dead_blink', 2.1); p.camara((0, (-1.75, -1.6, 6.5), (-1.7, 13, 5.45), 43))
    # el remate: pregunta por una prueba gratuita debajo de su propio bando; Kevin mira la tecla
    p = e.plano('Q1'); trio(p); r = p.rel; p.cara(al, (0, 'stern_r')); p.habla(al, r(E.ini(23)), p.d['dur'], 'stern', 'stern_talk'); mira(p, al, (0, 0, 16)); p.pose(al, 0, **{'Upper Torso': INCLINA}); p.cara(n, (0, 'dead')); p.camara((0, (-6.6, 1.2, 6.2), (-2.35, 13, 6.3), 40))
    p = e.plano('Q2'); trio(p); p.cara(k, (0, 'side_l'), (.62, 'dead_blink'), (.74, 'dead')); mira(p, k, (0, 0, -24), (.55, 0, -24), (.80, 24, 0)); p.cara(n, (0, 'side_r')); mira(p, n, (0, 0, 24)); p.camara((0, (3.0, 1.0, 6.9), (3.0, 13, 5.35), 46))
    p = e.plano('R1'); trio(p); p.cara(al, (0, 'side_r')); p.cara(n, (0, 'dead')); p.cara(k, (0, 'dead')); p.huss(k, 24, cara='flat_huss', luego='dead'); D = p.d['dur']; p.cara(al, (D - .62, 'dead')); mira(p, al, (0, 0, 24), (D - .8, 0, 24), (D - .6, 0, 0))
    mira(p, n, (0, 0, 0), (D - .62, 0, 0), (D - .42, -1, 30)); p.camara((0, (7.0, 1.4, 7.1), (.05, 13, 5.1), 31.5))      # de costado: las tres caras en profundidad y el pastel adelante; el narrador termina mirando a camara
    key = e.luz((0, 4, 10.7), 14, 2100, (1, .92, .82)); e.luz((0, -7, 8.5), 7, 1000, (1, .93, .85), (62, 0, 0), False); e.luz((8.9, 14, 7), 2, 160, (1, .75, .45), (0, 0, 0), False); e.luz((0, 9, 9.5), 7, 500, (1, .95, .9), (-55, 0, 0), False); e.luz((0, FY + 3.4, 5.4), 4, 260, (.8, .88, 1), (90, 0, 0), False)
    tonos.tono(key, *[(j * st, 2100, TON[j % 4]) for j in range(9)])
    e.listo()

if __name__ == '__main__': globals()[sys.argv[1]]()
