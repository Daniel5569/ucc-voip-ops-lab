# Script demo per colloquio

Durata consigliata: 6-8 minuti.

## 1. Apertura

"Ho costruito una repo che simula il ciclo operativo UCC/VoIP richiesto: ordine da CRM, verifica tecnica, apparati, SLA, sopralluogo, configurazione, collaudo e chiusura."

Apri:

```text
web/index.html
```

Mostra dashboard, filtri e dettaglio ordine.

## 2. Workflow e SLA

Mostra un ordine in `Collaudo`, uno in `Pianificazione` e uno in `Verifica ordine`.

Frase utile:

"Ho modellato il lavoro non solo come configurazione tecnica, ma come delivery end-to-end: ogni stato ha un owner e una prossima azione."

Comando:

```bash
python scripts/build_sla_plan.py ORD-2026-0142
```

## 3. Verifica ordine e apparati

Comando:

```bash
python scripts/validate_order.py ORD-2026-0142
```

Frase utile:

"Prima di pianificare field o attivazione, controllo stock, VLAN, QoS, RTP range, numerazioni e capacita del trunk."

## 4. Configurazione SIP

Comando:

```bash
python scripts/generate_sip_config.py ORD-2026-0142
```

Frase utile:

"La configurazione e generata dai dati ordine, ma resta safe: niente password reali, solo placeholder da vault e commenti sui controlli pre-produzione."

## 5. Collaudo

Comando:

```bash
python scripts/run_activation_demo.py ORD-2026-0142
```

Mostra anche il pulsante `Esegui test` nella dashboard.

Frase utile:

"Il collaudo non e un semplice 'funziona': raccolgo prove su SIP OPTIONS, DID, CLI, codec, RTP quality e post dial delay."

## 6. Chiusura

Chiudi con:

"Questa repo dimostra che so ragionare su CRM, delivery, rete, VoIP e qualita del servizio. So coordinare il flusso operativo e allo stesso tempo parlare la lingua tecnica di SBC, SIP, RTP, VLAN e QoS."
