# Changelog

## Unreleased

## 2026.12.4

- Stopping the app no longer leaves it in the *error* state: it waited for input that never came and was
  killed by the Supervisor after its stop timeout.

## 2026.12.3

- Dependency updates: pyotp 2.12.5 (security hardening of one-time codes), ruff 0.17.7 (development only).

## 2026.12.2

- **Install count**: at start-up and once a day the app sends a random install ID, its name and its version, so
  the number of installs per version can be counted. Nothing else is sent. The counting service does not store IP
  addresses. Turn it off with the new option `telemetry: false` (see *Privacy* in the documentation).

## 2026.12.1

- iPhone (Home Assistant app): second attempt at the black panel when the app first opens. The jump to today now
  waits until the page has fully loaded, and the panel is repainted afterwards.

## 2026.12.0

- iPhone (Home Assistant app): the schedule no longer stays black after loading until you touch the screen. Jumping
  to today on a phone now scrolls only the app itself, not the Home Assistant page around it.

## 2026.11.6

- Problems (refused login, captcha, unexpected planner answer, planner unreachable) no longer raise a notification
  in Home Assistant: they are written to the add-on log and shown in the status bar of the app. A notification
  left by an older version is removed at the next successful fetch.
- Lessons the planner books **onder voorbehoud** (provisionally) appear as *tentative* in the calendar feed. They
  used to be marked as confirmed: the planner's flag means the opposite of its name.

## 2026.11.5

- **Student names and ages are kept once per student** instead of on every lesson and every change. Switching
  names or ages on fills them in at the next fetch (also the same day); switching them off removes them from one
  place. Stored names carry over when updating. A removed lesson still shows who it was for.
- Lesson history: *this lesson* is found by the planner's id of the appointment instead of by date and time.
- Language menu: regional variants can be chosen too (**Nederlands (België)** next to Nederlands).

- Switching **show student ages** on now fetches the students again at the next fetch, also the same day: lessons
  fetched while ages were off no longer stay without an age until the next day.

## 2026.11.4

- **First lesson** / **New to you** also count earlier lessons that are still planned: lesson 3-4 the day after a
  planned lesson 1-2 is no longer marked as a first lesson.

## 2026.11.3

- Lesson history: an exam and the drive back from the exam centre are one line now ("Exam 2"), with the result
  (**Passed** / **Not passed**) once the planner has it. The drive back no longer shows as a separate exam without
  "Planned".
- Lessons that only appear because the fetch window grew or moved on (more days ahead, or the next day coming into
  view) are no longer marked **New**: they were not added, they were simply not looked at before.

## 2026.11.2

- No notifications at all until a user sets them up in **Settings › My notifications** (schedule changes no
  longer appear as a notification in Home Assistant when nobody has).

- Appointments without a student (e.g. free time "Beschikbaar voor rijlessen") show their title instead of
  "Appointment", in a neutral grey card. Lessons never use the planner's title (it contains the student's phone).
- Settings › My notifications: an example of the reminder and of the morning summary, in your language.

- Settings › My notifications: no device is ticked by default any more (Home Assistant lists the phones of every
  user); tick only your own.

## 2026.11.1

- **Settings inside the app.** *For everyone*: days ahead, fetch times, show student names and ages (these were add-on
  options). *My notifications*, per Home Assistant user like in MedStock: the devices (Companion app phones
  suggested), schedule changes (days ahead), a **reminder before each lesson** and a **morning summary**, plus a test
  notification. The YAML examples for these are no longer needed.
- The add-on configuration now holds only the planner login and the log level. The old values are carried over when
  the Supervisor still provides them; check **Settings** once after updating. A former `notify_service` is not carried
  over: pick your devices in **Settings › My notifications**.
- Documentation: the internal calendar port (8100) is explained in its own section.

- Lesson details: the student's number of lessons (in lesson units, "11-12" = 2) and driving hours, both as
  driven + planned; exams and cancelled lessons do not count. Hours appear after the student's next history refresh
  (the first fetch of a day).
- Lesson details: all the student's lessons including future ones, with the opened lesson marked.
- Week view on a computer: the lesson number or "Exam" is shown on the same line as the time.
- iPhone: no more focus ring around the close button when the lesson details open.

## 2026.11.0

- First version. Reads a driving instructor's schedule from the school's biqsDRIVE planner at quiet times (default
  06:00 and 22:00), in one short session with an explicit logout.
- Weekly schedule in the sidebar: lesson number or exam, manual or automatic, optional student name and age, badges
  for a first lesson, a student who is new to you and a changed lesson; on a phone a list per day.
- Lesson details with the student's lessons so far (date, instructor, cancel reason).
- Changes page and a notification for changes to lessons in the next days (`notify_changes_days`), through a notify
  service or a persistent notification.
- Calendar feed for the Remote Calendar integration (internal port 8100, not mapped to the host).
- Login problems, captchas and unexpected planner answers raise a persistent notification and are not retried
  before the next fetch time; when all planner sessions are in use the old schedule is kept and one retry follows.
- English, Dutch (with Belgian words) and French; language per Home Assistant user.
