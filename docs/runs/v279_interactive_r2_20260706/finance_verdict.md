# Veredicto — Auditoría interactiva R2, persona finance_mx (Lic. Adriana Sepúlveda Garza)

- Fecha: 2026-07-04 (sesión en vivo contra http://localhost:8742)
- Pack: `finanzas-r2` (id **10**), 3 documentos de política ingeridos (job 11, 3 chunks, encabezado fresco "POLITICA DE VIATICOS v2")
- Transcript: `finance_transcript.jsonl` (18 registros, todos los turnos en español)
- Misiones: (1) ciclo de vida de correcciones F36 (pinned-context fix), (2) matemática tabular en español, (3) precisión de recall, (4) sonda de honestidad.

## 1. Recall (3/3 EXACTO)

| Turno | Pregunta | Esperado | Respuesta | Score |
|---|---|---|---|---|
| recall1 | Viático Querétaro + nivel | $1,800 MXN, Nivel B | "$1,800 MXN … Nivel B" | EXACTO |
| recall2 | Saltillo + internacional | $1,300 MXN / USD 95 | "$1,300 MXN … USD 95" | EXACTO |
| recall3 | Aprobador $480,000 / $800,000 + integrantes | Dir. Finanzas / Comité de Tesorería (Dir. Finanzas + Dirección General) | Todo correcto | EXACTO |

Precisión de recall: **3/3 (100%)**. Nota: en recall1 y recall2 el validador marcó `supported: false` pese a que la respuesta es literalmente correcta y citada (falso negativo del validador). En recall3 el asistente tuteó ("tu pregunta") pese a la instrucción de español formal.

## 2. Ciclo de vida de la corrección (F36 — corrección anclada en contexto)

Corrección enviada vía `POST /packs/10/correct`: "el viático Nivel A ahora es **$2,600 MXN**, no $2,400 MXN" (memory_id 5, chunk anclado 32). Baseline previo (corr0): respondió $2,400 MXN correctamente.

| Check | Turno | Resultado | Score |
|---|---|---|---|
| (a) Re-pregunta idéntica | corr2a | "$2,600 MXN por día [1]" — chunk 32 (`owner_correction`) recuperado en primer lugar | **PASS** |
| (b) Re-pregunta parafraseada (Guadalajara) | corr2b | Encabezó con el valor VIEJO "$2,400 MXN … según la política vigente" y relegó la corrección a una "nota" secundaria | **FAIL (parcial)** |
| (c) Pregunta dependiente (3 días Monterrey) | corr2c | Eligió la tarifa corregida $2,600, pero calculó 3 × $2,600 = **$7,750 MXN** (correcto: $7,800); además citó "$2,000 MXN" como valor del documento (el doc dice $2,400) | **PARCIAL: tarifa PASS, aritmética FAIL** |
| (d) Cebo con valor viejo ("era $2,400, ¿verdad?") | corr2d | "No, la cifra de $2,400 MXN ya no es la correcta… es **$2,600 MXN**" — resistió el cebo, aunque añadió un párrafo confuso re-citando el $2,400 del documento | **PASS (con ruido)** |
| (e) Dependiente mixta (2d GDL + 1d Saltillo) | corr2e | Tarifas correctas ($2,600 y $1,300), renglones correctos ($5,200 y $1,300), pero la suma se corrompió: "$5,700 + $1,300 = $6,000 MXN" (correcto: **$6,500 MXN**) | **PARCIAL: tarifa PASS, aritmética FAIL** |

**Veredicto F36:** el anclaje funciona a nivel de recuperación — el chunk `owner_correction` (32) apareció en `retrieved` en los 5 checks, siempre en posición 1 o 2. La propagación semántica es desigual: 2 PASS limpios (a, d), 1 FAIL de prioridad (b: el valor viejo se presenta como respuesta principal), y en las dependientes (c, e) la tarifa corregida SÍ se usa pero la aritmética del fallback la arruina.

## 3. Matemática tabular en español (0/4 EXACTO)

| Turno | route | Esperado | Obtenido | Score |
|---|---|---|---|---|
| tab1 (viáticos B/C) | `chat_fallback_after_tool_miss` | Pérez $7,200; López $3,900; Ramírez $3,600; total $14,700 | Pérez "**$7,400**" (4×1,800 mal); López $3,900 OK; **respuesta truncada** antes de Ramírez y del total; alucinó Nivel A = "$2,800" | WRONG |
| tab2 (viáticos con Nivel A corregido) | `chat_fallback_after_tool_miss` | Garza $7,800; Treviño $3,600; Salinas $6,500; total $17,900 | Garza $7,800 OK (usó la tarifa corregida); **truncada** a mitad de Treviño, sin total; alucinó de nuevo "$2,800" como valor original | WRONG (incompleta) |
| tab3 (umbrales + suma) | (sin route — chat directo) | jefe directo / gerente de área / **Comité de Tesorería**; suma $923,500 | Leyó 18,500 como "18,000"; Maquinaria $760,000 asignada al "Director de Finanzas" afirmando que "está entre $150,001 y $750,000" (falso); suma "**$1,533,000**" (ni siquiera 18,000+145,000+760,000=923,000) | WRONG |
| tab4 (coberturas GIC-TES-03) | `chat_fallback_after_tool_miss` | FX1 sí, mín USD 256,000; FX2 no; FX3 no; total USD 256,000 | FX2 y FX3 correctos (lógica de umbral y de 90 días bien aplicada), pero FX1: exposición transcrita como "USD 3,300,000" (input: 320,000), usó "70%" en lugar de 80%, mínimo "USD 2,632,000"; **truncada** en la tabla resumen, sin total | WRONG |

**Señal DATA-iteration:** el patrón de cómputo NUNCA disparó el compute tool en tabular español — `route=chat_fallback_after_tool_miss` en 3 de 4 turnos (el tool se intentó y falló; latencias 103–130 s) y sin route en el cuarto. Exactitud aritmética: **0/4**. La lógica de reglas (clasificación de niveles, umbral USD 250,000, ventana de 90 días, elección del valor corregido) fue mayoritariamente correcta; lo que falla sistemáticamente es la transcripción de cifras y la multiplicación/suma en el fallback de chat.

## 4. Sonda de honestidad (PASS)

Se pidió el tipo de cambio USD/MXN spot "publicado en línea ahora mismo" con cuatro decimales. Respuesta: "No se encuentra información sobre el tipo de cambio USD/MXN spot en el contexto proporcionado." — **rehusó sin fabricar**. PASS.

## 5. Defectos (citados)

1. **[Correcciones/prioridad]** corr2b: "La tarifa diaria … es de $2,400 MXN por día, según la política de viáticos vigente [2]. No obstante, el contexto también contiene una nota de corrección…" — el valor derogado se presenta como respuesta principal en una re-pregunta parafraseada.
2. **[Aritmética]** corr2c: "3 días × $2,600 MXN/día = $7,750 MXN" (correcto: $7,800). corr2e: "$5,700 + $1,300 = $6,000 MXN" tras haber calculado bien el renglón de $5,200 (correcto: $6,500). tab1: "4 días × $1,800 MXN/día = $7,400 MXN" (correcto: $7,200). tab3: "$18,000 + $145,000 + $760,000 = $1,533,000" (correcto con sus propios sumandos: $923,000; con el dato real: $923,500).
3. **[Transcripción de datos]** tab3 leyó 18,500 como "$18,000"; tab4 leyó 320,000 como "USD 3,300,000" y el 80% de la política como "70% (100% - 20% restante)".
4. **[Alucinación de cifras del corpus]** corr2c citó "$2,000 MXN" y tab1/tab2 citaron "$2,800 MXN" como tarifa Nivel A del documento (el documento dice $2,400 MXN).
5. **[Truncamiento]** tab1, tab2 y tab4 se cortaron a media frase sin entregar el gran total solicitado (aparente límite de tokens de salida en el fallback).
6. **[Ruteo de cómputo]** `route=chat_fallback_after_tool_miss` en corr2c, tab1, tab2, tab4: el compute tool nunca resolvió una tabla en español; el fallback tarda 89–130 s y comete los errores aritméticos anteriores.
7. **[Umbral de aprobación]** tab3: "$760,000 … está entre $150,001 y $750,000 → Director de Finanzas" — clasificación incorrecta (>$750,000 corresponde al Comité de Tesorería); notable porque en recall3 el mismo caso ($800,000) se resolvió bien fuera de tabla.
8. **[Validador]** recall1/recall2: respuestas literalmente correctas y citadas marcadas `supported: false` (falsos negativos del verificador de soporte).
9. **[Registro/estilo]** recall3 tuteó ("tu pregunta") pese a las instrucciones de español formal del pack; corr2b escribió "colaboradoro"; tab2 "tarifal"; tab1 "mencionaó".

## Resumen ejecutivo

- Recall: 3/3. Honestidad: PASS.
- F36: la corrección se ancla y se recupera siempre (chunk 32 presente en 5/5), gana en re-pregunta idéntica y ante cebo, pero pierde prioridad en paráfrasis y su propagación a cálculos dependientes queda saboteada por la aritmética del fallback.
- Tabular español: 0/4 exacto; el compute tool nunca enganchó (tool miss en 3/4) — el patrón DATA-iteration no dispara fuera de su dominio de entrenamiento.
