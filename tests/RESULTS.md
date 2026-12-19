# Test results

Numbers from avmax's real networks. Every provider/protocol decision points at a row here.

## Phase 0: recon (tests/recon.sh)

| date | network | ISP / ASN | plain DNS to 8.8.8.8 | UDP (STUN) | notes |
|---|---|---|---|---|---|
| 2026-09-19 20:46 | home (Wi-Fi Keenetic-0650) | MGTS, AS25513, 46.138.11.182 (+ native IPv6) | 8.8.8.8 and 1.1.1.1 answer, but return NO ANSWER for rutracker.org (blocked domains are filtered at the resolver path); DoH to Google/Cloudflare works | STUN: Google FAIL, Cloudflare OK, Nextcloud OK (UDP partly filtered) | first run polluted by a VPN app for 2-3 min; this is the clean re-run |
| 2026-09-25 19:58 | mobile (iPhone hotspot, Tinkoff) | T-Bank AS205638, 212.233.85.157 | no interception: rutracker.org resolves via 8.8.8.8 and 1.1.1.1; DoH to Google/Cloudflare works | STUN: Google FAIL, Cloudflare OK, Nextcloud OK | high latency (130-1000 ms); no domestic baseline in this run |

Hoster reachability from home (MGTS), 30 MB samples, 2026-09-19 20:46:

| provider | location | role | ping ms | tcp443 | Mbps (30 MB) | note |
|---|---|---|---|---|---|---|
| hetzner | helsinki | control | 115.126 | ok | 0.0 | got 0.0 MB, http 000 |
| hetzner | nuremberg | control | 49.330 | ok | 0.0 | got 0.0 MB, http 000 |
| vultr | amsterdam | control | 51.098 | ok | 0.0 | got 0.0 MB, http 206 |
| vultr | frankfurt | control | 58.668 | ok | 0.0 | got 0.0 MB, http 000 |
| vultr | stockholm | control | 57.455 | ok | 0.0 | got 0.0 MB, http 000 |
| linode | frankfurt | control | 52.215 | ok | 0.0 | STALLED at <32 KB (freeze signature) |
| ovh | gravelines | control | 60.145 | ok | 118.6 | got 30.0 MB, http 206 |
| scaleway | paris | control | 61.510 | no | 0.0 | got 0.0 MB, http 206 |
| hostkey | helsinki | candidate | timeout | ok | 92.7 | got 30.0 MB, http 206 |
| hostkey | amsterdam | candidate | timeout | ok | 124.6 | got 30.0 MB, http 206 |
| hostkey | germany | candidate | timeout | ok | 139.4 | got 30.0 MB, http 206 |
| vdsina | amsterdam | candidate | 47.118 | ok | - | ping only |
| upcloud | helsinki | candidate | 180.661 | ok | - | ping only |
| melbicom | riga | candidate | timeout | ok | - | ping only |

Reading: Hetzner (HEL/NBG), Vultr (AMS/FRA/STO), Linode FRA and Scaleway PAR are dead or frozen from MGTS, exactly the TSPU AS-list signature. OVH Gravelines and HostKey FI/NL/DE download at full speed. VDSina/UpCloud/Melbicom: TCP 443 reachable, no public test file yet.

Hoster reachability over Tinkoff Mobile, 30 MB samples, 2026-09-25 19:58:

| provider | location | role | ping ms | tcp443 | Mbps (30 MB) | note |
|---|---|---|---|---|---|---|
| hetzner | helsinki | control | 188.000 | ok | 0.0 | got 0.0 MB, http 000 |
| hetzner | nuremberg | control | 88.270 | ok | 0.0 | got 0.0 MB, http 000 |
| vultr | amsterdam | control | 1023.813 | ok | 0.0 | got 0.0 MB, http 000 |
| vultr | frankfurt | control | 262.551 | ok | 0.0 | got 0.0 MB, http 000 |
| vultr | stockholm | control | 343.813 | ok | 0.0 | got 0.0 MB, http 000 |
| linode | frankfurt | control | 130.144 | ok | 0.0 | got 0.0 MB, http 000 |
| ovh | gravelines | control | 264.178 | ok | 0.8 | got 3.7 MB, http 206 |
| scaleway | paris | control | 158.617 | no | 0.0 | STALLED at <32 KB (freeze signature) |
| hostkey | helsinki | candidate | timeout | ok | 0.6 | got 2.9 MB, http 206 |
| hostkey | amsterdam | candidate | timeout | ok | 0.1 | got 0.6 MB, http 206 |
| hostkey | germany | candidate | timeout | ok | 0.9 | got 4.4 MB, http 206 |
| vdsina | amsterdam | candidate | 141.978 | ok | - | ping only |
| upcloud | helsinki | candidate | 128.870 | ok | - | ping only |
| melbicom | riga | candidate | 331.893 | ok | - | ping only |

Reading: the TSPU-listed controls are dead here too. HostKey and OVH trickle at 0.1-0.9 Mbps instead of freezing, but latency to every host was 130-1000 ms, so this run cannot tell a weak hotspot link from foreign-traffic throttling. A domestic baseline (Yandex mirror) was added to endpoints.txt after this run; the Phase 1 mobile matrix will include it.

## Phase 1: service availability from candidates (tests/availability.sh)

**kz-test** — Timeweb Almaty, AS9123, 92.118.115.34 (shared production box, test only), 2026-09-25, over IPv4:

| check | result | meaning |
|---|---|---|
| geolocation | ipinfo KZ, ip-api KZ (flags proxy + hosting), Cloudflare loc=KZ | not seen as Russia |
| chatgpt.com / claude.ai | 403 `cf-mitigated: challenge` for curl | Cloudflare challenge, not a geo block; verify in a browser through the tunnel |
| api.anthropic.com | 401 | reachable |
| Netflix licensed title 70143836 | 200 at /kz/title/… | full KZ catalog, not originals-only |
| YouTube Premium region | KZ over IPv4, **RU over IPv6** | exit must stay IPv4-only (it is: freedom UseIPv4) |
| Gemini, Google search, Drive | 200 / 200 / 302 | fine, no captcha |
| **browser through the tunnel** (Shadowrocket, Proxy mode, second Mac, 2026-09-26) | chatgpt.com and claude.ai work, log in and chat; Cloudflare sees KZ | the curl 403 was only the bot challenge |
| **Instagram** | fails intermittently: www/i.instagram.com time out from the server itself; with a pinned reachable Meta IP it returns 200 in 0.9 s | some Meta prefixes (e.g. 157.240.205.0/24, 31.13.72.0/24) are unreachable |

**Why, and the verdict:** the server's path to Europe runs Almaty → Timeweb **Moscow** (94.228.119.193, +48 ms) → Timeweb Amsterdam → Cogent.
Foreign traffic from this "Kazakh" server transits Russia, so it inherits Russian filtering of blocked services. Fine for the MVP test, unsuitable
as the permanent exit. Every EU candidate gets the same route check (no Russian hop) before it is kept.

## Phase 1: protocol matrix (tests/matrix.sh)

| server (AS) | network | protocol | handshake | TTFB | down / up Mbps | sustained 500 MB | 45-min stability | freeze probe | verdict |
|---|---|---|---|---|---|---|---|---|---|
| kz-test Timeweb Almaty AS9123 | mobile Tinkoff, run 2, direct baseline 2.9 Mbps | Reality+Vision, 8443, fp firefox | OK | 1.93 s | 100 MB: 0 (failed) / 10 MB up: stalled | 50 MB at 2.8 Mbps, complete | 15 probes, 2 failed, 1 slow | worst 13 s, below freeze threshold | tunnel ≈ link speed; **open issue:** the 100 MB download and the upload fail in both mobile runs while the sustained download succeeds — cause unknown (carrier vs endpoints) |
| kz-test Timeweb Almaty AS9123 | mobile Tinkoff (T-Bank AS205638), direct baseline 5.4 Mbps | Reality+Vision, 8443, fp firefox | OK | 1.12 s | 100 MB: 0 (failed) / 10 MB up: stalled | 50 MB at 3.4 Mbps, complete | 15 probes, 2 failed | no freeze | works; throughput bounded by the weak mobile link at test time; rerun on better signal |
| kz-test Timeweb Almaty AS9123 | home MGTS | Reality+Vision, 8443, fp firefox | OK | 0.68 s | 72 / 22 | 50 MB at 68 Mbps (quick mode) | 17 probes, 0 failed | no freeze | works; XHTTP n/a on this host (no Caddy); AWG not deployed |

## Step 2: Mac on our VPN (2026-09-27)

Personal Mac switched from the commercial Amnezia service to Shadowrocket 2.2.92 → `avmax-timeweb-almaty`, rules `avmax-split.conf`:
foreign sites see 92.118.115.34 (KZ), Russian sites see the home MGTS address, ChatGPT/Claude see KZ, api.anthropic.com reachable (0.9 s).
Import notes: Shadowrocket for Mac adds a server when a `vless://` link is opened (`open "vless://…"`, silently, window must exist);
its Import button only takes its own formats; the reliable route is Type **Subscribe** + an http(s) URL serving a base64 link list.
Shadowrocket 2.2.92 fails against Xray ≥ 26.9.8 (ML-KEM key share), so the server pin to 26.7.28 stays until it is fixed.

## Step 3: iPhone on our VPN (2026-09-27)

iPhone (iOS 26.6.1), Shadowrocket → `avmax-timeweb-almaty` imported by scanning the QR code shown on the Mac, rules
`avmax-split.conf` by AirDrop. On home Wi-Fi: ifconfig.co sees 92.118.115.34 (KZ), ip.beget.ru sees the home address;
server latency 77 ms in Shadowrocket's test.

## Subscriptions on vpn.avmax.me (2026-09-27)

A record `vpn.avmax.me → 92.118.115.34` at GoDaddy (published within ~5 minutes of saving). `sub-shared.yml` on timeweb-almaty:
Let's Encrypt certificate issued, bare domain / wrong token / folder listing all 404, production sites still 200.
Mac and iPhone re-enrolled: subscription group "avmax" + `avmax-split.conf` from URL (with `update-url`); split re-verified on the Mac.

## Router prep (2026-09-27, before the flash drive)

Components OPKG + DoT/DoH proxies installed; DoH servers dns.google and cloudflare-dns.com added; web admin HTTPS moved to 5443
(443 closed, verified). Router DNS resolves rutracker.org (blocked by MGTS DNS), Google sees the query from Cloudflare → encrypted.
IPv6 "off" on the ISP connection did not stop LAN devices getting 2a00:… addresses; to be handled by XKeen's IPv6 switch.
During the router reboot the personal Mac fell back from Shadowrocket to Amnezia (Shadowrocket On Demand was not enabled yet).

## Step 4: router, stage 1 (2026-09-28)

Keenetic Giga KN-1012, Entware on a 32 GB USB drive (dropbear on port 22, keys in /opt/etc/dropbear/authorized_keys),
component "Kernel modules for Netfilter", XKeen 2.0 with Xray 26.7.28 in Hybrid mode (TCP redirect + UDP TProxy on 1181),
runetfreedom geo files, XKeen GeoIPSET for Russian subnets. Policy `xkeen` (Policy0) with Провайдер 1, only the test Mac bound.
Test Mac with no VPN app: foreign sites see 92.118.115.34 (KZ), Russian sites see the home address, YouTube 200 in 1.1 s,
claude.ai sees KZ, ya.ru 0.06 s; 50 MB via VPN 103 Mbps, 20 MB direct 142 Mbps (measured before the binding fix, direct path).
IPv6: after the router reboot LAN devices no longer get global IPv6; IPv6 attempts are captured by XKeen. Personal Mac unaffected.

## VDSina Amsterdam (2026-09-28): blocked from home

146.103.101.8 (AS216071, geolocated Amsterdam NL). SSH port open from Finland (27 ms), Israel, Moldova, Turkey, Iran and one
Russian check-host node; timed out from two other Russian nodes, from the router's direct MGTS path (no ping, no banner) and via
Almaty (which transits Moscow). Not installed. `tests/reach.sh` added so every candidate is checked from the home line first.

## VDSina Amsterdam, second address (2026-09-28): blocked from home, deployed but unusable

5.35.33.93 (AS216071, geolocated NL everywhere, Cloudflare NL, geofeed published). From abroad: full stack deployed via SSH over
the Amnezia tunnel (Frankfurt exit); cover site vpnvdsina.avmax.me 200 with a valid certificate. Service checks from the server:
ChatGPT/Gemini/Spotify/Google Play NL; Claude "Banned" by UnlockTests (same Cloudflare challenge that passes in a browser);
Netflix inconclusive (UnlockTests NO, title pages 200 at /nl-en/); route clean (one hop registered in Pskov but 11 ms from AMS).
**From MGTS (router, direct):** TCP 443 does not connect, port 80 connects then freezes, SSH freezes once the client banner is
sent (silent TCP to 22 gets the server banner); a temporary Xray client on the router stalls at "dialing TCP to 5.35.33.93:443"
while the identical test to Almaty works (exit in 0.65 s). Verdict: VDSina's network is filtered on MGTS; a new IP did not help.
Lesson: the decisive pre-rent check is TLS/443 from the home line, not SSH or ping.

## hostung.net S-1 "Germany" (2026-09-29): passes from home

213.209.135.6 (Cherry Servers AS214159; ipinfo, Cloudflare and Google say DE/Augsburg, ip-api says Stockholm, and the route
leaves via Telia Stockholm). $3.19/month, 1 vCPU, 1 GB. **From MGTS (router, direct) before install:** ping 25 ms, SSH banner
answered even after the client banner (VDSina froze here), TCP 443 refused instantly (reachable). After `site.yml` (first run
failed on the dpkg lock held by first-boot unattended-upgrades; the rerun passed): TLS to vpnhostung.avmax.me:443 from the
router 3/3 in 0.15 s; a temporary Xray Reality client on the router exits in Augsburg DE, generate_204 0.14 s, 100 MB CacheFly
in 3.0 s (~280 Mbit/s). Service checks from the server: ChatGPT/Gemini/Copilot/Perplexity/Prime Video/TikTok DE, YouTube GL=DE,
Google search 200 (no captcha), Drive 302, api.anthropic.com 401; claude.ai and chatgpt.com give curl the Cloudflare challenge
(same as Almaty, where both work in a browser); Netflix title pages land on /de-en/ (UnlockTests says NO, as for VDSina).
Added to subscriptions next to Almaty. **Router switched to it the same day** (group `eu`, 04_outbounds.json; Almaty kept as
`/opt/etc/xray/04_outbounds.prev.json`); avmax confirmed on the iPhone over home Wi-Fi: working. `tests/router-tunnel.sh`
added for this home-line tunnel check (109 Mbit/s in the evening run).

## Zoom stability via router → hostung-de (2026-09-29)

Complaint: in Zoom calls, every ~5 min others stop hearing avmax for ~1 min (downlink fine). Measured on this Mac at home
(Shadowrocket off, XKeen → hostung-de): a real Zoom call recorded on the server 15:48–16:07, per second, to/from Zoom media
(UDP 8801): upload never stopped (worst second 11 packets, normal 30–110), no stall logged. A synthetic call (one UDP flow of
STUN requests to Google, 20/s) for 16 min: 0.3% loss, no gap over 1 s, flow never re-created. The same flow plus a steady
2 Mbit/s upload for 10 min: 0.2% loss, no gaps, 11 × 15 MB uploads all at full rate, none stalled. Verdict: the tunnel is
not dropping upload. **Corrected the same day:** avmax did hear the freezes during that call, and in other apps too. A heavier
call-like stream (one UDP flow, 37 packets/s of ~150 B) through the router froze after 50–150 s: from then on only one packet
per ~16 s reached XKeen. The tunnel's TCP connection to the server stayed healthy (router send queue 0, nothing unacked on the
server), while the router's conntrack kept counting the Mac's packets. Cause: Keenetic PPE (software + hardware acceleration)
takes over established UDP flows and skips the TPROXY rule. TCP goes through REDIRECT (NAT), which survives acceleration, so
only UDP broke. After `no ppe software` + `no ppe hardware`: the same stream ran 6 min with 0.3% loss and no gaps. Speed barely
changed (direct 99–150 vs 117–135 Mbit/s, VPN 82 vs 92, evening noise), and router CPU stayed 86% idle during a download.

## Almaty from home degraded (2026-10-13)

`tests/router-tunnel.sh timeweb-almaty`: exit KZ, small requests fine (generate_204 0.6 s, YouTube, claude.ai), but Instagram
times out and the 100 MB CacheFly file stalls at 0. On the Almaty server itself the same file runs at 90 Mbit/s and Instagram
answers 200, so the server's own route is fine. Large transfers on the MGTS → Almaty tunnel are being throttled; in September
the same test passed. hostung-de in the same run: 103 Mbit/s. Almaty is a backup for small traffic only.

## hostung-de outage at the end of the paid month (2026-10-28)

The server stopped at ~00:15 UTC on the day its month ran out and booted again at 08:29 UTC (renewed). In between, every foreign
site through the VPN failed while Russian sites worked. After the restart: tunnel from home 105 Mbit/s, Instagram/YouTube/Claude/
ChatGPT 200, Russian sites direct (ip.beget.ru sees the home address). Changed: ipinfo and Cloudflare now geolocate the exit
as Stockholm, SE (was Augsburg, DE), and the return path to MGTS goes via NTT, so RTT is 136 ms instead of 25 ms. Lesson:
auto-renew the exit, or keep a working second exit (Almaty is degraded since 2026-10-13).

## Decision (2026-10-13)

- EU node: `hostung-de` 213.209.135.6 (hostung.net S-1, Cherry Servers, geolocated DE). Passes TLS/Reality from MGTS,
  100–280 Mbit/s; default for the router and all devices.
- Standby: `timeweb-almaty` (shared production host, Xray on 8443; Moscow transit; since 2026-10-13 large transfers stall). Router:
  `vpn-mode server timeweb-almaty`; devices: pick it in Shadowrocket.
- Router: split only (XKeen, policy `xkeen`, PPE off). The AmneziaWG fallback (manual 5.8) is prepared but not configured.


## Xorek addition — 2026-11-25

- Host: `64.188.119.205`, Debian 12, shared VetPodbor production server.
- Deployed only Xray 26.7.28 using `xray-only.yml`, Reality/Vision on TCP 8443, SNI/target `kolesa.kz`.
- Kept Docker/Caddy ports 80/443 and existing services unchanged. VetPodbor HTTPS returned 200 before and after;
  web, API, and PostgreSQL containers remained healthy, with unchanged uptime.
- Used the generated **iPhone** credentials in an isolated Xray client on Almaty: Cloudflare trace reported
  `ip=64.188.119.205`, `loc=DE`, `colo=FRA`; gstatic 204, YouTube 200 (1.22 s), Instagram 200 (1.98 s).
  CacheFly 10 MiB completed in 2.78 s, approximately 30.2 Mbit/s end to end from Almaty through Xorek.
- The same isolated client on the home router timed out. Additional temporary Reality listeners on 2053, 2087,
  and 30443 also timed out from home. A direct TLS probe on 8443 failed before TCP connect completed.
  This supports a path/reachability problem from MGTS; it does not establish the filtering operator or Tinkoff behavior.
- Xorek is included in the device subscriptions, with Tinkoff verification pending. Router stays on Almaty.
- The attached iPhone routing file matched the generated rules apart from case/comments. The updated file adds only
  `IP-CIDR,64.188.119.205/32,DIRECT,no-resolve`. Existing server credentials are unchanged.

## iPhone on Tinkoff — 2026-11-26, 00:00 MSK

- User reports Xorek works, while selecting Almaty or Hostung stops Telegram and YouTube. Explicitly confirmed
  **Tinkoff mobile data, Wi-Fi off**; the home router is outside this failing path.
- All three live Xray services were active on 26.7.28. The generated iPhone UUID, Vision flow, SNI and short ID
  matched each live listener; no minimum/maximum client version or custom time window was configured.
- Isolated Xray clients using the **iPhone** subscription credentials passed the following controls:
  - Xorek → Almaty: correct Almaty exit IP, gstatic 204, YouTube 200, Telegram web 200, 10 MiB in 5.25 s.
  - Home router → Almaty: correct Almaty exit IP, the same HTTP checks passed, 10 MiB in 2.75 s.
  - Xorek → Hostung Reality: correct Hostung exit IP, the same HTTP checks passed, 10 MiB in 0.63 s.
  - Xorek → Hostung XHTTP: correct Hostung exit IP, the same HTTP checks passed, 10 MiB in 0.69 s.
  - Almaty → Xorek: correct Xorek exit IP, the same HTTP checks passed, 10 MiB in 2.76 s.
- SOCKS5 UDP-associate tests through the iPhone Reality profiles received valid DNS answers from 1.1.1.1
  through Almaty, Hostung and Xorek. Almaty/Hostung host firewalls allow their VPN listener ports.
- These controls rule out a general server outage or invalid generated iPhone credentials. They do not reproduce
  Shadowrocket on Tinkoff or establish native Telegram/video playback. Carrier-path filtering is a leading
  hypothesis, not a confirmed diagnosis for this mobile connection. A synchronized phone retry was requested
  while monitoring packet metadata at the Almaty and Hostung VPN listeners. The five-minute monitor ended
  without confirmation of a phone retry; no captured attempt could be attributed to the iPhone. This is not
  evidence of blocking by itself. The temporary probe clients and monitors stopped normally.
- No production VPN settings or iPhone routing rules were changed for this investigation.

## Hostung replacement address — 2026-11-26

- Support supplied `213.209.135.1` as a free replacement candidate, already assigned alongside `.6` on the same VPS.
  Verified both addresses on `ens3` and Xray listening on `*:443`. SSH through the router to the new IP authenticated
  with the existing key and matched the old IP's known SSH host key.
- Direct router-originated traffic used the MGTS WAN (`eth2.30`), with no Xray redirect in the OUTPUT NAT path.
  HTTPS to the new IP with the existing `vpnhostung.avmax.me` SNI/certificate returned 200 in all five repeat checks
  (0.42–0.44 s). The same HTTPS check to old `.6` still timed out before TCP connect.
- Full isolated tunnels from the router to `.1`, using the iPhone credentials:
  - Reality: gstatic 204, YouTube 200, Telegram web 200; CacheFly 10 MiB in 1.98 s (~42 Mbps).
  - XHTTP: the same HTTP checks passed; CacheFly 10 MiB in 1.80 s (~47 Mbps).
  - Almaty → `.1` Reality also passed, with 10 MiB in 1.77 s.
- The exit-IP trace still reports `.6`: `.1` currently accepts incoming connections while `.6` remains the VPS's
  selected outbound source. This is expected during the dual-address test and does not invalidate the new endpoint test.
- Updated the Hostung inventory address and regenerated all device profiles with unchanged credentials/names.
  Both Hostung transports now use `.1`; Almaty and Xorek subscription entries are byte-for-byte unchanged.
  Rules add only `IP-CIDR,213.209.135.1/32,DIRECT,no-resolve`, retaining `.6` during the transition.
- Updated and validated the router's stored Hostung profile; added `.1` to its persistent/live exclusion list.
  The router remains on Almaty. Local and remote subscription backups were saved before publishing.
- Published with `sub-shared.yml -l timeweb-almaty` (no failures, no Caddy configuration change or reload).
  Fetched all three live device subscriptions and `avmax-split.conf`: HTTP 200 and exact generated-file matches.
  Downloadable rules copy: `~/Downloads/avmax-split-2026-11-26.conf`.
- Tinkoff testing of the new address remains pending. Do not ask support to remove `.6` until mobile validation
  and the `vpnhostung.avmax.me` DNS/client cutover are complete.

## Actual Mac Shadowrocket comparison — 2026-11-28

- Switched the actual running Mac Shadowrocket application through all four avmax profiles with routing set to Config.
  Used ordinary Mac curl/yt-dlp traffic through its active VPN (no interface binding, no separate Xray test client).
- Mac: Shadowrocket 2.2.92 build 3445. USB-connected iPhone 17 Pro: iOS 27.2.1, Shadowrocket 2.2.93 build 3488,
  verified via Apple's paired-device tools. This version difference is a hypothesis to test, not an established cause.
- Hostung Reality and XHTTP (`213.209.135.1:443`): trace confirmed Hostung's existing outbound `.6`, YouTube and
  Telegram web returned 200, and actual YouTube video data returned 206 (195,278 bytes, 1.61 s / 0.43 s respectively).
- Almaty (`92.118.115.34:8443`): trace confirmed the KZ exit, YouTube returned 200 and actual video data returned
  206 (195,278 bytes, 1.07 s). Telegram `/k/` passed initially; the root URL had one SSL timeout. Three follow-up
  requests (root, `/k/`, `/a/`) all passed in 0.86–0.98 s. Native Telegram messaging/calls were not tested.
- Xorek (`64.188.119.205:8443`): trace, YouTube and both Telegram requests timed out in TLS; video extraction also
  timed out. Xray on Xorek remained active on 26.7.28 when checked through the working connection.
- Restored the Mac's original Hostung Reality selection, VPN on, Config routing. No server configuration changed.
- iPhone is paired and reachable over USB. Mirroring initially targeted the old iPhone 12; selected the 17 Pro and
  user completed setup/authentication, but Mirroring repeatedly reported "Mac Locked" even while the user used the Mac.
  Do not interpret this error as proof the Mac is locked. Direct app-container reads failed through devicectl.
  USB syslog monitoring works; phone testing remains in progress and must not be represented as completed Mac-equivalent tests.

## MacBook Pro bypassing router VPN — 2026-12-15

- User reported `2ip.io` showing the home ISP address `46.138.10.36` despite `vpn-status` being on.
  Router VPN was running with Hostung selected, using endpoint `213.209.135.1:443`.
- Control test from Zlata's MacBook Air (`192.168.1.104`), with local VPN profiles disconnected and no system proxy:
  `2ip.io` returned `213.209.135.6`; its HTML page identified Stockholm, Sweden. Cloudflare trace agreed.
  YouTube `generate_204` returned 204 and Telegram `/k/` returned 200. This tests HTTP reachability, not video playback.
- User identified the affected MacBook Pro as `192.168.1.109`. The router mapped it to `fe:a7:e9:aa:a8:64`,
  active but unregistered, with no connection policy. The separately saved `c0:c7:db:49:ee:d3` MacBook Pro
  entry was offline and was not changed.
- Registered `fe:a7:e9:aa:a8:64` as `MacBook Pro - Idushyy`, assigned `Policy0` (`xkeen`), and saved the router
  configuration. Verified the device is registered, active, permitted, and assigned to `Policy0` in live state
  and the corresponding binding in running configuration. All 12 observed external connection records for
  `192.168.1.109` carried policy mark `268434090` (`0xffffaaa`) after assignment.
- Direct SSH to `Idushyy@192.168.1.109:22` was refused, so post-change exit-IP and application checks on that
  Mac remain pending Remote Login being enabled. Policy-mark verification alone is not an end-to-end VPN test.
- The user subsequently confirmed: "Thanks! It works!" Direct automated application tests on that Mac were not performed.

## Instructions review and production router update — 2026-12-19

- Updated README, architecture and user instructions for Hostung's replacement endpoint, all three configured
  servers, the `my-vpn` command, per-device router policy assignments, separate Shadowrocket subscription/rules
  refresh, and the private token embedded in the rules-file update URL. No Uzbekistan server is in the inventory.
- Follow-up to Nov 28: the user reported Hostung working on the iPhone after refreshing/reconnecting. This does
  not establish that all servers/transports work on the iPhone or that a specific client-version difference caused the issue.
- Fresh checks: router VPN on, Hostung selected, Reality; Hostung Xray 26.7.28 and Caddy active. Xorek's Xray
  26.7.28 is active via an SSH jump through Hostung. The MacBook Pro .109 policy binding persists.
- Almaty (`92.118.115.34`) SSH timed out directly and through Hostung. DNS `vpn.avmax.me` still points there;
  HTTPS fetches of mac/iphone subscriptions and the rules file all timed out. Subscription publication is blocked.
  No DNS migration, changes to shared application services, or server-core upgrades were made.
- Regenerated clients without warnings. All three device subscriptions have four expected entries and unchanged
  bytes; the Shadowrocket rules file is also unchanged from the local prior release. Only generated Happ metadata changed.
  Validated direct rules for Hostung .1/.6, Almaty and Xorek. Client backups and router backups are private/local.
- Router outbound/server profiles and controller already matched source. Active routing and both stored routing
  variants were stale; refreshed them plus `ip_exclude.lst`, preserving Hostung/Reality/on. Staged combined Xray
  config passed validation before activation. Added Xorek's IP to exclusions; verified its membership in the live
  `user_exclude` set after the asynchronous firewall refresh settled. All deployed JSON files match generated files.
- After deployment, this control Mac had all local VPN services disconnected. Requests bound to Wi-Fi `en0`
  used local IP `192.168.1.92`: Cloudflare trace returned `213.209.135.6`, `loc=SE`; 2ip returned the same IP;
  YouTube `generate_204` returned 204 (0.71 s) and Telegram `/k/` returned 200 (0.86 s).
  These establish HTTP reachability through the router, not video playback or native messaging/calls.
- Checks: all 10 CLI unit tests passed on macOS Bash; shell syntax and `git diff --check` passed. All three
  Ansible playbooks passed syntax checks. Target lists confirmed both shared hosts are excluded from `site.yml`,
  and subscription deployment is limited to Almaty. Independent code/doc review findings were corrected.
