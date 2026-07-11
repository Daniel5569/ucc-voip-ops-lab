# Quality checks

Questa repo e stata rafforzata per reggere una revisione tecnica, non solo una demo visiva.

## Controlli automatici

```bash
python -m unittest discover -s tests
```

Copertura funzionale:

- validazione ordine UCC/VoIP pronto;
- blocco su shortage apparati;
- gestione di input numerici non validi senza crash;
- blocco attivazione quando manca un campo tecnico;
- generazione config PJSIP coerente con dati rete;
- simulazione collaudo SIP/RTP;
- piano SLA con stage attivo;
- export JSON da CLI con creazione automatica cartella;
- contratto statico della dashboard.

## Controlli browser eseguiti

- Desktop `1440x1000`: dashboard, KPI, workflow, dettaglio ordine e task ledger.
- Mobile `390x900`: layout a colonna, filtro mobile dedicato, nav compatta, nessun contenuto principale tagliato.

## Problemi corretti durante hardening

- Output `reports/activation.generated.json` poteva fallire se la cartella non esisteva.
- `run_activation` poteva tentare la config anche con ordine non valido.
- La dashboard non aveva empty state per ricerca/filtro senza risultati.
- Il pulsante di avanzamento workflow non aggiornava console e ownership in modo coerente.
- Il filtro `Collaudo` era stato nascosto su mobile invece di avere un controllo dedicato.
- La nav mobile tagliava testo sul bordo destro.
- Mancava escaping HTML difensivo nel rendering dinamico.
- Mancavano test sul contratto della UI.
