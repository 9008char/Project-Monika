import json
import os
from pathlib import Path

ARCHIVO_EMOCIONES = Path("emotions.json")

EMOCIONES_VALIDAS = {
    "alegria",
    "curiosidad",
    "nostalgia",
    "esperanza",
    "tranquilidad",
    "empatia",
    "enojo",
    "tristeza",
    "temor",
    "frustracion"
}

EMOCIONES_BASE = {
    "alegria": 55,
    "curiosidad": 60,
    "nostalgia": 45,
    "esperanza": 55,
    "tranquilidad": 50,
    "empatia": 60,
    "enojo": 15,
    "tristeza": 20,
    "temor": 15,
    "frustracion": 20
}

PASO_HOMEOSTATICO = 1
UMBRAL_EMOCION_INTENSA = 80

def cargar_emociones():
    if not ARCHIVO_EMOCIONES.exists():
        return {"emociones": {}}

    try:
        with ARCHIVO_EMOCIONES.open(
            "r",
            encoding="utf-8-sig"
        ) as archivo:
            contenido = archivo.read().strip()

        if not contenido:
            return {"emociones": {}}

        datos = json.loads(contenido)

        if not isinstance(datos, dict):
            return {"emociones": {}}

        if not isinstance(
            datos.get("emociones"),
            dict
        ):
            datos["emociones"] = {}

        return datos

    except (json.JSONDecodeError, OSError):
        return {"emociones": {}}


def guardar_emociones(datos):
    emociones = datos.get(
        "emociones",
        {}
    )

    if not isinstance(emociones, dict):
        emociones = {}

    emociones_limpias = {}

    for nombre in EMOCIONES_VALIDAS:
        valor_base = EMOCIONES_BASE.get(
            nombre,
            50
        )

        valor = emociones.get(
            nombre,
            valor_base
        )

        try:
            valor = int(valor)
        except (TypeError, ValueError):
            valor = valor_base

        emociones_limpias[nombre] = limitar_valor(
            valor
        )

    datos_limpios = {
        "emociones": emociones_limpias
    }

    temporal = ARCHIVO_EMOCIONES.with_suffix(
        ARCHIVO_EMOCIONES.suffix + ".tmp"
    )

    try:
        with temporal.open(
            "w",
            encoding="utf-8"
        ) as archivo:
            json.dump(
                datos_limpios,
                archivo,
                ensure_ascii=False,
                indent=4
            )

        os.replace(
            temporal,
            ARCHIVO_EMOCIONES
        )

    except OSError as error:
        print(
            f"⚠️ No se pudieron guardar "
            f"las emociones: {error}"
        )

        if temporal.exists():
            try:
                temporal.unlink()
            except OSError:
                pass


def limitar_valor(valor, minimo=0, maximo=100):
    return max(minimo, min(maximo, valor))

def calibrar_cambio_emocional(
    valor_actual,
    cambio
):
    valor_actual = limitar_valor(
        valor_actual
    )

    cambio = limitar_valor(
        cambio,
        -2,
        2
    )

    if cambio <= 0:
        return cambio

    if valor_actual >= 95:
        return 0

    if valor_actual >= UMBRAL_EMOCION_INTENSA:
        return min(cambio, 1)

    return cambio

def aplicar_homeostasis_emocional(datos):
    emociones = datos.get("emociones", {})

    if not isinstance(emociones, dict):
        emociones = {}

    for nombre, valor_base in EMOCIONES_BASE.items():
        valor_actual = emociones.get(
            nombre,
            valor_base
        )

        try:
            valor_actual = int(valor_actual)
        except (TypeError, ValueError):
            valor_actual = valor_base

        if valor_actual > valor_base:
            valor_actual = max(
                valor_base,
                valor_actual - PASO_HOMEOSTATICO
            )

        elif valor_actual < valor_base:
            valor_actual = min(
                valor_base,
                valor_actual + PASO_HOMEOSTATICO
            )

        emociones[nombre] = limitar_valor(
            valor_actual
        )

    datos["emociones"] = emociones
    return datos

def actualizar_emocion(nombre, cambio):
    if not isinstance(nombre, str):
        return

    nombre = nombre.strip().lower()

    if nombre not in EMOCIONES_VALIDAS:
        return

    try:
        cambio = int(cambio)
    except (TypeError, ValueError):
        return

    datos = aplicar_homeostasis_emocional(
        cargar_emociones()
    )

    valor_base = EMOCIONES_BASE.get(
        nombre,
        50
    )

    valor_actual = datos["emociones"].get(
        nombre,
        valor_base
    )

    try:
        valor_actual = int(valor_actual)
    except (TypeError, ValueError):
        valor_actual = valor_base

    cambio_calibrado = calibrar_cambio_emocional(
        valor_actual,
        cambio
    )

    datos["emociones"][nombre] = limitar_valor(
        valor_actual + cambio_calibrado
    )

    guardar_emociones(datos)

def aplicar_cambios_emocionales(analisis):
    """
    Aplica cada cambio de emoción mencionado en el análisis del
    modelo, uno por uno.

    Corregido: antes, el bloque que calculaba y aplicaba el cambio
    vivía fuera del ciclo (mal indentado), así que solo se aplicaba
    UNA vez al final, usando las variables que hubiera dejado la
    ÚLTIMA línea procesada — descartando en silencio todas las demás
    emociones mencionadas, y en el peor caso, si la última línea no
    era una emoción válida, creaba una clave de emoción inventada en
    emotions.json usando el nombre inválido junto con el cambio
    numérico de una línea anterior distinta. Confirmado en la
    práctica con un caso de tres emociones: solo se guardó la
    última, y con una entrada final inválida se llegó a crear una
    clave como "esto no es una emocion valida" con un valor numérico.
    """
    if not analisis or not isinstance(analisis, str):
        return

    datos = aplicar_homeostasis_emocional(
        cargar_emociones()
    )
    lineas = analisis.splitlines()

    hubo_cambios = False

    for linea in lineas:
        if ":" not in linea:
            continue

        nombre, valor = linea.split(":", 1)

        nombre = nombre.strip().lower()
        valor = valor.strip()

        equivalencias = {
            "alegría": "alegria",
            "empatía": "empatia"
        }

        nombre = equivalencias.get(nombre, nombre)

        if nombre not in EMOCIONES_VALIDAS:
            continue

        try:
            cambio = int(valor.replace("+", ""))
            cambio = limitar_valor(cambio, -2, 2)
        except ValueError:
            continue

        valor_base = EMOCIONES_BASE.get(
            nombre,
            50
        )

        valor_actual = datos["emociones"].get(
            nombre,
            valor_base
        )

        try:
            valor_actual = int(valor_actual)
        except (TypeError, ValueError):
            valor_actual = valor_base

        cambio_calibrado = calibrar_cambio_emocional(
            valor_actual,
            cambio
        )

        datos["emociones"][nombre] = limitar_valor(
            valor_actual + cambio_calibrado
        )

        hubo_cambios = True

    if hubo_cambios:
        guardar_emociones(datos)

def describir_emocion(valor):
    try:
        valor = int(valor)
    except (TypeError, ValueError):
        return "indefinida"

    if valor >= 85:
        return "muy presente"

    if valor >= 65:
        return "presente"

    if valor >= 40:
        return "moderada"

    if valor >= 20:
        return "leve"

    return "muy leve"

def construir_contexto_emocional():
    datos = cargar_emociones()
    emociones = datos.get("emociones", {})

    contexto = "ESTADO EMOCIONAL DE MONIKA\n\n"
    contexto += "Emociones actuales:\n"

    if not emociones:
        contexto += "- Estado emocional todavía no definido.\n"
    else:
    
        for nombre in sorted(EMOCIONES_VALIDAS):
            if nombre not in emociones:
                continue

            nivel = describir_emocion(
                emociones.get(nombre, 50)
            )

            contexto += (
                f"- {nombre}: {nivel}.\n"
            )

    contexto += "\nINSTRUCCIÓN:\n"
    contexto += (
        "\nDeja que este estado emocional influya "
        "sutilmente en el tono. "
        "No lo describas como un informe ni enumeres "
        "tus emociones salvo que Diego pregunte directamente "
        "cómo te sientes.\n"
    )

    return contexto
