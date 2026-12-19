# Architecture

How the avmax personal VPN is put together, and why. For step-by-step setup see [user-manual.md](user-manual.md);
for measurements behind the decisions see [tests/RESULTS.md](tests/RESULTS.md).

## Goal

A VPN for a Moscow household that survives Roskomnadzor's DPI (TSPU), sends only **foreign** traffic abroad, and keeps
**Russian** services on a Russian address. At home the router does the work for devices assigned to `xkeen`; away from home the Mac and the
iPhone use an app that switches itself on. A Moscow exit is planned for travelling abroad.

## Picture

```
 HOME (Moscow, MGTS)                                  EXIT SERVER (foreign VPS)
 ┌───────────────────────────────┐   VLESS+Reality   ┌────────────────────────────────────────┐
 │ Keenetic Giga KN-1012         │──────────────────►│ Xray 26.7.28                            │──► foreign internet
 │ XKeen (Xray), policy `xkeen`  │                   │  Reality + Vision  (443, or 8443 on a   │    ChatGPT, Claude, YouTube,
 │ vpn-mode on|off|server NAME   │                   │  shared host)                           │    Google, Netflix …
 └───────────────────────────────┘                   │ Caddy: real website + subscriptions     │
   policy-assigned devices: no apps                  │ AmneziaWG (UDP fallback)                │
                                                     │ awg link to Moscow (planned) ───┐       │
 AWAY (cellular / other Wi-Fi)                       └─────────────────────────────────┼───────┘
 ┌───────────────────────────────┐   VLESS+Reality          ▲                           ▼
 │ MacBook, iPhone: Shadowrocket │──────────────────────────┘         ┌──────────────────────────────┐
 │ On Demand: off on home Wi-Fi  │                                    │ Moscow VPS (planned)         │──► Russian internet
 └───────────────────────────────┘                                    │ AmneziaWG + NAT, RU address  │    when you are abroad
 Russian destinations always leave directly from wherever the device is └──────────────────────────────┘
```

**Deployment layout (updated 2026-12-19):** the Moscow node and native router AmneziaWG fallback are not commissioned.
For dated health checks and the Almaty subscription outage, see [README status](README.md#status-2026-12-19).

| Exit | Where | Role |
|---|---|---|
| `hostung-de` 213.209.135.1 | Hostung; measured outbound .6 geolocated Sweden on Dec 19 | selected router exit; dedicated (`site.yml`), Reality on 443 + XHTTP + AmneziaWG. Old .6 and cover-domain DNS are retained during migration |
| `timeweb-almaty` 92.118.115.34 | Timeweb, Almaty | shared host, Xray on 8443; configured subscription origin. Dec 19: SSH/HTTPS unreachable; not a verified working backup |
| `xorek-de` 64.188.119.205 | Xorek; Nov 25 tunnel test geolocated Germany | shared host, Xray on 8443; service active via Hostung on Dec 19. Last direct home tunnel test failed |

## Modes

| Where | State | Russian destinations | Foreign destinations | How it switches |
|---|---|---|---|---|
| Home Wi-Fi, `xkeen` devices | `my-vpn on` | direct | exit server | Mac CLI over SSH to the router (or a Shortcut) |
| Home Wi-Fi, unassigned devices | any | direct | direct | register the current Wi-Fi MAC and assign `xkeen` to enable VPN |
| Home Wi-Fi (router) | `vpn-mode server NAME` | direct | the chosen exit | same; `vpn-mode servers` lists them |
| Home Wi-Fi (router) | `vpn-mode off` | direct | direct | same |
| Mac / iPhone away | Shadowrocket connected | direct | exit server | automatic: On Demand connects off home Wi-Fi, disconnects on `Keenetic-0650` |
| Mac / iPhone abroad | `avmax-<server>-abroad` selected | Moscow VPS, via the exit | exit server | pick that server in Shadowrocket |

## Components

| Part | Where it runs | What it does | Source |
|---|---|---|---|
| Xray (server) | exit VPS | VLESS + Reality + XTLS-Vision inbound; XHTTP inbound behind Caddy; "abroad" routing to the Moscow link | `ansible/roles/xray` |
| Caddy | exit VPS (dedicated only) | the real website Reality imitates ("steal oneself"), Let's Encrypt, private subscription files under `/s/<token>/` | `ansible/roles/caddy` |
| AmneziaWG | exit VPS (dedicated only), Moscow VPS | obfuscated WireGuard as the UDP fallback; server side of the Moscow link | `ansible/roles/awg`, `awg-link` |
| Base hardening | every dedicated VPS | key-only SSH, ufw, fail2ban, unattended upgrades, BBR, IPv6 off | `ansible/roles/base` |
| Shadowrocket | MacBook, iPhones | VLESS Reality client in TUN mode (no system proxy), split rules, On Demand by Wi-Fi name | config from `clients/gen.py` |
| XKeen (Xray) | Keenetic router, Entware on USB | transparent proxy for members of policy `xkeen` (TCP redirect, UDP TPROXY), same split rules; one config per exit in `/opt/etc/xray/servers/` | `router/`, `clients/gen.py` |
| Control Mac | this MacBook, the repo | Ansible, secrets, client-config generator, tests | whole repo |
| Test Mac | second MacBook on the LAN | runs every network test so a broken tunnel never cuts the working Mac | `tests/remote.sh` |

## Protocols

- **Primary: VLESS + Reality + XTLS-Vision over TCP.** Clients use the tested **firefox** TLS fingerprint and no multiplexing.
  Successful connectivity depends on the client and network; a TLS-like transport does not guarantee reachability.
  - Dedicated server: port 443, the imitated site is our own Caddy site on the server's own domain, so address, name and
    certificate all match.
  - Shared hosts (`timeweb-almaty`, `xorek-de`): port 8443 (application HTTPS owns 443), target `kolesa.kz`.
- **Secondary: VLESS over XHTTP** behind Caddy on the same 443, for when plain Reality gets frozen. Dedicated servers only.
- **Fallback: AmneziaWG 2.0** (UDP, junk packets + a QUIC-shaped I1 packet). The router supports it natively (KeeneticOS 5.1).
  Dedicated servers only.
- **Not used:** plain WireGuard, OpenVPN, IKEv2/L2TP (signature-blocked), Hysteria/TUIC as primary (UDP throttled),
  anything fronted by Cloudflare (throttled), big-brand Reality targets like Apple or Google (address mismatch is a trigger).

## Routing rules

One rule set, three layers, first match wins, compiled by `clients/gen.py` into every target:

1. **Your overrides** — `rules/custom.json` with `direct`, `proxy`, `block` lists (domains, `geosite:` tags, CIDRs).
2. **Automatic geo detection** — v2fly `category-ru` and `ru-available-only-inside`, the `.ru/.su/.рф` zones, `geoip:ru`,
   private ranges → direct.
3. **Everything else → VPN.**

| Target | Where layer 2 comes from |
|---|---|
| Shadowrocket (`avmax-split.conf`) | ~1,950 Russian domains inlined as `DOMAIN-SUFFIX,…,DIRECT`, then `.ru/.su/.рф`, `GEOIP,RU`, `FINAL,PROXY` |
| XKeen (`05_routing.json`) | runetfreedom geosite/geoip files on the router; plus XKeen's ipsets keep Russian subnets and `ip_exclude.lst` out of the proxy entirely |
| Server "abroad" rules | same geosite/geoip on the server; custom `direct` entries also go to Moscow |
| Happ (optional client) | `happ://routing/onadd/…` profile |

`rules/expand.py <domain>` grows a list from one domain (v2fly company lists, certificate-transparency subdomains, the
site's own links, optionally Claude) for review before it is appended to `custom.json`.

## Servers: two layouts

| | Dedicated exit (`hostung-de`) | Shared hosts (`timeweb-almaty`, `xorek-de`) |
|---|---|---|
| Playbook | `ansible/site.yml` (base, awg, caddy, xray) | `ansible/xray-only.yml` (xray only) |
| Open ports | 22, 80 (ACME + redirect), 443 (Reality; others see the real site), one UDP (AWG) | 8443 added; everything else untouched |
| Reality target | own Caddy site on its own name (`vpnhostung.avmax.me`) | a neutral site (`kolesa.kz`) |
| Subscriptions | own Caddy, `site.yml` | `sub-shared.yml`: one import line in the host's Caddy |
| Safety | — | host is in inventory group `no_deploy`, which both plays of `site.yml` exclude |

## Distributing configs to devices

Devices subscribe to **`vpn.avmax.me`** (A record at GoDaddy): `https://vpn.avmax.me/s/<token>/<device>` is the base64 list of that
device's server links, `…/avmax-split.conf` the rules, which name themselves as `update-url` so Shadowrocket refreshes them.
Wrong paths and the bare domain return 404.

- **Configured origin:** `timeweb-almaty`; currently unreachable (Dec 19). `ansible/sub-shared.yml` adds one validated
  `import` line and one site file to its Caddy and copies the files. A successful publish requires fetching the files afterward.
- **Migration option:** first configure the destination to serve `vpn.avmax.me` with the existing private URL paths and a
  valid certificate, preserving its separate Reality cover site. The current dedicated-host template serves its inventory
  `vpn_domain` (Hostung's cover domain), so changing DNS alone is insufficient. Verify the destination before moving the
  `vpn` DNS record; the URLs on devices can then remain unchanged.
- **Enrolment:** Mac via the `shadowrocket://add/sub://…` link and the config URL; iPhone by scanning two generated QR codes
  with the Camera app (`clients/out/<device>/shadowrocket-1-subscribe.png`, `…-2-rules.png`).

## Secrets

`scripts/init-secrets.py` creates `secrets/secrets.yml` once (gitignored, back it up): Reality X25519 key pair, per-device
UUIDs (home and abroad) and short IDs, AmneziaWG keys and obfuscation parameters, the Moscow-link keys, the XHTTP path and the
subscription token. Generated client files land in `clients/out/` (gitignored). Server links and QR codes are logins;
the routing config also contains a private subscription-token update URL. Share them only between your own devices.

## DNS and IPv6

- Direct (Russian) names resolve locally, so Russian CDNs serve from Russia. Proxied names are resolved by the exit.
- The exit leaves over **IPv4 only**: Google geolocates Timeweb's IPv6 as Russia, and the dedicated servers disable IPv6.
- MGTS gives home devices native IPv6. IPv6 is off on the router's ISP connection, and XKeen proxies IPv6 too.

## Constraints and decisions

- **Xray stays on the tested 26.7.28 pin.** A prior upgrade to 26.9.8 failed with Shadowrocket 2.2.92.
  Re-test actual Mac/iPhone clients and XKeen before upgrading. A connected-but-stalled tunnel also has other possible causes.
- **Transit and hosters.** Historical measurements, including Almaty's route through Moscow, are in `tests/RESULTS.md`.
  Traceroute country labels and a provider name do not establish current reachability. Verify the actual IP, listener,
  sustained transfer and applications from home and mobile networks; Hostung's replacement IP worked where its old IP failed.
- **Router.** Keenetic's network accelerator (PPE) is off: it takes over established UDP flows and skips XKeen's TPROXY,
  which froze call audio every few minutes. Dropbear's PID file lives in RAM: a stale one on the stick blocked SSH after reboots.

## Known limits

- Mobile "whitelist" shutdowns block every foreign server, whatever the protocol.
- Russian platforms degrade users seen from foreign addresses, which is why Russian traffic always goes direct.
- On Tinkoff mobile the tunnel reaches the link's own speed on sustained downloads, but two bulk transfers failed in both runs;
  cause not yet known.
