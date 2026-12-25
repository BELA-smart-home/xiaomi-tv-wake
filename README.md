# Xiaomi TV Wake - Home Assistant experiment

A small, local-network diagnostic and reusable Home Assistant **script blueprint**
for Xiaomi televisions running Android TV / Google TV with Android TV Remote Service.
The aim is to handle a temporarily disconnected remote without repeatedly
sending power commands.

**Status: experimental. Deep-standby wake is not solved.** This is not a custom
integration, a HACS package, a new wake protocol, or a guaranteed Wake-on-LAN solution.

## What we observed

In one anonymous Xiaomi TV trial, native Android TV Remote control worked while
the television was on. After standby, the network connection could disappear.
A TCP connectivity check on port 6465 returned success on one occasion, followed
by one physically confirmed successful power-on. This was not a controlled
experiment: it does not demonstrate that opening a TCP connection wakes the TV.
Wake from deeper standby did not work reliably.

This repository generalizes the wait-for-reconnection approach. The published
blueprint is intentionally more conservative than the original trial: at most
one explicit turn-on request per run, and none when the state is unknown.
The blueprint itself has not yet been verified on a physical TV.

## 1. Home Assistant script

Prerequisites:

- Home Assistant 2024.10 or later (declared baseline; not all versions tested).
- The television has Android TV Remote Service and has been successfully paired
  with [Home Assistant's Android TV Remote integration](https://www.home-assistant.io/integrations/androidtv_remote/).
- HA can reach the TV on the local network while the television is awake.

Install:

1. In Home Assistant, go to **Settings → Automations & scenes → Blueprints**.
2. Select **Import blueprint** and paste this URL:
   `https://github.com/BELA-smart-home/xiaomi-tv-wake/blob/main/blueprints/script/xiaomi_tv_wake.yaml`
3. Preview and import the script blueprint. In the **Scripts** tab, create
   a script using that blueprint.
4. Choose the TV's Android TV Remote entity. Keep the default timeouts initially
   (60 seconds for reconnection, 20 seconds to observe the on state).
5. Save and run the script manually with the TV in standby. Use **Traces** to
   inspect whether it waited, attempted a command, or timed out.

The script waits for a known remote state. If it already reports on, it exits
without a command. If it reports off, it calls `remote.turn_on` once and waits for
an on report. If the entity remains unavailable or confirmation is missing,
it reports an error instead of endlessly retrying. It never schedules power
changes or uses the toggle action.

The remote state is an integration-reported state, not independent proof that
the TV screen is on. Some implementations use power-key semantics; stale remote
state, concurrent control, or a firmware bug can still produce unexpected
behavior. Test while you are near the television.

## 2. Optional connectivity probe

Run this from a computer on your authorized home network with Python 3.9+
(no third-party dependencies). Replace **TV_HOST** with your television's
local address or hostname:

```sh
python tools/probe.py TV_HOST
python tools/probe.py TV_HOST --samples 12 --interval 5
```

On Windows, the built-in equivalent for a single check is:

```powershell
Test-NetConnection -ComputerName "TV_HOST" -Port 6465
```

The Python tool opens and immediately closes an ordinary TCP connection to
port 6465, with a connection timeout. It sends no application payload,
does not pair or authenticate, and cannot determine the TV's power state.
A successful handshake only means that endpoint was reachable from the
computer at that moment. A refused, timed-out or failed connection does not
by itself prove deep standby. Name resolution can also take longer than the
connection timeout. The program exits 0 if at least one sample was reachable,
1 if none were reachable, or 2 for invalid arguments.

Use the probe only on a device you own or are authorized to test. No public
port forwarding, exposed remote service, firewall disabling, or credential
sharing is required.

## 3. Testing and contributing observations

See [the repeatable test protocol](docs/test-protocol.md) for a controlled
comparison of short standby and deep standby (including a no-probe baseline),
and a redacted report template.

Run the diagnostic tool's unit tests locally from the repository root:

```sh
python -m unittest discover -s tests -v
```

The tests mock network connections. They do not prove TV compatibility.
The blueprint is YAML-checked but still needs a real Home Assistant import
and hardware test. No particular Xiaomi TV model or firmware is claimed as
universally compatible.

## Links

- [Home Assistant Android TV Remote integration](https://www.home-assistant.io/integrations/androidtv_remote/)
- [Home Assistant blueprints](https://www.home-assistant.io/docs/blueprint/)
- [Home Assistant script syntax](https://www.home-assistant.io/docs/scripts/)

Maintained by BELA Smart Home. An independent community experiment, not endorsed
by Xiaomi or Home Assistant.
