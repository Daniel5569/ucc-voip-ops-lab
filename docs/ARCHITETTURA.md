# Architettura

## Obiettivo

Il progetto simula una piattaforma leggera di service delivery UCC/VoIP. Il punto non e sostituire un CRM o un NOC reale, ma dimostrare metodo: dati ordine puliti, controlli tecnici, pianificazione, configurazione e collaudo con evidenze.

## Componenti

| Area | File | Responsabilita |
| --- | --- | --- |
| Dashboard | `web/` | Vista operativa per ordini, SLA, apparati e collaudo |
| Dati | `data/` | Ordini, inventario e regole SLA in formato leggibile |
| Workflow | `ucc_ops/workflow.py` | Stati della commessa e mapping verso owner operativi |
| Validazione | `ucc_ops/validators.py` | Controlli su apparati, numerazioni, VLAN, QoS e RTP |
| SLA | `ucc_ops/scheduler.py` | Piano attivazione e rischio su scadenze |
| Config | `ucc_ops/config_templates.py` | Generazione template PJSIP e checklist SBC |
| Collaudo | `ucc_ops/provisioning.py` | Test simulati su SIP, DID, CLI, codec e qualita RTP |

## Flusso end-to-end

```mermaid
flowchart LR
  A["Ordine CRM"] --> B["Verifica dati"]
  B --> C["Disponibilita apparati"]
  C --> D["Pianificazione SLA"]
  D --> E["Sopralluogo"]
  E --> F["Configurazione SBC/PBX"]
  F --> G["Collaudo"]
  G --> H["Chiusura tecnica"]
  H --> I["Chiusura amministrativa"]
```

## Dominio UCC e VoIP coperto

- SIP trunking: endpoint, AOR, auth, OPTIONS keepalive, DID inbound e CLI outbound.
- Media plane: RTP range, MOS, packet loss, post dial delay.
- Network readiness: VLAN voce, QoS DSCP EF 46, WAN business, public IP.
- Edge voice security: SBC, ACL carrier, NAT traversal, direct media off, force rport.
- UCC operations: interni, hunt group, IVR/CDR come punti di estensione.
- Delivery: owner per fase, SLA risk, prenotazione apparati, evidenza collaudo.

## CRM adapter pattern

La repo non chiama API reali di Dewa, Remedy o Simple. Li tratta come sistemi sorgente e normalizza gli ordini in uno schema comune. In produzione aggiungerei adapter separati:

```text
Dewa/Remedy/Simple -> adapter -> Order DTO -> validation -> workflow -> activation evidence
```

Questo evita logica duplicata e permette di mantenere le regole tecniche indipendenti dal CRM.

## Scelte di sicurezza

- Nessuna password reale nei template.
- Configurazioni generate con placeholder `CHANGE_ME_IN_VAULT`.
- Commenti espliciti su ACL, credenziali carrier ed emergency routing.
- Dati clienti sintetici.
- Test automatici per impedire regressioni su validazione e provisioning.
