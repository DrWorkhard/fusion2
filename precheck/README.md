# Vorabtest

Frage: Wie viel eines zufälligen Spulenfehlers lässt sich nach dem Zusammenbau mit kleinen Stromänderungen beheben?

Grundlage ist die QA-Plasmaform von Landreman und Paul (2021) mit 16 selbst optimierten Spulen und 96 Korrekturspulen.
Es gibt kein Plasma im Modell, und Alphaverluste sind nicht berechnet. Längen sind in Einheiten des Ringradius angegeben.

## Ausführen

    python -m venv .venv && .venv/bin/pip install -r requirements.txt   # im Hauptordner
    cd precheck

Alle Skripte werden aus `precheck/` gestartet.

| Skript | Zweck |
| --- | --- |
| `make_coils.py` | Hauptspulen optimieren, Ergebnis in `coils.json` und `var_*.json` |
| `common.py`, `closed_loop.py` | Feldberechnung, Fehlermodell, Messen und Korrigieren |
| `stages.py 0.003 0.25 0 2` | Vermessen und übliche Korrektur (Logs `s_*`) |
| `target.py jac 0 4` | Wirkung der 112 Ströme, Teil 0 von 4 (`jac_*.npz`, zusammen etwa 30 Minuten) |
| `target.py run 0.003 0.25 0 2` | Gezielte Korrektur (Logs `t_*`) |
| `holdout.py 0.003 0.25 0 2` | Prüfung auf nicht angepassten Flächen (Logs `h_*`, `corr_*.npz`) |
| `islands.py`, `poincare.py`, `plot_poincare.py` | Feldlinienbilder |
| `powerbalance.py` | Einfache Leistungsbilanz für die Startwerte des Reaktors |

Argumente: Fehler je Raumrichtung, Korrelationslänge, erster Zufallsbau, Anzahl.

## Ergebnis (0,3 % Fehler, Korrelationslänge 0,25, Median aus 8 Bauten)

| Zustand | Symmetriefehler, grobe Muster |
| --- | --- |
| Wie zusammengebaut | 0,238 % |
| Vermessen und ausgerichtet | 0,136 % |
| Dazu übliche Korrektur, nur Ströme | 0,104 % |
| Dazu gezielte Korrektur | 0,033 % |
| Perfekte Spulen | 0,016 % |

Mit der feinen Welligkeit der Einzelspulen sinkt der Fehler nach dem Vermessen nur von 0,18 % auf 0,11 %, perfekte Spulen haben ebenfalls 0,11 %.

## Unabhängige Gegenprobe

`independent_check/` enthält Skripte und Logs einer getrennten Nachrechnung. `bz.py` bestimmt den Symmetriefehler mit
`BoozerSurface` aus simsopt, `fair*.py` vergleichen verschiedene Korrekturziele unter gleichen Stromgrenzen.
Start aus `precheck/` mit `PYTHONPATH=. python independent_check/bz.py aim 0`.

## Herkunft der Daten

`data/` stammt aus den Testdateien von simsopt (MIT-Lizenz, siehe `data/LICENSE.simsopt`).
