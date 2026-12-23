"""Guion definitivo v0.2 (literal, no modificar). Cada linea es una frase de narracion.
'huss' marca las tres exhalaciones."""
LINES = [
    "En esta ciudad, todo funciona con suscripción.",
    "Excepto yo.",
    "huss",
    "Mi amigo Kevin nació durante una promoción del Día de la Madre.",
    "Tiene acceso gratuito a la ciudad hasta los 25 años.",
    "Mañana cumple 25.",
    "Kevin dice que tiene un plan.",
    "Esta mañana fuimos a la municipalidad para modificar su fecha de nacimiento.",
    "El alcalde nos explicó que esa función era exclusiva de los ciudadanos premium.",
    "Kevin solicitó los siete días de prueba gratuita.",
    "huss",
    "Ahora Kevin tiene 24 años nuevamente.",
    "El alcalde descubrió lo que habíamos hecho y prohibió las pruebas gratuitas.",
    "Pero Kevin ya había activado la renovación automática de su cumpleaños.",
    "Intentaron desactivarla durante una sesión extraordinaria del concejo municipal.",
    "No recordaban la contraseña.",
    "huss",
    "Han pasado nueve años desde entonces.",
    "Kevin sigue teniendo 24.",
    "Ayer, el alcalde vino a nuestra casa.",
    "No llevaba uniforme ni estaba acompañado por sus secretarios.",
    "Quería hablar con Kevin en privado.",
    "Su esposa cumple 50 el próximo lunes.",
    "huss",
]
# texto hablado: numeros en palabras para que el TTS no dude (el subtitulo muestra el guion literal)
SPOKEN = {
    "25": "veinticinco", "24": "veinticuatro", "50": "cincuenta",
}
def spoken(line):
    for k, v in SPOKEN.items():
        line = line.replace(k, v)
    return line
