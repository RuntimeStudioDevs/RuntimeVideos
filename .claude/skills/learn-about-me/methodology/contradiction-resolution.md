# Resolución de contradicciones

## 1. Orden de autoridad (de mayor a menor)

1. `AGENTS.md`, reglas de rigor, seguridad corporativa y derechos. No las anula ninguna
   preferencia.
2. Instrucción explícita del usuario **en la conversación actual**.
3. Decisiones confirmadas del **proyecto** actual (sus archivos).
4. `RULE` y `CORRECTION` activas del perfil.
5. `CRITERION` y `SETTING` activos.
6. `PREFERENCE` y `TASTE` activos.
7. `HYPOTHESIS`: solo orientan.

Una instrucción del momento que contradice el perfil **se cumple en esa tarea**. Si no está
claro si el cambio es puntual o permanente, pregunta al cerrar la tarea: «¿Lo dejo como regla
nueva o fue solo para este proyecto?».

## 2. Casos

| Caso | Resolución |
| --- | --- |
| Instrucción explícita nueva contra una entrada antigua | La nueva sustituye a la antigua (`SUPERSEDED`), si el usuario la expresó como duradera |
| Dos entradas activas incompatibles | No pueden coexistir: la más reciente y explícita queda `ACTIVE`; la otra se sustituye. Si son de igual rango y no hay forma de decidir, se pregunta |
| Preferencia con excepción | Se registra la regla con su condición («9:16 salvo comerciales para TV»), no dos reglas opuestas |
| Hipótesis contra un contraejemplo | La hipótesis baja de confianza; con dos contraejemplos se retira |
| Preferencia del usuario contra la metodología de una skill | Se aplica dentro del margen de la skill. Si exige cambiar la skill, se propone el cambio y se espera autorización |
| Preferencia contra `AGENTS.md` o la seguridad | No se registra ni se aplica. Se explica por qué |
