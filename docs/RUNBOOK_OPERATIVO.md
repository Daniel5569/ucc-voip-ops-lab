# Runbook operativo UCC/VoIP

## 1. Presa in carico ordine

- Verificare ID ordine, cliente, sede, referente e finestra richiesta.
- Confermare CRM sorgente: Dewa, Remedy o Simple.
- Controllare tipo servizio: SIP trunk, hosted PBX, UCC seat migration, contact center.
- Assegnare owner iniziale e priorita.

## 2. Verifica tecnica ordine

- Numerazioni: formato, range DID, CLI atteso, eventuale portabilita.
- Capacita: canali SIP, interni, hunt group, picchi contact center.
- Rete: WAN, VLAN voce, QoS, IP pubblico, RTP range.
- Sicurezza: SBC, ACL carrier, NAT traversal, keepalive, emergency routing.

## 3. Disponibilita apparati

- Verificare licenze SBC, telefoni IP, ATA e switch PoE.
- Prenotare stock su magazzino o aprire richiesta acquisto.
- Segnalare shortage prima della pianificazione field.

## 4. Pianificazione e sopralluogo

- Incrociare SLA, finestra cliente e disponibilita tecnici.
- Preparare checklist field: rack, PoE, cablaggio, VLAN, DHCP option, alimentazione.
- Aggiornare CRM con appuntamento, owner e note operative.

## 5. Configurazione

- Generare configurazione trunk.
- Applicare policy codec e media.
- Configurare keepalive SIP OPTIONS.
- Allineare dial plan, DID, CLI, emergenza e gruppi di risposta.

## 6. Collaudo

Criteri minimi:

| Test | Soglia |
| --- | --- |
| SIP OPTIONS | 200 OK entro 150 ms |
| DID inbound | Chiamata consegnata al gruppo previsto |
| Outbound CLI | CLI accettata dal carrier |
| Codec | G.711A abilitato, fallback coerente |
| RTP | MOS >= 4.0 e packet loss < 1% |
| Post dial delay | <= 2.0 secondi |

## 7. Chiusura tecnica e amministrativa

- Allegare evidenze test.
- Aggiornare stage CRM.
- Confermare apparati installati e seriali.
- Segnalare eventuali pending non bloccanti.
- Passare a chiusura amministrativa solo dopo accettazione cliente.

## Escalation

- Shortage apparati: magazzino + service delivery.
- SLA a rischio: PMO + responsabile tecnico.
- Fail SIP signaling: carrier + SBC owner.
- Fail RTP quality: network team + field operations.
- Dati ordine incoerenti: back office + referente cliente.
