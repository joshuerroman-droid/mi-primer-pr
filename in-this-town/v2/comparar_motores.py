"""Compara motores de render en un mismo cuadro de la v0.2 y mide cada uno.
Uso: python comparar_motores.py <escenario.blend> <plano> <salida> [escala]
Con la maquina libre, para que los tiempos sirvan. Cada motor renderiza dos veces y solo cuenta la segunda."""
import os, sys, time
import bpy
blend, plano, sal = os.path.abspath(sys.argv[1]), sys.argv[2], os.path.abspath(sys.argv[3]); esc = int(sys.argv[4]) if len(sys.argv) > 4 else 50; os.makedirs(sal, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend); sc = bpy.context.scene; b = list(sc['planos']); m = sc.timeline_markers[plano]; f = (m.frame + dict(zip(b[::2], b[1::2]))[m.frame]) // 2
sc.frame_set(f); sc.camera = m.camera; sc.render.resolution_percentage = esc
def prueba(n, motor, prep, veces=2):
    sc.render.engine = motor; prep(); sc.render.filepath = os.path.join(sal, f'{plano}_{n}.png')
    for _ in range(veces): t = time.time(); bpy.ops.render.render(write_still=True); t = time.time() - t
    print(f'MOTOR {plano} {n}: {t:.2f} s por cuadro', flush=True)
def ee(m, ray, step, sub):
    def g(): e = sc.eevee; e.taa_render_samples = m; e.shadow_ray_count = ray; e.shadow_step_count = step; sc.render.simplify_subdivision_render = sub
    return g
def wb():
    s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'TEXTURE'; s.show_shadows = True; s.show_cavity = True; sc.display.render_aa = '8'
def cy(m):
    def g(): c = sc.cycles; c.device = 'CPU'; c.samples = m; c.use_denoising = True; c.max_bounces = 4
    return g
EE = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in {i.identifier for i in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items} else 'BLENDER_EEVEE_NEXT'
prueba('eevee_v01', EE, ee(16, 2, 6, 4)); prueba('eevee_v02', EE, ee(5, 1, 3, 1)); prueba('workbench', 'BLENDER_WORKBENCH', wb)
try: prueba('cycles', 'CYCLES', cy(16), 1)
except Exception as e: print('CYCLES no disponible', e)
