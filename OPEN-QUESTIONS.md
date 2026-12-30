# Open questions

The people who built these detectors know many of these answers, and other developers using the protocols may have worked some out. If you're a manufacturer, an app developer, or anyone with captures, please help fill them in with an issue or a pull request. `CONTRIBUTING.md` explains how.

Everything I don't know yet, grouped by detector. Each item says what would answer it. If you own one of these detectors, pick one and send a capture. See `CAPTURING.md` for how, and strip Bluetooth addresses and GPS data before you share anything.

Run every test parked, on your own detector. Note original settings before changing them, and put them back after.

Numbers stay fixed so links don't break. A gap in the numbers is a question that was answered and removed. Its answer is on the detector's page. Each detector also lists its messages with no captured example yet.

A **Lead** is a pointer from a public source (a manual, a support page, a published spec, or arithmetic on our own samples) that narrows a question without closing it. **Capture wanted** describes a capture that would answer it. Some leads come from public-source notes by the Dukes app developer.

## Shared Escort `F5` protocol (Redline 360c, Max 360c, Max 360c Mk II, Max 360 Mk II, MaxCam 360c, Max 4, Max 3, Cobra RAD 700i, Cobra RAD 490i)

1. **Does the frequency rule hold for K and X?** Only one Ka source has been checked against a reference. **Lead:** the Max 4 K sample `57 3C 29` and the RAD 490i K sample `59 3C 29` decode to 24,151 and 24,153 MHz with the rule. That's an arithmetic check, not a reference. X has no sample at all. **How to answer:** log one K and one X source with a second detector or a known gun beside it, and compare.
2. **Photo radar records.** Band byte bit 6 (MultaRadar, Gatso) was seen on a real signal on the Redline Ci 360c: band byte `61` at 24.076, 24.086, and 24.156 GHz. Which source sent it wasn't checked, and no Gatso, VG-2, or Robot record has been seen, nor any bit 6 record in `82`. **How to answer:** enable MultaRadar in the band settings and log alert records at a known photo radar site, noting the site.
3. **Status byte bit 3 (`0x08`).** Set in some sessions, clear in others. **How to answer:** log `99` at idle, during an alert, with and without GPS fix, and after a power cycle.
4. **Why status bit 2 sometimes stays clear after a working mute.** **How to answer:** mute from a third-party client and from the official app on the same alert type, and log `99` and `9E` for both.
5. **What `AE`, `AD`, `AF`, and `8F` mean.** The official app sends `AE` after alerts end and `AD` near the end of some alerts. **Lead:** on the Max 3, `8F` was `2F 03 7F 7B 06 02`, and its two differences from the Max 4 match the app's Band Settings page (an RDR switch, no Ka Narrow 10), which supports `8F` as the supported band mask. **How to answer:** a capture of the official app with every tap and alert timed, so each frame lines up with an action.
7. **More than one bonded phone.** **How to answer:** bond two phones, then connect each in turn and note whether the first still works.
8. **Untested Escort models.** Max 360. **How to answer:** a scan for service `b5e22de9-31ee-42ab-be6a-9be0837aa344`, the `95` model reply, and one alert from the official app.
9. **Which reply answers which official app request.** After the login the app sends `99`, `AF`, `8C`, `95`, and `92` as requests, and the detector sends `85`, `AB`, `8F`, `9B`, and `97`. The pairing comes from request order only. **How to answer:** send each request alone with a 1 second gap and log the reply.
10. **Which detector does the official app follow when several are connected?** Pop-ups, mute, and `AE` went to one detector, the first one connected. **How to answer:** connect the Max 4 alone and trigger Ka and laser. Then connect the Max 4 first and a Cobra second and repeat, noting which alerts pop up.

### Escort messages with no captured example yet

The Escort page gives a real hex example for every message except these. Captured login bytes are left out on purpose and aren't listed.

- **`A6` connection delay request and its `A4` reply** (`F5 03 A4 05 00` was seen once and not kept). **How to answer:** send `F5 01 A6` after the login and log the reply.
- **`80` lockout and `81` unlock** on any Escort model but the Redline 360c. The Max 360 Mk II refused `80` with no GPS fix. Questions 23, 28, 37, 168, 179, and 181.
- **`AA` actual speed** and **`AD`** from the official app to an Escort model. Both are on the Cobra page. **How to answer:** a capture of the official app with a GPS fix, moving.
- **`F3` and `F4`** unknown setting replies. **How to answer:** send `F5 02 82 <n>` for a setting number the model lacks.
- **`9A`, `9B`, `A0`, `A8`, and `C0` requests** from public notes. Not tried.

## Escort Redline 360c

11. **Which way the `A9` arrow points.** r3 bits 5 and 6 and r4 look like arrow and rear strength on the Max 360c Mk II. **How to answer:** hold one K source in front, then behind, then to the side, 30 seconds each, and log r3 and r4 of each record.
12. **Are the extra Ka records receiver images?** **How to answer:** log one Ka source at several distances and count the records and their spacing.
13. **Lockout `80` and unlock `81` on the Redline 360c.** `80` and `81` work from the official app, see the Escort page. Still open: which record `81` acts on with several locked out, the detector's own buttons (question 148), and whether a lockout survives a power cycle. **How to answer:** with two K signals locked out, send `F5 01 81` and log which record gets bit 5 back. Then power cycle and check a stored lockout on the next pass.
15. **X-Band in the Redline 360c band block.** b0 bit 0 is X-Band by elimination only. The other labels are on the Escort page. **How to answer:** toggle X-Band on the Redline 360c in the official app and log the `85` write.
16. **What laser r0 means.** Values `00`, `01`, `02`, `09`, and `0A` seen, changing within one alert. **Lead:** on the Redline Ci 360c r0 was always `01` and r1 carried a gun ID, with values like `08` and `0A`. The Redline 360c's r0 values `09` and `0A` look like those. **How to answer:** fire known guns one at a time and log r0 for each. Then cover both laser lenses with opaque tape for 2 minutes and see whether the records stop.
17. **Does each mute button press send exactly one `80 01`?** **How to answer:** press the button once every 5 seconds for a minute, count the `80 01` frames, and note the screen.
18. **Cruise alert and over speed below the current value.** The official app sends `00` when stepping down. Seen on the Redline 360c, Max 4, Max 360c Mk II, RAD 490i, and RAD 700i. Does the Redline 360c accept, for example, `13 28` (40 mph) written directly after 50? **How to answer:** write it and read back `8A`.
20. **A third-party login on the Max 360c and Max 360c Mk II.** The Redline 360c is answered: third-party clients log in with no Escort account. These two share its layout, so they should work the same way. **How to answer:** connect with any non-official client, turn on notifications with a write request, send `F5 01 94`, answer the `A1`, and see if `F5 02 A3 00` arrives. A Redline 360c that has never been used with the official app would be a useful extra check, since ours had been.
21. **Which Device Information string is the detector firmware**, `2.1` or `8.43`. **How to answer:** compare with the version shown at power-on with MRK and MUTE held.

## Escort Max 360c Mk II

22. **Front and rear in r3 and r4.** **Lead:** the Max 360c Mk II's r4 value `2D` on a K alert fits two readings: full-byte strength 45, or five-bit strength 13 with bit 5 set as a flag. **Lead:** on the Max 360 Mk II, Ka records with arrow 0 carried r4 `3E` and `3C` (five-bit strength 30 and 28, bit 5 set) while a Ka source sat to the side, which fits the flag reading. What the flag means is open. **How to answer:** one Ka or K source in front, then behind, 30 seconds each, with times, logging every `A9` record. For a record like `2D`, keep its r3 partner byte, and film the arrow and meter in sync.
23. **Mute, unmute, and lockout.** **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`. Lockout as for the Redline 360c.
24. **Laser records.** **How to answer:** a laser gun, logging `A9`, and check whether r0 behaves as on the Redline 360c.
25. **Setting writes.** The map matches the Redline 360c's by `82` reads only. **How to answer:** change one setting in the official app and log the `83` write and `8A` echo.

## Escort Max 360 Mk II

168. **What `84` carries with a GPS fix.** With no fix, `80` was refused with `F5 02 84 01`. **How to answer:** with a fix, send `80` on a live K and log the reply and the band byte, and repeat with three top button presses.
169. **What `b5e22dec` is for on the Max 360 Mk II.** The official app never writes it. **How to answer:** read its properties and descriptors only. Don't write to it.
170. **Do the K-Band Narrow bits still filter K here?** b3 bits 3 to 6 (`78`, on at factory) have no row on the Max 360 Mk II's Band Settings page, where the Redline 360c shows them as K-Band Narrow 1 to 4. **How to answer:** clear one at a time with a raw `85` write and watch a K source at the matching frequency. Write back the original block after.
171. **Bytes of Ka Narrow 7 to 10 on the Max 360c Mk II.** The UI sweep toggled all four under their labels, but the writes weren't decoded. They are expected to be b2 bit 6 and b3 bits 0 to 2, as on the Max 360 Mk II (Inferred). **How to answer:** toggle each once with the snoop log on and read the `85` writes.

## Escort Max 3

172. **What the RDR switch does.** The Max 3's Band Settings page has an RDR switch, b1 bit 0 of the band block, and the `8F` mask has the bit. No other Escort here has it. That it is a radar band or filter is Inferred. **How to answer:** toggle it with a known source nearby (Ka, K, X, and any photo radar source) and see which alerts change. Read the manufacturer's Max 3 manual for the name.
173. **Do the settings the app hides take writes on the Max 3?** Cruise (`13`) and Over Speed (`14`) take writes and are echoed. Still open: writes to `0E`, `0F`, `10`, `15`, `16`, `17`, and `1A`, and why the app hid nine rows in one session and showed them in another with the same firmware. **How to answer:** toggle each once in the official app with the snoop log on.
174. **What b3 bit 6 of the band block does on the Max 3.** b3 is `79` at factory and read `39` on the same unit before the reset. The app has no switch for bit 6. **How to answer:** clear and set it with a raw `85` write and watch a K source. Write back the original block after.
179. **Lockout and X on the Max 3.** `80` and `81` were never sent from the app, and no X alert was captured. **How to answer:** with a GPS fix, send `F5 01 80` on a live K and log the reply and the band byte. Log one X source.

## Escort Max 360c

180. **Does the Max 360c pair with Secure Connections when the phone asks for it?** The phone in our capture did not ask, so the pairing was LE Legacy Just Works, and the detector's own response had the SC bit set. **How to answer:** pair from a phone that asks for Secure Connections and read the pairing exchange.
181. **Lockout and unlock on the Max 360c.** `80` and `81` were never sent from the app. The Max 360 Mk II refused `80` with `84 01` with no GPS fix. **How to answer:** with a GPS fix, send `F5 01 80` on a live K and log the reply and the band byte, then `F5 01 81`.
182. **Front and side arrows on the Max 360c.** Every K and Ka shot came from the rear, so only arrow 2 (and 0 in the first records) was seen. **How to answer:** hold one Ka source in front, then to the side, 30 seconds each, and log r3 bits 5 and 6.

## Escort Redline Ci 360c

Everything here comes from a third-party iPhone client. The official app with the Ci hasn't been captured yet. The [Redline Ci 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511) documents physical arrows ([page 23](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=23)) and GPS filtering ([page 30](https://cdn.shopify.com/s/files/1/1935/1881/files/AW-1210090-1A-REDLINE_Ci_WEB_MANUAL_NA_121824.pdf?v=1748624511#page=30)).

122. **Gun names for laser r1.** `08`, `16`, `18`, `1E`, and `20` are named by shot order only. **How to answer:** shoot each tester button and a real gun twice, 30 s apart, and film the name the Ci shows, with a clock in frame.
123. **Why one first frame had r1 `0A`.** The next 14 frames of the same real LTI TruSpeed S shot had `08`. **How to answer:** several real LTI TruSpeed S shots from a cold start, logging the first frame of each.
124. **Which b4 bit is MultaRadar CD and which is CT on the Ci.** Both were turned on together. **How to answer:** turn on one at a time on the keypad and log the `8C` push after each.
125. **Does the Ci report jamming, the disarm pop-up, or Shift 4 s ending?** Two Shift-mode laser frames matched Receive mode byte for byte, and status stayed `0B`. The rest fell in link drops. **How to answer:** in Shift and then Shift 4 s, shoot 10 s with the phone next to the Ci, tap the disarm pop-up, and log every frame.
126. **What `A6 01` asks for, and what `A9` does with Metric.** `01` as limit only is Inferred. **How to answer:** set Units `0E` to `01` on the keypad, send `A9 23 00`, and note whether the Ci shows 35 or 56. Turn setting `17` off and on and look for a new `A6` value.
127. **Why the link drops.** The link ends in CBError 6 after about 1 s of silence, parked too, and drops can come every few minutes. **How to answer:** compare the drop rate with the official app alone and with a third-party client alone, phone close to the Ci.
128. **Why replies were doubled in one session only.** **How to answer:** repeat a session with every other app's Bluetooth access turned off, and count `8B` replies per `82`.
129. **Does sensitivity decide whether locked-out records are sent?** They started 1 s after Auto changed to Highway, but the sources were also getting closer. **How to answer:** parked near a locked-out source, 2 minutes in each sensitivity mode, with each change noted.
150. **Why did the Ci send two X records at once?** It sent X at 10525 and 10511 MHz, both arrow 1, in seven frames in a row, next to a locked-out K. 10525 came first and lasted longer. One source or two, or a receiver image, I don't know. **How to answer:** one X source parked in front of the Ci for 60 s, then a second detector beside it, logging every `A9` record.
151. **Which sensitivity names go with `01` and `06` on the Ci?** Stepping from Highway round to Highway pushed `00`, `01`, `06`, `05`. `00` Auto and `05` Highway are Verified. `01` AutoNoX and `06` AutoLoK come from the Redline 360c map, Inferred. **How to answer:** step one value at a time on the keypad and film the Ci's screen with a clock in frame next to the log.
152. **What ends a mute from the Ci's own button?** Status went `0B` to `0F` on the press, held through a 12.6 s all clear, and went back to `0B` 7.3 s after the alerts cleared once and 22.6 s after the other time. **How to answer:** mute one alert, let it clear, and log `99` for 60 s. Repeat with a new alert arriving 5, 15, and 30 s after the clear.

## Escort MaxCam 360c

26. **Does `9E 00` unmute?** **How to answer:** mute a live alert with `F5 02 9E 01`, send `F5 02 9E 00`, and listen.
27. **Direction.** The MaxCam 360c shows arrows, but none has been seen in its Bluetooth messages. Only a few of its `82` records have been captured, none from a known rear or side source. Do r3 bits 5 and 6 change with direction, does it ever switch to `A9`, or is the arrow in another message? **Lead:** the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=9) documents arrows and front and rear meters, so the detector knows direction. **How to answer:** rear and side sources, logging every alert frame.
28. **Lockout `80` and unlock `81`.** **Lead:** the [MaxCam 360c manual](https://cdn.shopify.com/s/files/1/1935/1881/files/ESCORT_MAXCAM_360c_WEB_MANUAL.pdf?v=1651263457#page=13) documents a native TrueLock GPS filter with lockout and unlock from the mute button. Whether a client can reach it over BLE is a separate question. **How to answer:** as for the Redline 360c.
29. **MaxCam 360c camera settings.** The dash cam service carries the M2's `AA 55` channel, see Dash cam on the Escort page. Still open: the camera setting names, and the `1F` reply. **How to answer:** a capture of the official app while changing each camera setting.
30. **Do speed updates stop the link drops?** **How to answer:** send `A9`, `AA`, and `AB` like the official app does and time the session.
31. **MaxCam 360c setting names.** The numbers and allowed lists are on the Escort page. The names come from the Max 360c Mk II and are Inferred. **How to answer:** a settings sweep of the MaxCam 360c in the official app.
32. **A K and an X alert record.** **How to answer:** a door opener or a K and X source, logging `82`.
136. **Does the MaxCam 360c need encryption at all?** The official app logged in and read everything on an unencrypted link after the pairing was refused. Whether a third-party client can skip pairing too, and whether alerts and writes work unencrypted, I don't know yet. **How to answer:** connect without pairing from a test client, log in, write one setting, and wait for an alert.
137. **MaxCam 360c Interface Mode `23`.** Its `8B` list is `00 01`, where the Max 360c Mk II allows `01 02`. What `00` and `01` are called on the MaxCam 360c I don't know yet. **How to answer:** toggle Interface Mode in the official app with the snoop log on.

## Escort Max 4

33. **What the non-`F5` notifications are.** 9 to 19 bytes after the login bursts, and 9 bytes right after each combined `99` status frame, different each time. **How to answer:** log raw notifications from a third-party client and check whether the bytes repeat, keep a fixed size, or change with the frame before them.
34. **What `b5e22dec` is for.** The official app doesn't use it. **How to answer:** read its properties and descriptors only. Don't write to it.
36. **An X record.** **How to answer:** an X source, logging `82`.
37. **Mute, unmute, and lockout.** The official app never sent `9E` to the Max 4. **How to answer:** on a live alert send `F5 02 9E 01`, then `F5 02 9E 00`, and log `9E` and `99`. Lockout as for the Redline 360c.
38. **Why does the Max 4 re-challenge a third-party client every 7.5 seconds?** With the official app it sends no `A1` after the login. **How to answer:** compare what the two clients send in the first seconds after `A3 00`.

## Cobra RAD 700i

41. **Does lockout need a GPS fix?** **Lead:** an `84` acknowledgment without a persistent lockout on the return pass is too weak to call a stored GPS point. A clear bit 5 can also come from Quiet Drive. **How to answer:** with Quiet Drive off, send `80` with and without a fix, and check band byte bit 5 on the next pass.
42. **What `6F` means in `84 6F` and `86 6F`.** **How to answer:** lock out and unlock on several bands and positions, and see if the byte ever changes.
43. **Band byte bit 5 on laser with Quiet Drive off.** **How to answer:** a laser alert with Quiet Drive off, logging the band byte.
44. **What the RAD 700i menu shows after a b4 `04` write.** The detector stores b4 `02` as `06` and `04` as `00`. Whether its own MultaRadar menu item agrees I don't know yet. **How to answer:** write b4 `02`, check the menu, write `04`, check the menu.
45. **Photo radar.** Does the RAD 700i alert on MultaRadar, and how does it look? **How to answer:** log records at a known photo radar site with MultaRadar on.
46. **Is the volume dial position reported?** **How to answer:** turn the dial and log `8A` and `99`.
47. **What `8A F7 F4` means**, sent after a button press with no alert. **How to answer:** press each button with no alert and log what follows.
48. **Why it sometimes stops advertising after a client loses power.** **How to answer:** cut a client's power mid-session and log the Cobra's adverts from a second scanner.

## Cobra RAD 490i

49. **Does the link need bonding?** The official app connected and logged in with no pairing. **How to answer:** from a client with no bond, turn on notifications on `b5e22deb` and send `F5 01 94`.
50. **Do other Cobra models send family byte `00`, `02`, or `03`?** The RAD 700i sends `03`, the RAD 490i and RAD 480i `00`, the DualPro 360 `02`. **How to answer:** the `95` reply from any other Cobra model.
51. **GPS and lockout.** `97` answers `81 00`. **Lead:** Cobra's [RAD 490i support page](https://support.cobra.com/support/solutions/articles/47001286583-cobra-rad490i) says Auto mode uses the phone's GPS. That fits `81 00`. It doesn't mention lockouts. **How to answer:** with the official app connected and location on, send `F5 01 80` on a live alert, then check band byte bit 5 on a return pass. Keep native lockout open until a return shows it held.
52. **Does `9E 00` unmute?** With auto mute on, status bit 2 stays set until the alert ends, so the link can't show it. **How to answer:** set auto mute off (`07` = `00`), mute then unmute in one long Ka alert, listen, and log `99`.
53. **Cruise Alert and Over Speed Alert stepping on the RAD 490i.** Only On (`14`, 20 mph) and Off (`00`) were tried here. **Lead:** on the RAD 700i Over Speed Alert stepped from 20 to 160 in steps of 5, each echoed. **How to answer:** step each up and down in the official app, log every `83` write, then write one mph value directly and read back `8A`.
54. **What `A6 03` means**, sent after the login where Escort models send `A6 01`. **How to answer:** log what follows `A6 03` with and without sending `A9` and `AB` once a second.
55. **An X record.** **How to answer:** an X source with X band on, logging `82`.
56. **Why it refuses a client after a client-side drop, and what clears it.** **How to answer:** drop the link from a client, then try a fresh random address, a second central, and a detector power cycle, in that order, noting which one connects.
57. **No write for a Voice off tap.** Voice Off writes `0A 00` and the `8A` echo confirms it (Verified, see the Cobra page). What's left: in one session the official app sent nothing when Voice was turned off. The app re-sends unchanged values elsewhere, so "it was already off" isn't a sure answer. **How to answer:** note the starting Voice state, read `84 00` fresh, then toggle Voice in the app with a screen recording and log the `83` writes.

### Cobra messages with no captured example yet

The Cobra page gives a real hex example for every message except these. Captured login bytes are left out on purpose and aren't listed.

- **An X record in `82`.** Question 55.
- **A photo radar record in `82`** (band byte bit 6). Question 45 and shared question 2.
- **`80` lockout on the RAD 490i**, and its reply. Question 51.

## Escort M2 dash cam (not a detector)

58. **Does the link need bonding?** The official app used it with no pairing. **How to answer:** from a client with no bond, read Device Information and turn on notifications on `b5e22df8`.
59. **Setting `0x21` bits and setting `0x22`.** **How to answer:** find the matching screens in the official app, change them one at a time, and log the `0A` writes.
60. **Value `0` for refresh rate, clip length, and resolution, and watermark bit `0x01`.** Offered but never written. **How to answer:** read `08` for each, then look for an app option that writes `0`.
61. **Speed units, GPS, and coordinate format encodings.** Matched by tap order only. **How to answer:** change each one alone and check the camera's screen or a recorded clip.
62. **SD card replies.** The middle byte of `12` and the `14` status values. **How to answer:** log `12` and `14` with no card, a full card, and a fresh card.
63. **What `06` returns** (`01 02 04`). **How to answer:** compare on a second M2 or after a firmware update.
64. **Why it advertises the Cobra service id.** Clients only need to filter it out. **How to answer:** scan other Escort cameras and see if they do the same.
101. **The first word of a type `1` allowed values reply.** Volume sent `1, 25, 25, 100` and auto shut off `1, 1, 1, 24`. **How to answer:** read `08` for every range setting and see if the first word ever differs from `1`.

Every M2 message on the page has a captured example. The `13` format request, driver ID text, and Wi-Fi details are withheld on purpose.

## Uniden R4, R4w, R8, R8w, R9w

65. **Band strings for X, POP, MRCT, and Gatso.** `K`, `KA`, `LASER`, and `MRCD` (on an R8w) have been seen. **How to answer:** an X or POP source, or a drive past a photo radar site with those bands on, logging alert slots.
66. **A live red-light camera warning.** **How to answer:** drive past a known red-light camera with GPS on and log telemetry.
67. **Telemetry fields 5 and 6**, and confirmation of fields 3 and 4. **Lead:** on our R8, field 6 was `D` only during the 13 seconds Dim was set to Auto and `N` with every other Dim value. Seen once. Field 4 read `0` in the first telemetry after most settings writes. **How to answer:** log telemetry with and without a GPS fix, at low supply voltage, and over the speed alert. For field 6, set Dim to Auto and back a few times on an R8 and an R4 and log telemetry.
68. **km/h speed and altitude units.** **Lead:** the [R9w manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=46) shows altitude in feet with mph and meters with km/h on the screen. Whether telemetry field 2 follows is open. **How to answer:** switch units in the menu and log telemetry while moving. For altitude, compare at one fixed spot in each unit, and skip readings right after the GPS fix arrives.
69. **Raw signal scale (field 4).** **How to answer:** log one source at several known distances.
71. **Mute state `4`, and what separates `5` from `3`.** **Lead:** the R9w manual documents learned lockouts, Auto Mute Memory ([page 41](https://uniden.info/download/ompdf/R9Wom.pdf#page=41)), and saved Mute Memory ([page 45](https://uniden.info/download/ompdf/R9Wom.pdf#page=45)). **How to answer:** a raw capture of a returning learned lockout and a returning manual lockout. **Capture wanted (R9w):** for a previously recorded event, keep every original slot, idle ones too. For each slot keep whether field 8 is present and what it holds, frequency, strength, direction, and mute value, all on one relative clock. Say whether the lockout existed before the pass or was saved during it: a `1` to `3` change on a return can happen with no new save.
72. **MRCD lockout.** **How to answer:** `BTreqMMEM:1,<f>` on a live MRCD alert, logging the reply.
73. **Does any R8w firmware send `RDrptMUTE` or `RDrptMMEM`?** The R4 (UI firmware 143) and R8 (UI firmware 145) send them. The R4w, R8w, and R9w send `BTdnGDEND`, and the R4w and R9w send `BTdnSDEND`. **How to answer:** the `0x2A26` and `0x2A28` strings plus the reply to a mute and a lockout on an R8w.
74. **The rest of Settings 1.** The R8w rows still open are in question 105. The R9w direction bars are open too. **How to answer:** as for question 105.
75. **Settings 2.** All `ff` on the R8w and R4w. **How to answer:** read it on an R9w, R4, and R8.
76. **POI record format on real data.** **How to answer:** read POI near a known camera and compare with the documented layout. Share only the layout, never the records.
78. **The original R9 (non-W).** **How to answer:** a scan, the `0x2A26` string, and one alert.
80. **Lockout on the R4 with a GPS fix, lockout on the R8w, and jammer control on the R8.** Mute, unmute, and the other lockouts are on the Uniden page. Still open: an R4 lockout with a GPS fix, any lockout on the R8w, and `BTreqMUTE:4` and `:3` on an R8 with jammers. **How to answer:** send each command on a live alert and log the reply and field 7.
81. **R9w duplicates in raw form.** **Why they happen is answered:** per my hands-on use, the R9w treats its front and rear antennas as separate detectors, so a close signal shows up as more than one record and a distant one may show up once. See the Uniden page. What's still open is the raw mapping below. **Lead:** the [R9w manual](https://uniden.info/download/ompdf/R9Wom.pdf#page=45) deletes a saved mute by front, rear, or both. That alone can't show which slot group belongs to which antenna. **How to answer:** one K source in front, logging raw alert packets with a lockout set, so both groups and their mute states show. **Capture wanted:** the same slot-by-slot record as question 71, for one single source and for one known close pair, to test the 1 MHz merge rule. Keep the direction with every observation.
82. **Do the R4w and R9w use the same setting offsets as the R8w?** The R4 and R8 do, Verified. **Lead:** the official app wrote `BTreqSETC:87` to an R4w and got `BTdnSDSTR:1`. **How to answer:** a snoop log of the official app changing a few settings on each, matched to the Settings 1 notification.
105. **R8w settings not written yet.** K Block2 Filter Operate Mode (index 145), Auto Mute Memory, Limit Speed (only `100` over `100` written), Backlight, GMT, DST, Low Battery Voltage Warning, Vehicle Battery Saver, Self Test, Laser Gun ID, and Laser Gun ID Voice. Also open: the value format of the filter frequency indices, the Ka filter mode codes past `1` Weak (and the R8w menu's -P item), and what indices 182 to 207 and bytes 198 to 227 hold. Index 0 is question 133. **Lead:** the R4 and R8 give Verified indices and values for most of these rows, so on the R8w they are Inferred until written there. **Lead:** Speed Unit km/h converted byte 90 from 100 to 160 and mph put it back, so byte 90 holds Limit Speed in the current unit. Inferred until index 90 is written with a new value. **How to answer:** a snoop log of the official app while changing each open row one value at a time, then match each `BTreqSETC` to the Settings 1 notification after it.
106. **Which Device Information UUID holds which version string on the R8w.** On the R4 and R8, `0x2A26` reads `NA/NA/NA/NA/NA/NA/NA/NA` and `0x2A28` holds the model and module versions. The R8w gave `R8W/144/...` and `REV/0/0/999/999/0/0/0/0/0/999/999/0/999/999/999`, and the official app showed "H/W Rev: 0. 0. 0". **How to answer:** a capture that includes service discovery, or a read of `0x2A26`, `0x2A27`, and `0x2A28` by UUID.
107. **Does `BTdnSDSTR` ever carry `0`?** It has been `1` after every `BTreqSETC` on an R8w. **How to answer:** send `BTreqSETC` with a value outside a setting's range, such as `BTreqSETC:65=9` on Scan Icon, and log the replies. Restore it after.
108. **How a Uniden reports no jammers connected.** On an R8w, in one read the jammer bytes (21 to 27, 139, 140, 190 to 192) read `ff` while byte 20 read `01`. With jammers they held values. **Lead:** on an R8, after a power cycle with the jammers unplugged, module versions field 7 read `999`, Laser TP (byte 20) read `ff`, and byte 18 read `01`. With the jammers reseated field 7 read `124`, byte 20 `01`, and byte 18 `ff`. Seen once each. The same R8 has also read `000` in field 7 (question 140). **How to answer:** read Settings 1 and the firmware string with the jammers unplugged and again plugged in, and see whether field 7 (Laser I/F) changes.
109. **Do `BTreqMUTE:4` and `:3` change Laser TP Mode (byte 21) on the R8w and R4w?** On the R4 they do, see Jammer receive mode on the R4. **How to answer:** send each with Settings 1 subscribed and log the notification.
131. **When does R8 telemetry notify?** With the official app subscribed, an R8 on UI firmware 145 notifies about once a second. One earlier session saw none. What's left is the third-party client case. **How to answer:** subscribe to telemetry from a third-party client and from the official app on the same R8, and count notifications for a minute each.
133. **What index 0 is.** The official app writes `BTreqSETC:0=0` and later `0=1` with no menu change, on the R8w, R4, and R8. Byte 0 reads `01` at rest and is stored on the detector. **Lead:** on the R8w every Basic tab change came after a `0=0` and every Expert tab change after a `0=1`, so it may be the app's tab. No tab tap was timed. **How to answer:** tap Basic, wait 10 s, tap Expert, with the snoop log on and the taps timed.
140. **Why the R8's module versions changed.** One R8 read `R8/145/113/126/107/20261110/116/124/113` in one session and `R8/145/113/126/107/20261110/999/000/113` in a later one. Settings 1 was the same in both except byte 0. Fields 6 and 7 are Keypad and Laser I/F on the R8w. **Lead:** after a power cycle with the jammers unplugged it read `.../999/999/113`. **How to answer:** read `0x2A28` at each connect for a few days, noting any power cycle, firmware update, or accessory change, and compare with the app's Firmware Updates screen.
141. **Does Rear K Mute Mode set mute state `2`?** Parked with Rear K Mute Mode On, an R8 sent K alerts from the rear that went from `1` to `2` within a second with no app command, while side frames were mostly `1`. With it Off (`BTreqSETC:79=0`), rear K frames with no app mute stayed `1`. The detector's screen wasn't recorded. **How to answer:** a rear K source with Rear K Mute Mode On, then Off, logging field 7 and noting what the screen shows.
142. **Do the R4's jammers jam with Laser TP Off?** With Laser TP Off, one R4 laser shot came in as `1,02,LASER,5,0,1,0,1` (jamming flag set) for 3 s and the next as `1,01,...`, with no field 8, the same timing as Pulse mode. Seen once. **How to answer:** with Laser TP Off, fire a 10 s burst and a second one 15 s later, note by ear whether the jammers jam, and log field 1.

143. **Does the R8 report its jammer link?** With Laser TP On on the R8's own menu and no working jammer link, a laser shot put "laser interface disconnected" on the R8's screen and gave no laser alert. Over Bluetooth there was no laser record, nothing on Response, and no telemetry change, just two `0&0&0&0` notifications with no alert before them, which fit the shots in time. Seen once. **How to answer:** with the snoop log on, fire one shot at a timed moment with Laser TP On and the jammers unplugged, then again with them plugged in and working, and compare Alerts, Response, telemetry, and Settings 1.
144. **R8 Settings 1 byte 18, and byte 20 reading `ff`.** After a power cycle with the jammers unplugged, an R8's byte 18 went from `ff` to `01` and byte 20 (Laser TP) from `00` to `ff`. With the jammers reseated, byte 18 read `ff` and byte 20 `01`. So bytes 18 and 20 may follow the jammer link. Seen once. Byte 18 is `ff` on the R8w and isn't in the map. **How to answer:** read Settings 1 after power cycles with the jammers plugged in and unplugged, and see whether bytes 18 and 20 follow the jammers.

145. **When does the R4 put `-1` in field 8 for a shot in receive mode?** A shot right after switching to Receive came in as `1,01,LASER,5,0,1,0,1,0`, field 8 `0`, and the R4 reported the switch (`RDrptMUTE:4=1`, Settings 1 byte 21 `02`) 5 s later. Other records show `-1` after a switch. Whether the switch simply hadn't taken effect yet, I don't know. **How to answer:** switch to Receive, wait for `RDrptMUTE:4=1` and the Settings 1 notification, then fire and read field 8.
146. **Can an R4 or R8 laser record say which jammer head saw the laser?** With TP1 set to Front Rx and TP2 to Rear Rx, shots at each head gave identical field 6 and field 8 (`0`), and Response `15005991` stayed `00 00`. R-Tach shows no direction either. Not in anything we captured. **How to answer:** the same two-head test on an R8, and a test with two heads hit at once.

147. **Which jammer rows does the R8 app show?** With jammers connected and Laser TP Mode Constant, the app listed Laser Gun ID, Laser Gun ID Voice, Laser TP, Laser TP Mode, Laser TP1 to TP6, and both button Rx Mode rows. It listed no Laser Pulse Mode On or Off Time Set and no Laser Rx Mode Tone, though bytes 139, 140, and 192 held values (`01`, `00`, `04`). The R4 app shows all three. **How to answer:** set Laser TP Mode to Pulse in the R8 app, screenshot the whole Laser section, and write each row that shows up once with the snoop log on.

148. **What does the Redline 360c send when a lockout or unlock is made with its own mute button?** The official app's lock outs and unlocks (`F5 01 80` and `F5 01 81`) got no reply frame and showed only in the alert records. Whether the detector sends an `80 01` button event or a status change for its own button isn't captured. **Lead:** on the Redline Ci 360c, an unlock with its own button sent `80 01` for each of two presses, the phone sent nothing, and the band byte got bit 5 back 0.30 s after the second press. Status stayed `0B`. **How to answer:** lock out and unlock a live K with the detector's own button, logging every frame.

149. **What does the R8 do when a lockout is made with its own mute button?** Not captured. The R4w's own-button lockout showed only as field 7 changing `6` to `3` to `6`. **How to answer:** lock out and unlock a live K with the R8's own button, logging the alert records and Response.

### Uniden settings file

184. **Unlisted values in the R8w and R8 settings files.** Values not listed on the [settings file page](uniden/SETTINGS-FILE.md) are open. **How to answer:** pick the value in Uniden's software, save, and compare the two files.
185. **Six bytes in the R8w settings file** (`0x1C`, `0x2D`, `0x50`, `0x52`, `0x56`, `0x57`). They can change after a factory reset, and opening a file leaves them alone. **How to answer:** change settings on the detector that the software doesn't show, then save again and compare.
186. **Does a built file load on other firmware versions?** It does on the versions listed on the [settings file page](uniden/SETTINGS-FILE.md). **How to answer:** store a built file, read the detector back, and compare byte for byte.
190. **Why do K filter levels read differently in City mode?** Uniden's software shows a lower level for the same stored number when Detection Mode is City, on the R4w, R8, and R7. **How to answer:** store a file with K Block1 at Level 3.0 and City on, then read the level in the detector's own menu.
191. **Laser jammer settings in the files of other models.** Mapped on the R4w. The R4 looks the same. The software keeps the detector's own values on the R8 and R8w too. Which bits hold which setting on the R8 and R8w? **How to answer:** connect jammers, change one setting in the detector's menu at a time, and compare saved files.
189. **Does the software check the model code in a settings file?** Not tested. **How to answer:** open a file from one model with another model connected and see whether the software refuses it. Don't store it.
192. **Does the R3 or R7 check a firmware block before running it?** No whole-file checksum was found, but the detector could check each block another way. **How to answer:** the detector's update replies while it takes a file with one changed camera record.
193. **What are the category values in the camera records?** They are 1 or 2 in stock files. **How to answer:** compare the alerts for two known cameras with different values.

### Uniden messages with no captured example yet

- **`SPEEDCAM` in telemetry field 1.** Question 66.
- **`BTreqUMRK`.** Not tried.

## Radenso DS1

83. **Why do DS1 alerts notify for some clients and not others?** Radenso's app got alert notifications about five a second, after enabling notify on four characteristics. A third-party display that subscribed to Response, then Settings 1, then Alerts got none and had to poll. A third-party iPhone client got them after notify writes on Settings 1, POI, Alerts, and Response, in that order, so Response last. So the order alone isn't it. The app's MTU request of 256 is one lead. **How to answer:** a snoop log of a third-party client that copies the app's MTU request and its exact notify writes, in order, and logs whether alerts notify.
85. **Does low speed mute explain the self-muting?** **How to answer:** write `0` to byte 3, hold a steady alert, and log field 7.
86. **Display color byte 30.** One unit read Red while its screen looked Blue. **How to answer:** change the display color in the menu and diff Settings 1.
89. **Bytes 64 and 66, and the units of lockout limit and red-light auto mute.** **Lead:** the [DS1 manual](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=8) gives the lockout radius as No Limit, 50, 100, 150, or 200 miles, and [page 9](https://cdn.shopify.com/s/files/1/0181/3771/files/Radenso_DS1_User_Manual_v1.2.pdf#page=9) gives red-light auto mute as Off, 55 to 70 mph in steps of 5, or 90 to 110 km/h in steps of 10. That settles the display units. The [Radenso Nexus source](https://github.com/nolimits-enterprises/RadensoNexus/blob/e04a49cbef5914ad6d0e56f7930687170752b9f6/app/src/main/java/com/noLimits/TheiaNexus/DS1cam.java) writes the speed itself in both modes but labels both mph. The stored scale on a real DS1 and bytes 64 and 66 are still open. **How to answer:** one-change diffs from the DS1 menu, in mph and in km/h.
90. **Pairing-mode advertising marker.** **How to answer:** a scan while the DS1 is in pairing mode.
91. **DS1 telemetry voltage and camera warnings.** With a fix, telemetry read `00.0&0&NE,2,314,C&0&16`. Voltage still read `00.0`, and no camera warning has been seen. **How to answer:** log telemetry while driving past a known camera, and once with a meter on the DS1's power lead.
92. **Photo radar alerts (MRCD, Gatso).** **How to answer:** enable both and log alerts at a known site.
93. **Why polled reads stall.** **How to answer:** poll one characteristic at a time with no overlap and time how long it runs.
103. **Does DS1 Settings 1 notify on a menu change?** Two 81-byte values 0.4 s apart differed only at byte 65 (volume 2 to 1), but how the volume was changed isn't known. A third-party display with notify on for Settings 1 got no notification after `BTreqSETC:69=1` and saw the change on a read. That display also got no alert notifications (question 83), so its subscription may be the problem. **How to answer:** subscribe to Settings 1, change the volume on the DS1's own menu, and log any notification.

153. **Can the DS1 lock out Ka with lockout bands set to K and X?** Ka lockouts worked after `BTreqSETC:69=1` (all bands). None was tried with byte 69 at `0` first. Radenso's app names `0` "K and X only". **How to answer:** with byte 69 at `0` and a GPS fix, send `BTreqMMEM:1,<f>` on a Ka alert and double press the mute button, and log field 7 for both.
154. **How close must the `BTreqMMEM` frequency be?** A Ka reading 34.676 GHz was locked and unlocked with `34677`. One unlock with `24153`, sent 2 s after a lock with `24154`, left the slot at `3`, but the timing overlapped. Radenso's app has a lockout window setting at byte 75 (10, 15, or 20 MHz), Inferred. **How to answer:** lock with the exact code, then unlock with codes 2, 5, 10, and 20 MHz away, one at a time, waiting 10 s between, and repeat with byte 75 at each value.
155. **Why did an announced auto lockout not apply?** The DS1 said it had auto locked a K at 24.113 GHz, but kept alerting, and every read for 46 s was field 7 `1`, never `4`. Seen once. **How to answer:** let the DS1 learn the same source again with the screen recorded, and log field 7 through the announcement.
164. **Can a client read the stored lockouts?** Nothing on Bluetooth showed a stored lockout while no signal was present. Field 7 is the only sign, and only during an alert. **How to answer:** diff Settings 1, Settings 2, and POI before and after a lockout and after deleting it, and log the Response characteristic during both.
166. **Why did the DS1 answer mute writes to one client and not another?** A third-party iPhone client got `RDrespACK` and `RDrptMUTE:<arg>=1` on Response after every `BTreqMUTE` write. A third-party display with Response subscribed got no reply text. Same DS1 and firmware. Differences that may matter: iOS vs the display's stack, notify order, and how the Response subscription was made. **How to answer:** from one client, send `BTreqMUTE:1` with Response subscribed first, then last, and log Response both times.

### Radenso DS1 messages with no captured example yet

- **`RDrespNAK`.** `RDrespACK` and `RDrptMUTE` came to one client after mute writes, see question 166. No refusal has been seen. **How to answer:** send a command the DS1 should refuse, such as `BTreqSETC:65=99`, with Response subscribed, and log anything that comes back. Restore it after.

## Valentine One Gen2

94. **A real photo radar alert row.** **How to answer:** enable the photo types in the user bytes, drive past a known photo radar site, and log `0x43` rows.
95. **`reqMuteOff` against Logic and Auto Mute on 4.1039.** The spec's answer is under Mute on the Valentine One page, Documented by the manufacturer. **Hardware check still wanted:** unmute a Logic-muted K alert, then bring in an overlapping second alert, and log the display mute bits. Repeat with Auto Mute.
96. **User byte writes from a client's own code.** **How to answer:** read the six user bytes, flip one bit, write all six back, read again, then restore.
97. **Battery voltage reply scale.** The spec's answer is on the Valentine One page: volts = first byte + second byte / 10, Documented by the manufacturer. **Hardware check still wanted:** send `reqBatteryVoltage`, log the `63` reply, and compare with a meter at the V1's connector.
98. **Long characteristics on the built-in radio.** **How to answer:** send a request whose reply needs the long characteristic and log it.
99. **Does the built-in radio answer its own version request?** **How to answer:** send `reqVersion` addressed to the radio's device ID and log the reply.
104. **Does the V1 echo `reqMuteOn` and `reqMuteOff`?** It echoed `reqVersion` and `reqStartAlertData`. A display sent the mute requests many times, but no echo was logged. **How to answer:** log every raw notification for 2 seconds after a mute request.

### Valentine One messages with no captured example yet

The page has real frames for `01`, `41`, `02`, `31`, and `43`, and the request echo.

- **`34` reqMuteOn and `35` reqMuteOff** on the Gen2. Sent, but the bytes weren't logged. Question 104. The Gen1 page has a captured `34`.
- **`36` reqChangeMode** on the Gen2. The Gen1 page has captured frames. **How to answer:** change mode from a client and log the request and the next display packet.
- **`42` reqStopAlertData.**
- **`11` reqUserBytes, `12` respUserBytes, and `13` reqWriteUserBytes** on the Gen2. The Gen1 page has captured `12` and `13` frames. Question 96.
- **`62` reqBatteryVoltage and `63` respBatteryVoltage.** A display sent `62` many times and logged no `63`. The scale is documented, the capture is still wanted. Question 97.

## Valentine One Gen1 through a V1connection LE

Everything here comes from one Gen1 (V3.8945) through V1connection.

156. **Why didn't the V1C LE advertise at first?** For 10 minutes the module plugged into the Gen1 gave no scan hits. After it was moved to a Gen2 and back, it advertised and worked. **How to answer:** power the Gen1 with the module plugged in, then plug the module into a powered Gen1, and scan for 2 minutes each, noting the module's light.
157. **Who do `43` alert rows go to?** They went to `D6` (the app, ID 6) in two sessions and to `D4` in a third, though the app still sent as ID 6. The Gen2 sent them to `D8`. **How to answer:** log a session where a client sends `reqStartAlertData` as ID 4, then one as ID 6, and note the destination of the rows.
158. **What aux0 bits 1 and 2 mean on the Gen1.** Bit 2 was set in every display packet except 42 right after power up, which read `3B` (bits 0, 1, 3, 4, and 5). Bit 3 was clear only while the main display was off. **How to answer:** log display data through a power up, a main display off and on, and a volume change.
165. **Does the V1C LE need pairing, and which service does it advertise?** The log has the ESP frames but not the advertising or the GATT discovery. **How to answer:** scan for the module, note its advertised services, connect from a client with no bond, and log every security prompt.
167. **Does a Gen1 answer the volume request?** V1connection sent no `37` to the Gen1, and a third-party display's log doesn't settle whether a reply came. **How to answer:** send `reqCurrentVolume` (`37`) to a Gen1 once the start-up busy frames stop, retry twice, and log every frame for 2 s after each.

### Valentine One Gen1 messages with no captured example yet

- **`35` reqMuteOff.** V1connection never sends it. A third-party display's `reqMuteOff` unmuted a Ka, but its bytes weren't logged. **How to answer:** send `AA DA E4 35 01 9E AB` from a client during a muted alert and log the next display packet.
- **`36` reqChangeMode `03` in Euro.** **How to answer:** send it in Euro and log the idle letter.

## TMG laser jammer

Everything here comes from one TMG control unit with no heads connected and its update light blinking red. If you own a TMG with heads, any capture helps.

159. **Does the TMG act on any command?** The control unit ignored every button frame, both slider writes, and `JMTR#` in two sessions and after a power cycle. No heads were connected, the update light blinked red, and the firmware was `JMGB240304`. Any of those could be the reason. **How to answer:** an Android HCI snoop log of TMG Defender Lite with heads connected and no update light, tapping each button once with the time noted, and saying what changed on the unit.
160. **Does the TMG send the laser alert frames in `tmg/PROTOCOL.md`, with those gun IDs?** Nothing but the banner and `C` came from it, but no laser was fired and no heads were connected. **How to answer:** the same log with heads connected while a laser gun or tester shoots the front and the rear.
161. **What do `JMTW#<n>` and `SLTW#<nn>` set, and does `JMTR#` ever get an answer?** Values seen: `JMTW#` 3, 6, 9, and `SLTW#` 30, 45, 60, 80, 90. **How to answer:** move each slider to its ends with heads connected, note the app's labels and units, and log any reply.
162. **What the `C` heartbeat means.** It came about once a second, sometimes with CR LF, and a bare CR LF came about every 40 s. **How to answer:** log it with heads connected, during laser, and in each mode, and see whether it ever changes.
163. **Is the PIN `1234` on every TMG, and can it be changed?** Ours accepted `1234` and refused `0000`. **How to answer:** a pairing attempt on a second unit, and a look through the app's settings for a PIN option.

## AntiLaser Priority (ALP)

Everything here comes from one ALP through a third-party iPhone client. The official ALP app hasn't been captured yet.

110. **Disarm and jam-to-kill.** Is there a frame that tells the ALP to stop jamming, or to jam to kill, and does the ALP confirm it? None was sent or seen. **How to answer:** an Android HCI snoop log of the official ALP app while you use each jamming control, parked, with the time of every tap noted.
111. **Jam states.** Only `dir` `06` (front) and `07` (rear) were seen, with the ALP in its normal state. Does laser seen while not jamming use another value? **How to answer:** turn jamming off in the official app, shoot once front and once rear, and log the `90` frames.
112. **Park mode.** Does the ALP report park mode, and can a client turn it on? **How to answer:** switch park mode on and off in the official app, parked, and log every frame for 10 s around each change.
113. **Settings.** What do `90 0D`, `92 0A 05`, `92 0A 16`, and `92 32` hold? `90 0D` and `92 0A 05` change between profiles A, B, and C. How does the official app read and write a setting? **How to answer:** change one profile setting at a time in the official app and diff the frames. A list of what differs between your A, B, and C profiles helps too.
114. **What `90 02 00 12` means.** It came at start up and once after each profile change, and `90 03` came back about 0.8 s later. **How to answer:** log it next to the ALP's own lights or display.
115. **Does the ALP need a bond?** No ATT security error was seen. **How to answer:** connect from a phone with no bond and log every security prompt.
116. **Several wrong PINs.** One wrong PIN was rejected in 81 ms, the link stayed up, and the right PIN 9.4 s later worked. Is there a lockout after more? **How to answer:** three to five wrong PINs in a row, parked, then the right one, with times.
117. **Version and identity frames.** What do `10 01 06`, `97 05`, and `9B 06` hold? **How to answer:** read the firmware version in the official app and compare. Don't publish the `9B 06` digits until we know they aren't a serial.
118. **What is in `9E 08`?** It stays constant while parked. **How to answer:** capture it at two parked places and while driving, and diff. Don't publish raw bytes until location is ruled out.
119. **Are `E0 01 00 61` and `04 05 09 12` needed?** **How to answer:** pause `E0 01` for 5, 10, and 30 s, and connect once without sending `04 05`.
120. **Front and rear at once.** What does the ALP send when both see laser? **How to answer:** two tester shots at the same time, front and rear.
121. **Real guns for the tester IDs.** Only the LTI TruSpeed S has been checked with a real gun. Do real ProLaser, Laser Atlanta, Stalker, and Marksman guns send `04`, `1F`, `12`, and `01`? **How to answer:** shoot each real gun once front and once rear and log the `90` frames.

### ALP messages with no captured example yet

- **PIN write and PIN reply.** Withheld on purpose, not missing.
- **`9B 06`, `97 05`, and `9E 08`.** Captured, but withheld until questions 117 and 118 are answered.
- **Any frame from the official ALP app.** **How to answer:** an Android HCI snoop log of the official app doing the same steps.
