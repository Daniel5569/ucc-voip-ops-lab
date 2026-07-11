# Note colloquio

## Elevator pitch

"Ho preparato una repo che riproduce un piccolo flusso di delivery UCC/VoIP. La parte visibile e una dashboard operativa; sotto ci sono validazioni tecniche, generazione config, pianificazione SLA e collaudo. L'ho costruita per mostrare che so gestire sia il coordinamento operativo sia i dettagli di rete e telefonia IP."

## Punti forti da sottolineare

- Capisco il ciclo completo: ordine, apparati, sopralluogo, provisioning, test e chiusura.
- Non mi limito a configurare: controllo prerequisiti e rischio SLA prima dell'attivazione.
- Uso dati strutturati e funzioni testabili, quindi il processo e ripetibile.
- Conosco i concetti chiave VoIP: SIP, RTP, DID, CLI, SBC, QoS, VLAN, codec.
- Ho previsto integrazione CRM senza legare la logica tecnica a un singolo strumento.

## Risposte pronte

**Hai esperienza con Dewa, Remedy o Simple?**

"Li ho modellati come sistemi sorgente del workflow. Se in azienda sono disponibili API o export, posso collegare adapter dedicati mantenendo invariata la logica di validazione e delivery."

**Come gestisci un'attivazione a rischio SLA?**

"Prima separo blocchi tecnici da blocchi organizzativi. Poi evidenzio owner, prossima azione e scadenza. Nella demo questo e rappresentato da warning SLA, owner per fase e runbook di escalation."

**Cosa controlli prima del collaudo?**

"Numerazioni, trunk capacity, VLAN voce, QoS EF 46, RTP range, raggiungibilita carrier, policy codec, DID inbound, CLI outbound e prova qualita media."

## Estensioni future credibili

- Adapter API verso CRM reali.
- Import/export CSV per ordini e inventory.
- Integrazione calendario per sopralluoghi.
- Dashboard NOC con metriche SIP OPTIONS e packet loss.
- Generazione report PDF di collaudo per il cliente.
