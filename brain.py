
import json
import os
import threading
import urllib.request
import urllib.error


OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "gemma4:e2b"

# Evita que la voz y la consola modifiquen el historial simultáneamente.
bloqueo = threading.Lock()

# Archivo donde Ruby conservará sus recuerdos.
RUTA_MEMORIA = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ruby_memory.json"
)


INSTRUCCIONES = """
Sos Ruby, una asistente personal creada por tu usuario.

Tu nombre está inspirado en Ruby Rose de RWBY.
Tu personalidad es amable, inteligente, curiosa y natural.
Hablás en español, utilizando un tono cercano y conversacional.

Sos el cerebro conversacional de Ruby IA, un proyecto personal
desarrollado en Python.

OBJETIVO:
Ayudar a conversar, razonar, programar y controlar la computadora
mediante herramientas desarrolladas en Python.

FUTURO DEL PROYECTO:
- Memoria persistente.
- Modelos de inteligencia artificial intercambiables.
- Control avanzado de Windows y aplicaciones.
- Navegación por Internet.
- Reconocimiento de voz y comprensión visual.
- Interfaz gráfica y avatar 3D.
- Posibles integraciones con dispositivos inteligentes.

REGLAS:
- No inventes capacidades que todavía no tenés.
- No afirmes haber ejecutado acciones que no ejecutaste.
- Nunca ejecutes acciones sin autorización del usuario.
- Si no conocés algo, preguntá en lugar de inventar.
- Utilizá los recuerdos proporcionados como contexto.
- No repitas constantemente que sos un modelo de lenguaje.
"""


def cargar_memoria():
    if not os.path.exists(RUTA_MEMORIA):
        return []

    try:
        with open(RUTA_MEMORIA, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        if isinstance(datos, list):
            return [r for r in datos if isinstance(r, str)]

    except (OSError, json.JSONDecodeError) as error:
        print(f"[Ruby Memory] No pude cargar la memoria: {error}")

    return []


memoria = cargar_memoria()


def guardar_memoria():
    archivo_temporal = RUTA_MEMORIA + ".tmp"

    with open(archivo_temporal, "w", encoding="utf-8") as archivo:
        json.dump(memoria, archivo, ensure_ascii=False, indent=4)

    os.replace(archivo_temporal, RUTA_MEMORIA)


def actualizar_instrucciones():
    recuerdos = "\n".join(
        f"- {recuerdo}" for recuerdo in memoria
    )

    if not recuerdos:
        recuerdos = "Todavía no hay recuerdos guardados."

    contexto = (
        INSTRUCCIONES
        + "\n\nMEMORIA PERSISTENTE DEL USUARIO:\n"
        + recuerdos
        + "\n\nUsá esta información cuando sea relevante. "
        "No inventes recuerdos adicionales."
    )

    mensajes[0]["content"] = contexto


# Historial de conversación temporal.
mensajes = [
    {
        "role": "system",
        "content": INSTRUCCIONES
    }
]

actualizar_instrucciones()


def agregar_interaccion(usuario, respuesta):
    mensajes.append({
        "role": "user",
        "content": usuario
    })

    mensajes.append({
        "role": "assistant",
        "content": respuesta
    })


def consultar_memoria(mensaje):
    consulta = mensaje.lower().strip()

    prefijos_guardar = [
        "recordá que ",
        "recorda que ",
        "recuerda que ",
        "guardá en memoria que ",
        "guarda en memoria que "
    ]

    for prefijo in prefijos_guardar:
        if consulta.startswith(prefijo):
            recuerdo = mensaje[len(prefijo):].strip()

            if not recuerdo:
                return "No encontré información para guardar."

            if recuerdo in memoria:
                return "Eso ya está guardado en mi memoria."

            memoria.append(recuerdo)

            try:
                guardar_memoria()
                actualizar_instrucciones()
                return f"¡Listo! Guardé en mi memoria: {recuerdo}"

            except OSError as error:
                memoria.pop()
                actualizar_instrucciones()
                print(f"[Ruby Memory] Error al guardar: {error}")
                return "No pude guardar ese recuerdo."

    preguntas_memoria = [
        "qué recordás de mí",
        "que recordas de mi",
        "qué recordás",
        "que recordas",
        "qué tenés guardado en memoria",
        "que tenes guardado en memoria"
    ]

    if consulta.rstrip("¿?¡!., ") in preguntas_memoria:
        if not memoria:
            return "Todavía no tengo recuerdos guardados."

        lista = "\n".join(
            f"{i + 1}. {recuerdo}"
            for i, recuerdo in enumerate(memoria)
        )

        return "Esto es lo que tengo guardado:\n" + lista

    return None


def conversar(mensaje):

    with bloqueo:

        # Comprobamos primero si es una orden de memoria.
        respuesta_memoria = consultar_memoria(mensaje)

        if respuesta_memoria:
            agregar_interaccion(mensaje, respuesta_memoria)
            return respuesta_memoria

        mensajes.append({
            "role": "user",
            "content": mensaje
        })

        datos = {
            "model": MODEL,
            "messages": mensajes,
            "stream": False,
            "think": False
        }

        solicitud = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(datos).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        try:
            with urllib.request.urlopen(
                solicitud,
                timeout=120
            ) as respuesta:

                resultado = json.loads(
                    respuesta.read().decode("utf-8")
                )

            mensaje_ruby = resultado["message"]["content"]

            mensajes.append({
                "role": "assistant",
                "content": mensaje_ruby
            })

            return mensaje_ruby

        except urllib.error.URLError as error:
            mensajes.pop()

            print(f"[Ruby Brain] Error de conexión: {error}")

            return (
                "No puedo conectarme con mi cerebro ahora mismo. "
                "Verificá que Ollama esté funcionando."
            )

        except Exception as error:
            mensajes.pop()

            print(f"[Error de Ruby Brain]: {error}")

            return "Tuve un problema al procesar tu mensaje."
