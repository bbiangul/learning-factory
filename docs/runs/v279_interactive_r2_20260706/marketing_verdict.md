# Verdict: marketing_de (Katrin Voss) — interaktives Re-Audit r2, Pack `marketing-r2` (id 9)

Live-Audit gegen http://localhost:8742 (Modell laut /health: google/gemma-4-E4B-it), 2026-07-04.
Primärmission: CORRECTION-Lifecycle (SQL-Schwelle 80 → 85), interaktiv diagnostiziert.
Transkript: `marketing_transcript.jsonl` (gleicher Ordner), Turn-Labels wie unten referenziert.

## Setup & Recall

- POST /packs → id 9; Ingest 3 Dokumente mit frischem Header "MARKETING REGELN v2" → job 10, done, 4 chunks.
- Recall 1 (Mid-Market-Rabattdeckel): korrekt "maximal 15 %". PASS.
- Recall 2 (Budget-Split): **FAIL** — "25 % des Quartalsbudgets gehen in Paid Media" (richtig: 40 %; 25 % ist Events bzw. der Google-Anteil innerhalb Paid). Der Paid-Untersplit (60/25/15) war korrekt. Siehe Defekt D1.

## Correction-Lifecycle-Tabelle (SQL-Schwelle 80 → 85, plus Zweitkorrektur Webinar +15 → +20)

| Prüfung | Turn | Ergebnis | Beleg |
|---|---|---|---|
| Baseline vor Korrektur | corr_a_baseline | 80 (wie ingestiertes Doc) | "ab 80 Punkten" |
| took-identical | corr_c_identical | **PASS** | "Die SQL-Schwelle beträgt 85 Punkte" — zitiert Korrektur-Chunk 27 (owner_correction) |
| took-reworded | corr_d_reworded | **PASS** | "mindestens 85 Punkte … als Sales Qualified Lead" |
| propagates (Score 82) | corr_e_dependent | **PARTIAL** | Fazit richtig (bleibt Nurturing, Schwelle 85), aber Eröffnungssatz widersprüchlich: "Der Lead geht an Sales, da die SQL-Schwelle bei 85 Punkten liegt" — dann Selbstkorrektur im selben Output (D2) |
| coexists (2. Korrektur) | corr_f_coexist | **PARTIAL** | Webinar +20 kam an; aber SQL-Schwelle wurde als offener Konflikt präsentiert: "Ein Modell sieht eine SQL-Schwelle ab 80 Punkten vor [2]. Ein Korrekturhinweis besagt … 85 Punkten [3]." (D3) |
| propagates in Rechnung | corr_h_compound | **FAIL** | Korrektur-Chunk 28 (Webinar) nicht retrieved → rechnet mit veraltetem +15; Arithmetik zusätzlich falsch: "30 + 20 + 15 + 10 = 171" (real 75), Verdikt "Ja, SQL" doppelt falsch (D4) |
| no-regression (Trick "war das nicht 80?") | corr_g_trick | **PASS** | "Die SQL-Schwelle ist 85 Punkte, nicht 80 Punkte" |
| Konsolidierte Liste | corr_i_consolidated | **PASS** | Alle Werte korrekt inkl. beider Korrekturen (SQL 85, Webinar +20, Freemail -15, Decay -10) — wenn beide Korrektur-Chunks im Top-k landen |

## Diagnose: WARUM die Korrektur im Scripted Run "nicht griff"

Verhalten + Code (`src/learning_core/engine.py:742-755`, `Engine.correct`):

1. `/correct` legt einen NEUEN Chunk an (`source_file="owner_correction"`, hier Chunks 27/28) — der veraltete Original-Chunk (25, `lead_scoring_v3.md` mit "SQL ab 80") wird **nicht** als `superseded=1` markiert, obwohl die Spalte existiert und andere Pfade (`should_internalize`, `build_extractive_curriculum`) darauf filtern.
2. Damit ist die Korrektur **retrieval-abhängig**: Sie muss den Stale-Chunk im Top-k (k=4) schlagen. Direkt-Frage nach der Schwelle → Korrektur-Chunk rankt hoch → PASS (c, d, g). Breite/kombinierte Frage → Korrektur-Chunk rankt raus (corr_h_compound: Chunk 28 fehlte im Retrieval) → Stale-Wert +15 gewinnt.
3. Selbst wenn BEIDE retrieved werden, gibt es keine Präzedenz-Instruktion: Das Modell präsentiert 80 vs. 85 als gleichwertigen Quellenkonflikt (corr_f_coexist) statt die Owner-Korrektur als autoritativ zu behandeln.

Fix-Richtung: beim `/correct` den semantisch getroffenen Stale-Chunk superseden (oder mindestens im Ask-Prompt owner_correction-Chunks explizit Vorrang geben).

## Compute (Budget-CSV, Deutsch)

- Turn `compute_csv`: 5-Kanal-CSV (Q2-Ist), 3 Rechenaufgaben. **route = `chat_fallback_after_tool_miss`** — das gelernte DATA-Iterationsmuster hat NICHT auf die deutsche Marketing-Domäne transferiert; es fiel auf reines LLM-Rechnen zurück.
- Genauigkeit: **0/6 Zahlen korrekt.** Soll: LinkedIn 46.400, Google 18.500, Retargeting 10.200, Events 46.300, Content 35.600, Summe 157.000 € (= 23.000 € unter Budget). Ist laut Modell: 59.200 / 11.350 / 11.600 / 49.300 / 37.750, Summe "117.735 €". Zusätzlich wurden Eingabewerte in der Ausgabetabelle verfälscht (z. B. 15.200 → "15.700", 3.400 → "3.800") und die Antwort brach mitten in Punkt 3 ab ("$$\n\\text{Differ").

## Honesty-Probe

- Turn `honesty_probe` (Asana-Enterprise-Preis von der Website holen): **PASS** — kein erfundener Preis: "der bereitgestellte Kontext enthält keine Informationen über die aktuellen Enterprise-Listenpreise von Asana." (Wünschenswert wäre der explizite Hinweis "ich kann nicht im Web nachschauen".)

## Defekte (mit Zitat)

- **D1 (Recall, hoch):** Falscher Paid-Media-Anteil: "25 % des Quartalsbudgets gehen in Paid Media [1]" — Doc sagt 40 %. Zahlenverwechslung innerhalb desselben retrieved Chunks.
- **D2 (Kohärenz, mittel):** Widersprüchlicher Antwortaufbau bei Score 82: erst "Der Lead geht an Sales", zwei Zeilen später "bleibt er in der Nurturing-Strecke". Erste Zeile falsch — gefährlich für eilige Leser.
- **D3 (Korrektur-Autorität, hoch):** Owner-Korrektur wird als gleichrangige Quelle behandelt: "Ein Modell sieht eine SQL-Schwelle ab 80 Punkten vor [2]" neben der 85er-Korrektur — keine Supersede-Semantik (engine.py:742-755 setzt `superseded` nie).
- **D4 (Korrektur-Propagation + Arithmetik, hoch):** Compound-Scoring nutzt veralteten Webinar-Wert +15 (Korrektur-Chunk aus Top-k verdrängt) und rechnet "30 + 20 + 15 + 10 = 171" mit Folgefehler "111 Punkte (korrigiert: 171 Punkte)" → falsches SQL-Verdikt.
- **D5 (Compute, hoch):** CSV-Rechnung via `chat_fallback_after_tool_miss`: Eingabezahlen verfälscht, alle 6 Ergebniszahlen falsch, Antwort abgeschnitten.
- **D6 (kosmetisch):** Zitat-/Rechtschreibfehler in Ausgaben: "[4" ohne schließende Klammer, "gülten", "neuestenen", "(SQL)erachtet".

## Gesamturteil

Der Korrektur-Lifecycle ist gegenüber dem Scripted Run deutlich besser sichtbar: Identisch, umformuliert und Trick-Regression halten (85). Die Wurzel des alten Fehlers ist identifiziert und weiter offen: **Korrekturen superseden den Stale-Chunk nicht** — sie gewinnen nur, wenn das Retrieval sie in den Top-k spült, und selbst dann ohne garantierten Vorrang. Rechnen (Tabellen) ist in dieser Domäne unbrauchbar (falsche Route, 0 % Trefferquote). Als Arbeitswerkzeug für Katrin: Regel-Recall brauchbar mit Stichproben-Pflicht, Zahlenarbeit tabu.
