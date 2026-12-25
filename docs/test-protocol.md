# Repeatable standby wake test

The objective is to distinguish reconnection, reachable standby and true wake
from deeper standby. This is manual testing on an owned TV; no public network
access or changed security settings are needed.

1. With the TV awake, confirm normal Android TV Remote controls and verify that
   the HA remote reports on. If desired, check TCP 6465 from a local computer.
2. Put the TV into standby using its normal remote. Record only the elapsed
   standby duration and HA's reported state (on, off, unavailable or unknown).
3. In a **no-probe trial**, wait a chosen duration (for example 30 seconds,
   5 minutes or 30 minutes), then run the HA script once. Note its outcome,
   entity state and whether you physically saw the screen turn on.
4. In a separate trial, return to the same starting state and choose the same
   duration. Run a single probe before running the script. Record probe status
   as reachable, refused, timeout or error. Do not retry repeatedly or count
   a TCP handshake as proof of wake. Compare the physical outcome with step 3.
5. If the TV stays unavailable, stop. A physically powered-off or network-asleep
   TV may need its own remote or a model-specific supported wake mechanism.
6. Repeat each duration if practical, keeping network type and power settings
   consistent. Stop testing when the TV behavior is unexpected.

A useful report separates each trial rather than combining multiple attempts
into a success percentage. Always include a physical observation if available.

## Anonymized report template

- TV model family (optional; no serial number):
- OS/firmware version (optional):
- Network type: Wi-Fi / Ethernet
- Standby duration:
- TCP probe before wake attempt: none / reachable / refused / timeout / error
- HA remote state before:
- Script trace result: already on / no usable state / action error / no confirmation / reported on
- HA remote state after:
- Display physically observed on: yes / no / not observed
- Notes about the TV's standby settings:

Do not post IP or MAC addresses, serial numbers, unique hostnames or entity IDs,
account details, pairing codes, URLs to your private instance, screenshots or
logs containing personal data.
