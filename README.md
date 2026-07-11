# UCC VoIP Ops Lab

Repo portfolio per dimostrare competenze da **Specialista Unified Communication & Collaboration (UCC) e VoIP**: gestione end-to-end dell'ordine, verifica apparati, SLA, sopralluoghi, configurazione SIP/PBX/SBC, collaudo e chiusura tecnica.

Questa demo usa dati sintetici e non contiene credenziali o informazioni reali di clienti.

## Cosa mostra

- Dashboard operativa apribile da browser: ordini, SLA, apparati, sopralluoghi e collaudo.
- Motore Python per validare ordini UCC/VoIP prima dell'attivazione.
- Generatore di configurazione PJSIP da dati ordine e rete.
- Simulatore di provisioning e test chiamate: SIP OPTIONS, DID inbound, CLI outbound, codec, RTP quality, post dial delay.
- Test automatici su workflow, validazione, CLI output e contratto della dashboard.
- Runbook e documentazione per spiegare decisioni tecniche, workflow CRM e criteri di qualita.

## Demo rapida

Apri la dashboard:

```text
web/index.html
```

Esegui i controlli da terminale:

```bash
python -m unittest discover -s tests
python scripts/validate_order.py ORD-2026-0142
python scripts/build_sla_plan.py ORD-2026-0142
python scripts/generate_sip_config.py ORD-2026-0142
python scripts/run_activation_demo.py ORD-2026-0142 --json reports/activation.generated.json
```

Su Windows, se `python` apre il launcher Microsoft Store, usa `py -3` oppure il percorso del tuo Python installato.

## Come vendere questa repo in colloquio

Questa non e una semplice app grafica. E un piccolo laboratorio operativo che simula il lavoro reale richiesto:

1. Prende in carico una commessa da CRM.
2. Controlla dati ordine, numerazioni, VLAN, QoS, RTP e disponibilita apparati.
3. Pianifica le attivita in base a SLA e finestra di sopralluogo.
4. Produce configurazione tecnica ripetibile.
5. Esegue collaudo simulato con criteri misurabili.
6. Prepara l'evidenza per chiusura tecnica e amministrativa.

## Mappa requisiti

| Requisito annuncio | Evidenza nella repo |
| --- | --- |
| Gestione ciclo ordine-attivazione-chiusura | `web/index.html`, `ucc_ops/workflow.py`, `docs/RUNBOOK_OPERATIVO.md` |
| Verifica ordine e apparati | `ucc_ops/validators.py`, `data/equipment_inventory.json` |
| Pianificazione, coordinamento e SLA | `ucc_ops/scheduler.py`, `scripts/build_sla_plan.py` |
| Sopralluoghi tecnici | Dashboard e `docs/RUNBOOK_OPERATIVO.md` |
| Configurazione e collaudo VoIP | `ucc_ops/config_templates.py`, `ucc_ops/provisioning.py` |
| CRM e workflow operativi | Campi Dewa, Remedy, Simple in `data/sample_orders.json` e dashboard |
| Architetture rete e telefonia IP | `docs/ARCHITETTURA.md`, `web/assets/topology.svg` |
| Problem solving e orientamento cliente | Validazioni bloccanti, warning SLA, checklist e next actions |
| Qualita e test | `tests/test_ucc_workflow.py`, `tests/test_web_contract.py`, `.github/workflows/ci.yml` |

## Struttura

```text
ucc-voip-ops-lab/
  data/                  Dati campione per ordini, SLA e magazzino
  docs/                  Architettura, runbook, script demo e traceability
  scripts/               Comandi CLI per validazione, config, SLA e activation demo
  tests/                 Test unitari del workflow
  ucc_ops/               Moduli Python riusabili
  web/                   Dashboard statica apribile in browser
```

## Note tecniche

- Nessuna dipendenza esterna obbligatoria: Python standard library + HTML/CSS/JS.
- La configurazione generata e volutamente "lab safe": password placeholder e commenti di controllo prima della produzione.
- Il modello CRM e astratto: i sistemi Dewa, Remedy e Simple sono rappresentati come sorgenti operative, senza API reali.
- Gli artifact generati finiscono in `reports/` e sono ignorati da Git quando hanno suffisso `.generated.json`.
- La dashboard e statica per essere apribile subito, ma il dominio applicativo e separato nei moduli Python testabili.

## Qualita

La suite copre:

- validazione ordini pronti e ordini bloccati;
- input numerici malformati;
- mancata generazione config su ordine invalido;
- piano SLA e owner per fase;
- generazione PJSIP;
- simulazione collaudo;
- creazione report JSON via CLI;
- contratto dashboard: asset, ID ordini, empty state, mobile filter e handler unici.
