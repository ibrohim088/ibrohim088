# StandBy for Samsung: findings and plan

## Checklist for 17.12.2026

1. [ ] You connect the Galaxy A56 over USB with USB debugging on.
2. [ ] You confirm the plan.
3. [ ] Claude starts stage 1: landscape working on the real phone.

Until then: no stage 1, no app code changes, no commits.

How to do step 1:
- Settings > About phone > Software information: tap **Build number** seven times.
- Settings > Developer options: turn on **USB debugging**. If it's greyed out, turn off **Auto Blocker** in Security and privacy.
- Connect the cable and accept the message on the phone.

## About this file

Written 16.12.2026. This is a plan only. No app code was changed and nothing was committed. Rounds 1 and 2 of the questions were answered on 16.12.2026.

Target phone: Samsung Galaxy A56 5G, 2340 x 1080, AMOLED. Landscape only.

## Auto-save

After every result, rewrite `project/standby.md` with the latest result automatically, without being asked. Create the file or folder if it is missing. Do not change any other files for this. "Latest answer" is replaced each time; the plan below it is kept and updated when a decision changes it.

## Latest answer (16.12.2026)

Round 2 is settled, and all seven decisions are now in the plan. Tomorrow's checklist is at the top of `project/standby.md`. I changed no other files, didn't touch the app code and didn't commit anything.

**Two small jobs you approved will wait until tomorrow:** updating the old spec (Q12) and putting `D:\android-project` in git (Q13). I'll do both after you confirm the plan and before stage 1, so every app change can be undone.

**Until then, the old rules are still in `project/CLAUDE.md`**, such as replying in Russian and not showing notifications. Where it disagrees with `standby.md`, follow `standby.md`.

If you start a new chat tomorrow, ask it to read `project/standby.md` first.

---

# The plan

## 1. Short answer

- **Why the app came out vertical:** `sensorLandscape` is already in `AndroidManifest.xml`, but it only covers `MainActivity`, and `MainActivity` is still the "Hello Android" template. The real StandBy screen is a screen saver (`DreamService`). Android shows it in its own hidden activity, which your manifest does not control.
- **Fix:** ask that hidden activity for landscape from code (section 3). It is one line. It still has to be tested on your phone.
- **Why it looks bad:** the app is a small dashboard, not a StandBy screen. Most text is 8-12 sp and the clock digits are only 28 sp. A template text style also breaks the line spacing.
- **Your old spec is restored:** `Standby.txt`, the rules, the check script and `standby_v2.html` are back in `project/`, copied from git commit `57cf87e`. They are not committed yet.

## 2. What I found

### Folders

| Folder | What is in it |
|---|---|
| `D:\android-project` | Current app, `com.ibrohim.standby`, Kotlin + Compose, minSdk 34, targetSdk 37. The last build (29.11.2026) includes all current code. Not in git. |
| `D:\android-project-old` | Same app, a few hours older: no landscape lock, no cards, only a clock and placeholders. Nothing to take from it except the bigger 44 sp digits. |
| `D:\android-sdk` | Platform 37.0, build-tools 36.0.0, one emulator image (Android 37, Google Play). No command-line tools. Enough to build. |
| `D:\android-studio` | Android Studio 2026.2.2 with its own Java 25 (`jbr`). `JAVA_HOME` is not set, so a terminal build must point to `D:\android-studio\jbr`. |

The only emulator starts in portrait. The PC has 8 GB of RAM and 0.7 GB was free when I checked, so the real phone is the better test device.

### Other sources

- The old spec, now restored to `project/`: `Standby.txt` (40 items), `CLAUDE.md`, 4 rule files, the `standby-android` skill, `check-rules.ps1`, `standby_v2.html`, and your Uzbek list of differences between the app and the HTML.
- The Antigravity chat of 28.11.2026: your own messages about what you want.

### State of the current app

| Part | State |
|---|---|
| Opening the app from its icon | "Hello Android!" |
| Page 1: clock | Real Tashkent time. Battery "84%" and "~28 min" are fake. |
| Page 1: weather | All fake. No `INTERNET` permission. |
| Page 1: tasks | Two fake tasks, lost when the screen closes. |
| Page 2 and page 3 | Only a line of text. |
| Settings, night mode, burn-in protection, uz/ru/en | Missing. |
| `ForceLandscape.kt` | Two copies, never called. |

`check-rules.ps1` reports 4 problems, but it misses most of them: it only sees `Text("...")` on one line. Russian text is hard-coded on about 15 lines.

## 3. The vertical screen

### Cause

1. Android creates the screen saver's activity itself and hard-codes its orientation as "unspecified" (`startDreamActivityInternal` in `ActivityTaskManagerService`). So it follows the phone, which normally means portrait.
2. `StandByDreamService.kt:48-52` sets `screenOrientation` on the window. Android reads that field only for windows that do not belong to an activity, so here it does nothing. Your notes say the same: "ishlamayapti".

### Fix, in this order

**A. Ask the host activity.** In `onAttachedToWindow()`, replacing the window attribute code:

```kotlin
(window.context as? Activity)?.requestedOrientation =
    ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
```

This uses only public API. I confirmed in the Android source that the window's context is that activity and that it accepts orientation requests. I have not run it on a phone, and Samsung can behave differently.

**B. If A fails on the phone:** wrap `StandByRoot` in one `ForceLandscape`, which draws the content rotated by 90°. It does not depend on the system. Downsides: the keyboard still opens in portrait, and the picture can be upside down if the phone lies on its other side.

**C. In both cases:** show `StandByRoot` in `MainActivity` too. The manifest lock works there, so the app icon always gives a landscape StandBy.

The Android 16/17 rule that ignores orientation locks applies only to large screens (600 dp and wider), so not to the A56.

## 4. How to make it look right

Agreed in rounds 1 and 2:

1. **One main thing per page.** Page 1 is for looking at from 1-2 metres: a huge clock, then one small line with the weekday, date, battery level and time until full. Weather joins that line in stage 5.
2. **Clock:** two big v2-style boxes for hours and minutes, with small orange seconds beside them that can be hidden in settings. The big digits take about half of the screen height. Nothing on page 1 is smaller than 14 sp.
3. **Details go to other pages later:** tasks and calendar, then music and notifications, then the map. Version 1 has only the clock page. Swiping and page dots come when a second page really exists.
4. **Remove the template theme:** purple colours, dynamic colour, the light parent theme, and `bodyLarge` (24 sp line height, 0.5 sp letter spacing), which every `Text` inherits.
5. **Keep from v2:** pure black, thin card borders, the accent colours, red night mode, soft digit change, settings button at the bottom right. Unlike v2, the settings and close buttons appear only for a few seconds after a tap, to avoid burn-in.
6. **Camera hole:** keep content away from it with the display cutout inset.
7. **Icons:** vector icons, no emoji.

Way of working that avoids the last failure: one page at a time, and after each step a screenshot from the real phone is compared with the prototype.

## 5. Where your documents disagreed, and what was decided

| Topic | One source | Another source | Decision |
|---|---|---|---|
| Notifications | `CLAUDE.md`: not needed | Your later messages and v2: just show them | Show them, read-only |
| Weather source | Rules: Open-Meteo only | v2: also Samsung and Google | Open-Meteo only |
| Task source | `Standby.txt`: Google Tasks or Room | v2: also Keep, Samsung Notes, Notion | Room first, Google Tasks later. Keep and Samsung Notes have no public API. |
| Layout | Skill: three columns on one screen | v2: pages with cards | Pages |
| Pixel shift | Spec: once a minute | v2: every 8 seconds | Once a minute |
| Clock blocks | `Standby.txt`: three large blocks | Three equal boxes make every digit about a third smaller | Two large boxes, small seconds |
| Night mode | `Standby.txt`: light sensor | v2: by time, 21:00-07:00 | By time, with Auto / On / Off. Light sensor later. |
| Settings button | v2: always visible | Burn-in risk on AMOLED | Shown for a few seconds after a tap |
| Reply language | `CLAUDE.md`: Russian | You also write in English and Uzbek | The language you write in |
| targetSdk | Spec: 36 | Project: 37 | 37 |
| Icon source | `rules/icons.md`: link not filled in | v2: Lucide | Lucide, saved as vector drawables |

Music needs no source switch: YouTube, Yandex Music and Telegram can all be read through Android media sessions, if the player publishes one. Samsung and Google calendars can both be read from the phone's calendar storage if they sync there.

## 6. Plan

Each stage ends with a check on the phone. The next stage starts only after that.

| Stage | Work | Done when |
|---|---|---|
| 0. Safety | Spec restored to `project/` (done). After you confirm the plan: update the spec to match section 8, and put `D:\android-project` in a local git repository with one first commit, nothing uploaded. | The spec has no old rules left, and app changes can be undone. |
| 1. Landscape | Fix A, or B if needed, plus C. Delete the duplicate `ForceLandscape.kt`. | The screen saver and the app icon both open in landscape, with auto-rotate on and off, from a locked phone too. |
| 2. Base | Black theme, text sizes in one file, `strings.xml` in en/ru/uz, vector icons, better `check-rules.ps1`. | The checker finds nothing. |
| 3. Page 1 | The clock page from section 4: big clock, small line with real battery data, pixel shift, night mode by time. Remove the empty pages, swiping and dots. | You like the screenshot, and it runs overnight on the charger. |
| 4. Settings | Tap shows the settings and close buttons. Settings saved with DataStore: language, accent, 12/24 h, seconds, night mode Auto / On / Off. Button to the system screen saver settings. | Choices survive a restart. |
| 5. Weather | Open-Meteo in the small line on page 1, 30 minute cache, last data shown when offline. | Works in airplane mode with old data. |
| 6. Tasks and calendar | Second page, with swiping and dots. Tasks in Room, month calendar with events. | Tasks survive a restart and real events appear. |
| 7. Music and notifications | One notification access permission for both. | Real track with cover and controls. |
| 8. World map | Dotted map, day and night, cities, offline data. | Smooth on the phone. |

## 7. Risks to test early

- Samsung may handle screen saver orientation differently: stage 1 comes first for this reason.
- The keyboard may not open inside a screen saver. If so, tasks are added in the app or through Share.
- Samsung battery optimisation can stop the app. It has to be turned off for StandBy.
- A short portrait flash is possible before the screen turns. Fix B would avoid it.

## 8. Decisions

Round 1, all accepted on 16.12.2026:

1. The content is right, but it was too small and crowded. Page 1 becomes a big clock.
2. Keep the Gradle setup in `D:\android-project` and rewrite the screens. Keep `-old` untouched.
3. `standby_v2.html` decides the look, section 5 settles conflicts, `Standby.txt` decides everything else.
4. Version 1 is stages 0-4 only.
5. The old spec is copied back into `project/` without a commit. Done.
6. Testing happens on the real A56 over USB.

Round 2, all accepted on 16.12.2026:

7. Clock: two big v2-style boxes for hours and minutes, small orange seconds that can be hidden.
8. The clock page has only one more line: weekday, date, battery level, time until full. Weather joins in stage 5.
9. A tap shows the settings and close buttons for a few seconds, then they hide.
10. Night mode works by time, 21:00-07:00, with Auto / On / Off. The light sensor can come later.
11. Version 1 has one page, without swiping or dots.
12. The restored spec will be updated to match these decisions. Not done yet, see stage 0.
13. `D:\android-project` goes into a local git repository with one first commit. Not done yet, see stage 0.

Coding starts only after the plan is confirmed.

## Sources

- Android 17 source in `D:\android-sdk\sources\android-37.0`: `DreamService.java`, `DreamActivity.java`, `PhoneWindow.java`
- Android 16 system source: [ActivityTaskManagerService.java](https://github.com/aosp-mirror/platform_frameworks_base/blob/android16-release/services/core/java/com/android/server/wm/ActivityTaskManagerService.java), [DisplayArea.java](https://github.com/aosp-mirror/platform_frameworks_base/blob/android16-release/services/core/java/com/android/server/wm/DisplayArea.java), [ActivityRecord.java](https://github.com/aosp-mirror/platform_frameworks_base/blob/android16-release/services/core/java/com/android/server/wm/ActivityRecord.java)
- [Android 17: orientation restrictions on large screens](https://developer.android.com/about/versions/17/changes/ff-restrictions-ignored)
