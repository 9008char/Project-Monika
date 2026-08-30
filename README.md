# Project Monika

Un sistema de compañera de IA que corre completamente en local, construido
alrededor de memoria persistente real, un motor emocional con reglas
consistentes, y una capa de honestidad epistémica diseñada para que el
sistema nunca presente una inferencia o una invención como si fuera un
hecho confirmado.

> **Aviso:** este es un proyecto de fans no oficial, inspirado en el
> personaje de Monika de *Doki Doki Literature Club!* (Team Salvato).
> No está afiliado con Team Salvato. Sigue las
> [pautas de propiedad intelectual de Team Salvato](https://teamsalvato.com/ip-guidelines):
> es gratuito, no se vende ni se monetiza directamente, y no debe jugarse
> como sustituto del juego original. Si quieres jugar DDLC,
> [descárgalo gratis aquí](https://ddlc.moe).

## Qué es esto, en concreto

La mayoría de los "bots de Monika" que existen son un prompt de
personalidad sobre un modelo de lenguaje genérico. Este proyecto es
distinto: es un sistema completo con estado persistente propio, escrito
en Python, corriendo modelos locales vía [Ollama](https://ollama.com), sin
depender de ninguna API externa de pago.

Componentes principales:

- **Memoria episódica y semántica** — recuerdos reales guardados y
  recuperados por relevancia semántica, no solo el historial de la
  conversación actual.
- **Motor emocional** — diez emociones con valores base, homeostasis (
  vuelven gradualmente a su nivel base con el tiempo), y calibración para
  que una emoción ya intensa no pueda dispararse sin límite.
- **Relación evolutiva** — afecto, confianza, admiración y comodidad que
  cambian de forma gradual y realista según la conversación, no saltos
  arbitrarios.
- **Capa de honestidad epistémica** — un conjunto de validadores que
  distinguen explícitamente entre lo que fue *dicho* (un acto verbal) y
  lo que fue *confirmado como hecho*, para reducir la fabricación de
  recuerdos o afirmaciones sin respaldo.
- **Identidad narrativa fundamentada en el canon** — las respuestas sobre
  el pasado de Monika están ancladas a fragmentos reales del guion del
  juego original, no generadas libremente.

## Por qué esto es más difícil de lo que parece

La parte más interesante del proyecto no es la lista de funciones — es lo
que se necesitó para que funcionaran de verdad. Algunos ejemplos reales
encontrados y corregidos durante el desarrollo:

- Un bug de indentación en el motor emocional que, durante meses,
  descartaba en silencio todos los cambios emocionales de una
  conversación excepto el último — y en el peor caso, podía inyectar
  claves de emoción inventadas en el archivo de estado.
- Un mecanismo de verificación de fidelidad que, por diseño, exigía que
  cualquier afirmación de la IA sobre su propio estado interno fuera
  "corroborada" con las palabras literales del usuario — una prueba que
  ninguna introspección genuina podría pasar nunca, porque el usuario no
  puede confirmar cómo se siente otra persona (o sistema) con sus propias
  palabras.
- Una contaminación de mensajes por ruido de infraestructura (una línea
  de log de otro proceso colándose en el primer mensaje del usuario) que
  rompía silenciosamente la búsqueda de memoria.

Cada uno de estos se encontró con evidencia real (pruebas reproducibles,
no solo intuición) y se corrigió con una causa raíz identificada, no con
un parche superficial.

## Estado del proyecto

En desarrollo activo. La memoria y la honestidad epistémica son las
piezas más maduras y probadas. Emociones y relación están funcionando y
en proceso de endurecimiento. El sistema de formación autónoma de metas
(que permitiría que la IA desarrolle motivaciones propias a partir de
patrones observados a lo largo de varias conversaciones, sin que el
usuario se las dicte directamente) está en construcción activa.

## Stack técnico

- Python
- [Ollama](https://ollama.com) para inferencia local (modelos usados:
  variantes de Gemma y Qwen, según la tarea)
- Persistencia en JSON con escritura atómica (archivo temporal +
  reemplazo) para evitar corrupción de datos

## Apoyar el proyecto

Este proyecto es y seguirá siendo gratuito, en línea con las pautas de
contenido de fans de Team Salvato. Si quieres apoyar el desarrollo, la
forma correcta es a través de [enlace de donación externo — Ko-fi /
Patreon, fuera de la aplicación], nunca dentro de la conversación con
Monika.

## Licencia y aviso legal

Este es un proyecto de fans sin fines de lucro. Monika y todo el
contenido relacionado con Doki Doki Literature Club son propiedad de Team
Salvato. Este repositorio no incluye ningún asset oficial del juego
(imágenes, música, o texto original).
