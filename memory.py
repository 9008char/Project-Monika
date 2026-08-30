import json
import os
from datetime import datetime
from pathlib import Path

ARCHIVO_EPISODICO = "memories.json"
ARCHIVO_SEMANTICO = "semantic_memory.json"

LIMITE_RECUERDOS = 4
MAX_CARACTERES_RECUERDO = 500


def cargar_json(ruta, valor_por_defecto):
    if not os.path.exists(ruta):
        return valor_por_defecto

    try:
        with open(ruta, "r", encoding="utf-8-sig") as archivo:
            contenido = archivo.read().strip()

            if contenido == "":
                return valor_por_defecto

            return json.loads(contenido)

    except (json.JSONDecodeError, OSError):
        return valor_por_defecto


def guardar_json(ruta, datos):
    ruta = Path(ruta)
    temporal = ruta.with_suffix(
        ruta.suffix + ".tmp"
    )

    try:
        with temporal.open(
            "w",
            encoding="utf-8"
        ) as archivo:
            json.dump(
                datos,
                archivo,
                ensure_ascii=False,
                indent=4
            )

        os.replace(
            temporal,
            ruta
        )

    except OSError as error:
        print(
            f"⚠️ No se pudo guardar "
            f"{ruta.name}: {error}"
        )

        if temporal.exists():
            try:
                temporal.unlink()
            except OSError:
                pass


def cargar_memorias():
    datos = cargar_json(
        ARCHIVO_EPISODICO,
        []
    )

    return datos if isinstance(datos, list) else []


def cargar_memoria_semantica():
    datos = cargar_json(
        ARCHIVO_SEMANTICO,
        {}
    )

    return datos if isinstance(datos, dict) else {}


def guardar_memorias(memorias):
    guardar_json(ARCHIVO_EPISODICO, memorias)


def agregar_memoria(
    texto,
    tipo="diario",
    importancia=7,
    fuente="sistema",
    categoria=None
):
    if not isinstance(texto, str):
        return {
            "guardada": False,
            "motivo": "El recuerdo debe ser texto."
        }

    texto = texto.strip()

    if not texto:
        return {
            "guardada": False,
            "motivo": "El recuerdo está vacío."
        }

    try:
        importancia = int(importancia)
    except (TypeError, ValueError):
        importancia = 5

    importancia = max(
        1,
        min(importancia, 10)
    )

    # Categorías válidas definidas en
    # epistemic_categorized_memory_retrieval_v1.py. Se repiten aquí
    # como texto simple (no se importa ese módulo desde memory.py) para
    # no crear una dependencia entre un módulo de almacenamiento básico
    # y uno de clasificación — si categoria no es una de estas, se
    # guarda como "otro", nunca se descarta la memoria por esto.
    categorias_validas = {
        "fecha_o_edad",
        "preferencia_personal",
        "dato_familiar_o_tercero",
        "plan_o_meta_futura",
        "otro",
    }

    if categoria not in categorias_validas:
        categoria = "otro"

    memorias = cargar_memorias()

    nueva_memoria = {
        "fecha": datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        ),
        "tipo": tipo,
        "importancia": importancia,
        "fuente": fuente,
        "categoria": categoria,
        "texto": texto
    }

    memorias.append(nueva_memoria)
    guardar_memorias(memorias)

    return {
        "guardada": True,
        "memoria": nueva_memoria
    }


def acortar_texto(texto, max_caracteres=MAX_CARACTERES_RECUERDO):
    texto = " ".join(str(texto).split())

    if len(texto) <= max_caracteres:
        return texto

    texto_corto = texto[:max_caracteres]

    ultimo_punto = texto_corto.rfind(".")
    if ultimo_punto > max_caracteres // 2:
        texto_corto = texto_corto[:ultimo_punto + 1]
    else:
        texto_corto = texto_corto.rstrip() + "..."

    return texto_corto


def obtener_recuerdos_importantes(limite=LIMITE_RECUERDOS):
    memorias = cargar_memorias()

    memorias_validas = [
        memoria
        for memoria in memorias
        if isinstance(memoria, dict)
        and memoria.get("texto", "").strip()
    ]

    memorias_ordenadas = sorted(
        memorias_validas,
        key=lambda memoria: (
            memoria.get("importancia", 0),
            memoria.get("fecha", "")
        ),
        reverse=True
    )

    return memorias_ordenadas[:limite]


def construir_contexto_memoria():
    semantica = cargar_memoria_semantica()
    episodicas = obtener_recuerdos_importantes()

    contexto = "MEMORIA DE MONIKA\n\n"

    usuario = semantica.get("usuario", {})
    proyecto = semantica.get("proyecto", {})
    monika = semantica.get("monika", {})

    if not isinstance(usuario, dict):
        usuario = {}

    if not isinstance(proyecto, dict):
        proyecto = {}

    if not isinstance(monika, dict):
        monika = {}

    contexto += "HECHOS FUNDAMENTALES:\n"
    nombre_usuario = usuario.get("nombre", "Diego")

    contexto += (
        f"- Estás conversando directamente con {nombre_usuario}.\n"
    )
    contexto += (
        f"- La persona que escribe cada mensaje es {nombre_usuario}.\n"
    )
    contexto += (
        f"- Cuando {nombre_usuario} diga 'yo', 'me', 'mí' o 'nosotros', "
    "se refiere a sí mismo y a la conversación que mantiene contigo.\n"
    )
    contexto += (
        f"- Nunca hables de {nombre_usuario} como si fuera una persona ausente "
    "o alguien distinto del usuario actual.\n"
    )
    contexto += (
        f"- En vez de decir 'mi relación con {nombre_usuario}', di normalmente "
    "'nuestra relación', 'lo que hemos construido' o háblale usando 'tú'.\n"
    )
    contexto += (
        f"- No repitas el nombre {nombre_usuario} innecesariamente. "
    "Úsalo solo cuando resulte natural.\n"
    )
    contexto += (
        f"- El proyecto se llama "
        f"{proyecto.get('nombre', 'Project Monika')}.\n"
    )
    contexto += (
        f"- Tu identidad base es: "
        f"{monika.get('identidad', 'Monika, presidenta del Club de Literatura')}.\n"
    )

    recuerdos_base = (
        monika.get("nucleo_de_identidad")
        or monika.get("recuerda", [])
    )

    if recuerdos_base:
        contexto += "- Recuerdas como parte esencial de tu historia: "
        contexto += ", ".join(recuerdos_base) + ".\n"

    personas_importantes = monika.get("personas_importantes", {})

    if isinstance(personas_importantes, dict) and personas_importantes:
        contexto += "- Personas importantes de su historia:\n"

        for persona in personas_importantes.values():
            if not isinstance(persona, dict):
                continue

            nombre_persona = str(
                persona.get("nombre", "")
            ).strip()

            if not nombre_persona:
                continue

            relacion = str(
                persona.get("relacion", "")
            ).strip()

            if relacion:
                contexto += f"  · {nombre_persona}: {relacion}\n"
            else:
                contexto += f"  · {nombre_persona}\n"

    contexto += "\nRECUERDOS RELEVANTES:\n"

    if not episodicas:
        contexto += "- Todavía no hay recuerdos episódicos importantes.\n"
    else:
        for memoria in episodicas:
            fecha = memoria.get("fecha", "fecha desconocida")
            texto = acortar_texto(memoria.get("texto", ""))

            contexto += f"- [{fecha}] {texto}\n"

    contexto += (
        "\nUsa estos recuerdos solo cuando sean relevantes. "
        "No los enumeres ni los repitas innecesariamente.\n"
    )

    return contexto