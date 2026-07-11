# Traceability annuncio -> repo

| Voce annuncio | Cosa far vedere | File |
| --- | --- | --- |
| Gestione ciclo erogazione servizi UCC e VoIP | Workflow ordini e stati fino alla chiusura | `web/index.html`, `ucc_ops/workflow.py` |
| Presa in carico ordine | Dati ordine normalizzati da CRM | `data/sample_orders.json` |
| Verifica ordini | Validazione campi, rete, numerazioni e capacita | `ucc_ops/validators.py` |
| Controllo apparati | Inventory con disponibilita e reorder level | `data/equipment_inventory.json` |
| Pianificazione SLA | Piano con owner, scadenze e rischio | `ucc_ops/scheduler.py` |
| Sopralluoghi tecnici | Finestra field e runbook operativo | `web/app.js`, `docs/RUNBOOK_OPERATIVO.md` |
| Configurazione telefonia IP | Template PJSIP e checklist SBC | `ucc_ops/config_templates.py` |
| Attivazione e collaudo | Simulatore test voce | `ucc_ops/provisioning.py` |
| Monitoraggio richieste CRM | Dewa, Remedy, Simple come sorgenti operative | `data/sample_orders.json` |
| Collaborazione reparti | Owner per fase e escalation | `docs/RUNBOOK_OPERATIVO.md` |
| Architetture rete e telefonia IP | Topologia e note protocolli | `docs/ARCHITETTURA.md`, `web/assets/topology.svg` |
| Problem solving | Errori bloccanti, warning e next actions | `ucc_ops/validators.py`, `ucc_ops/provisioning.py` |
| Qualita | Test automatici e contratto dashboard | `tests/test_ucc_workflow.py`, `tests/test_web_contract.py`, `docs/QUALITY_CHECKS.md` |
