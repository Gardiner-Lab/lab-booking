# Changelog

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project uses [semantic versioning](https://semver.org/).

## [Unreleased]

## [0.9.0] - 2026-12-13
### Added
- **Keyboard shortcuts to move between the tools**, for a macropad or the keyboard: Ctrl+Shift+1 to
  Ctrl+Shift+9 open the suite's tools in the order of the icons in the top bar, Ctrl+Shift+0 the suite's front
  page (Control+Shift on a Mac). They work while typing too; each icon's tip shows its shortcut.

## [0.8.0] - 2026-12-12
### Changed
- **The suite's icons in place of typed symbols.** Adding, the day and week arrows, taking someone out of a
  booking and opening the calendar in a tab show Trellis Tools' own drawn icons rather than ＋, ‹ ›, × and ↗.

## [0.7.0] - 2026-12-11
### Changed
- **An administrator has no extra rights in Booking.** The suite's administrators manage accounts and
  access on the suite's dashboard; here they are like anyone else. They no longer see every lab's rooms
  and equipment, nor add, change, retire or remove them, nor move or cancel other people's bookings on
  them. In a lab they belong to, they have what their role there gives them: a lab admin of a lab runs
  that lab's rooms and equipment, as before. What is shared with everyone is still seen by everyone.
  The "Rooms & equipment" tab is offered to lab admins only, and the page no longer marks an
  administrator as "admin".

## [0.6.1] - 2026-11-29

### Changed
- **A booking that has ended is kept as it was.** It is the calendar's record of who used what, and
  when, so once over nobody cancels, moves or changes it, its managers included, and someone tagged
  in it no longer takes themselves out. Its dialog opens read-only and says why. A booking under way
  can still be run on or cut short.

### Fixed
- **Finding a free slot offers what can actually be booked.** Asked for 45 minutes, a thing booked in
  steps of 30 was offered as "Book 09:00–09:45", and booking that was refused for not being on its
  steps; asked for 15, everything booked for at least 30 was left out, and the search said nothing was
  free and to try a shorter time. Each thing is now offered for the shortest booking it takes that
  covers what was asked, and the slot says so when that is longer.
- **Time already gone cannot be dragged on in the calendar.** A drag there opened the booking form,
  to be turned down only once it was filled in; it is turned down at once now, and the hours of today
  already gone are shaded as a past day is.

## [0.6.0] - 2026-11-20

### Added
- **Where a thing stands, on the Lab Map.** A room or piece of equipment that a lab admin has marked on the lab's
  floor plan links to its place there, **📍 On the map**, from its calendar, the list of rooms and equipment and
  My bookings. The map, in turn, shows today's bookings of a machine and opens its calendar. Without a map in the
  suite (`MAP_URL` empty), nothing changes.

## [0.5.0] - 2026-11-08

### Demo
- **The teaching demo sees only the demo's.** Someone in the suite's demo (its chair group, recorded by the suite's demo) sees only the demo labs' rooms and equipment, even ones a real lab shares with everyone or with a demo lab, can tag only the demo's people, and is offered only the demo's labs and chair group to share with.

## [0.4.0] - 2026-10-31

### Added
- Every page's top bar now links to **all** the suite's tools, not a few: a row of them beside the tool's own
  name, the one you are on marked, names shown where there is room and icons alone when it is narrow. The list
  is the suite's own (`/tools.json`), so a tool added there appears here too; on its own, outside the suite,
  nothing is added.
- The bar is in two rows: the suite's on top — its tools, the dashboard, help, about and who is signed in —
  and this tool's own pages on the row under it, as the MoClo tool and Lab Stocks already read. A page with no
  pages of its own keeps a single row.

## [0.3.0] - 2026-10-30
- The pages no longer assume whose lab is running the suite: "the Gardiner Lab" and "the lab's own server"
  are now "your lab" and "your own server", so they read correctly wherever it is deployed.

### Added
- **About** and **Help** pages. *How to use Booking* covers booking, finding a free slot, the people with you,
  changing and cancelling, what each refusal means, and &mdash; for lab admins &mdash; adding a room or
  instrument, setting its rules and sharing it. Both are linked from the top bar, and Help from the empty
  calendar.

## [0.2.0] - 2026-10-23

### Changed
- **Trellis Tools' look**: the header every module shares (Trellis Tools, then this module's icon and name,
  its tabs, the person and Log out), and the suite's palette - green for what you do, brown for structure,
  on warm paper-white - from static/trellis/trellis.css, copied in from the suite (design/sync.sh). New rooms and
  equipment are green to start with.
- Its dashboard tabs name a Trellis Tools glyph ("glyph"), shown in place of their emoji.

## [0.1.2] - 2026-10-23

### Changed
- The suite it runs in is called Trellis Tools, as its docs now say.

## [0.1.1] - 2026-10-23

### Changed
- Someone who has left (archived in the suite) is no longer offered to tag, and what they booked for
  after they left is freed; what they booked before stays.

## [0.1.0] - 2026-10-23

### Added
- Rooms and equipment, added, changed, retired and removed by their lab's lab admins: a kind, where it
  is, a colour, and its rules (how many at once, steps, shortest and longest booking, how far ahead,
  opening hours and days, or round the clock for bookings over days).
- Shared with its lab and with other labs, chair groups or everyone.
- A week calendar for each thing, today highlighted with a line at the time now, and every thing of a
  kind side by side for a day; drag across free time to book it.
- Finding a free slot, by name, kind, place, places, days, length and time of day.
- People tagged in a booking, who see it in their bookings and can take themselves out.
- Unavailable time, set by a thing's managers.
- No double booking: checked inside one write transaction against every overlapping booking.
- Dashboard tabs in the suite: My bookings, and Rooms & equipment for lab admins.
