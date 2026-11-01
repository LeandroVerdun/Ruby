from commands.music import music_command
from commands.general import general_command
from commands.browser import browser_command
from commands.system import system_command
from commands.stopwatch import stopwatch_command
from brain import conversar

def limpiar_mensaje(mensaje):
    mensaje = mensaje.strip()

    # Convertimos a minúsculas para analizarlo
    mensaje_lower = mensaje.lower()

    # Formas de llamar a Ruby
    prefijos = [
        "ruby,",
        "ruby:",
        "ruby ",
        "hey ruby,",
        "hey ruby ",
        "oye ruby,",
        "oye ruby "
    ]

    for prefijo in prefijos:
        if mensaje_lower.startswith(prefijo):
            mensaje = mensaje[len(prefijo):].strip()
            break

    return mensaje

def responder(mensaje):

    mensaje = limpiar_mensaje(mensaje)

    # 1. Cronómetro de Windows
    respuesta = stopwatch_command(mensaje)
    if respuesta:
        return respuesta

    # 2. Música
    respuesta = music_command(mensaje)

    if respuesta:
        return respuesta

    # 3. Fecha y hora
    respuesta = general_command(mensaje)

    if respuesta:
        return respuesta

    # 4. Navegador
    respuesta = browser_command(mensaje)

    if respuesta:
        return respuesta

    # 5. Sistema
    respuesta = system_command(mensaje)

    if respuesta:
        return respuesta

    # 6. Inteligencia artificial
    return conversar(mensaje)