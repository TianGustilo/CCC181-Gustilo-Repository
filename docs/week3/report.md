# Week 3 report

## Student and project

- **Name:** Tian Gustilo
- **Student ID:** 2023-0129
- **Section:** CS3
- **Date:** December 9, 2026
- **App:** Registrar Queue, a Flask web app
- **Test setting:** Local browser at `http://127.0.0.1:5000`
- **Pull request:** Pending

## Personas and design decisions

The design considers **Jad**, a student who needs quick, readable queue status while on the go, and **Ms. Elena**, registrar staff who need to serve people in order with straightforward actions. Persona details are in [personas.md](./personas.md).

- **Join Queue:** Keep the service choice, labeled form fields, and primary join action clear. Do not show a fixed wait estimate when the app cannot provide a reliable one.
- **My Place:** Make ticket number, status, people ahead, and now-serving information easy to find. Avoid implying that an unsupported static estimate is a live countdown.
- **Staff Dashboard:** Keep the active queue ordered. Put Call Next in its own prominent card after the service filter and before the table. Keep Serve and No-show actions with the called ticket.

## Self-review

The wireframe review identified that Call Next needed a distinct, prominent area and that ticket actions should stay grouped with the called ticket. The Part 10 usability test supported moving Call Next into a labeled card that identifies the next ticket.

One issue remains for a future iteration: the tester confused ticket #3 with third place in line, even though the page showed the people-ahead count. This was documented but was not the selected Part 10 fix.

## Accessibility

The Join Queue, My Place, and Staff pages each received a Lighthouse Accessibility score of 100. The user-reported keyboard-only and small-screen checks passed, and all items in the manual checklist are marked ✅. See [accessibility.md](./accessibility.md) for the recorded evidence and checks.

## Usability test

An anonymous tester resembling Jad completed the three tasks for Enrollment Concern. They joined in about 2 seconds, reported ticket and people-ahead information in about 10 seconds with a little help, and completed the staff task in about 20 seconds. The key selected improvement was Call Next placement. Full notes are in [usability-test.md](./usability-test.md).

## Required phone and laptop screenshots

The six app-view screenshots are saved in `docs/week3/screenshots/`. The existing Lighthouse screenshots document accessibility scores; they do not replace these captures.

| Screen | Phone | Laptop |
| --- | --- | --- |
| Join Queue | <img src="./screenshots/join-phone.png" alt="Join Queue at phone size" width="220"> | <img src="./screenshots/join-laptop.png" alt="Join Queue at laptop size" width="600"> |
| My Place | <img src="./screenshots/my-place-phone.png" alt="My Place at phone size" width="220"> | <img src="./screenshots/my-place-laptop.png" alt="My Place at laptop size" width="600"> |
| Staff Dashboard | <img src="./screenshots/staff-phone.png" alt="Staff Dashboard at phone size" width="220"> | <img src="./screenshots/staff-laptop.png" alt="Staff Dashboard at laptop size" width="600"> |

The Part 10 before screenshot is [staff-call-next-before.png](./screenshots/staff-call-next-before.png); the after screenshot is [staff-call-next-after.png](./screenshots/staff-call-next-after.png). Both are embedded in [usability-test.md](./usability-test.md).

## Reflection

- **Hardest part:** Coding the changes while making sure the assignment instructions were followed.
- **What I learned:** Usability testing can reveal confusing interface placement that is easy to miss while coding.
- **Week 4 expectation:** I expect to move from in-memory sample data to an external database; the specific database choice is not confirmed yet.

## AI and outside-source declaration

Copilot assisted with the Staff Dashboard change and drafting this documentation. The usability feedback came from the anonymous participant I interviewed. No external websites or publications were used for this report.
