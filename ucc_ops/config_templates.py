from __future__ import annotations

from typing import Any


def trunk_name(order: dict[str, Any]) -> str:
    return order["id"].lower().replace("-", "_")


def generate_pjsip_config(order: dict[str, Any]) -> str:
    service = order["service"]
    network = order["network"]
    name = trunk_name(order)
    codecs = ",".join(codec.lower().replace(".", "") for codec in service["codec_policy"])

    return f"""\
; Generated lab config for {order['id']} - {order['customer']}
; Review SBC ACL, carrier credentials and emergency routing before production.

[trunk_{name}]
type=endpoint
transport=transport-udp
context=from-carrier
disallow=all
allow={codecs}
aors=trunk_{name}
outbound_auth=auth_{name}
direct_media=no
rtp_symmetric=yes
force_rport=yes
rewrite_contact=yes

[trunk_{name}]
type=aor
contact=sip:{network['sip_proxy']}
qualify_frequency=30
max_contacts=2

[auth_{name}]
type=auth
auth_type=userpass
username={order['id']}
password=CHANGE_ME_IN_VAULT

; Network intent
; WAN: {network['wan']}
; Voice VLAN: {network['voice_vlan']}
; QoS: {network['qos']}
; RTP: {network['rtp_range']}
; Public IP: {network['public_ip']}
; Channels: {service['channels']}
; Number range: {service['number_range']}
"""


def generate_sbc_checklist(order: dict[str, Any]) -> list[str]:
    network = order["network"]
    return [
        f"Permit SIP signaling from carrier proxy {network['sip_proxy']}",
        f"Open RTP UDP range {network['rtp_range']} between SBC and carrier",
        f"Mark voice traffic with {network['qos']}",
        "Enable OPTIONS keepalive and alert on 3 consecutive failures",
        "Confirm emergency call routing with customer address",
        "Record test evidence in CRM before technical closure",
    ]
