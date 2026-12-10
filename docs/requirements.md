# Virtual Registrar Queue System requirements

**Setting:** MSU-IIT University Registrar walk-in services, including Enrollment Concern, Academic Record Inquiry, and Document Request.
**People who wait:** Students seeking registrar services; see [Jad in the Week 3 personas](week3/personas.md).
**People who serve:** Registrar staff; see [Ms. Elena in the Week 3 personas](week3/personas.md).

**Problem statement:** A student seeking an in-person registrar service needs to join and monitor the queue remotely so they can plan around classes, because they need to know their place and whether staff have called before returning to the counter.

## Functional requirements

| ID | Requirement | Priority | Stores data? | Status |
| --- | --- | --- | --- | --- |
| FR-01 ★ | A student can join the queue for a selected registrar service by entering their name, student ID, and email. | Must | Yes | Built (Week 3) |
| FR-02 | A student can see their ticket number, current status, and number of waiting tickets ahead, with the ticket number distinguished from their place in line. | Must | Yes | Built (Week 3) |
| FR-03 | A student can see when staff call their ticket. | Must | Yes | Built (Week 3) |
| FR-04 ★ | A student can see whether a registrar service is open before joining its queue. | Should | Yes | Later |
| FR-05 | A registrar staff member can view waiting and called tickets for a selected service in queue order. | Must | Yes | Built (Week 3) |
| FR-06 | A registrar staff member can call the next waiting ticket for a selected service. | Must | Yes | Built (Week 3) |
| FR-07 | A registrar staff member can mark a called ticket as served or no-show. | Must | Yes | Built (Week 3) |
| FR-08 | A student can leave the queue before their ticket is called. | Must | Yes | Built (Week 3) |
| FR-09 ★ | A registrar staff member can add, rename, and deactivate a registrar service without deleting its ticket history. | Must | Yes | This week |
| FR-10 ★ | A student can confirm their arrival at the registrar for a waiting or called ticket. | Should | Yes | Built (Week 3) |
| FR-11 | A student can receive an in-browser notification when staff call their ticket. | Could | No | Later |
| FR-12 | A student can see an estimated waiting time when enough current data is available to calculate it reliably. | Should | No | Later |
| FR-13 ★ | A registrar staff member can see daily counts of served, no-show, and withdrawn tickets by service. | Could | Yes | Later |

## Non-functional requirements

| ID | Requirement | Category | Priority |
| --- | --- | --- | --- |
| NFR-01 | No ticket is lost when the Flask app or PostgreSQL database restarts. | Reliability | Must |
| NFR-02 | Two queue entries never receive the same ticket number, including when they are created at the same time. | Data integrity | Must |
| NFR-03 | Only authenticated registrar staff can access the staff dashboard or change ticket statuses. | Security | Must |
| NFR-04 | The My Place page loads in under 2 seconds on mobile data under normal test conditions. | Performance | Should |
| NFR-05 | Each primary screen scores at least 90 in the Lighthouse accessibility audit. | Accessibility | Must |
| NFR-06 | No database password or secret key is tracked in the repository. | Security | Must |
| NFR-07 | Development and usability testing use synthetic student records, not real registrar records. | Privacy | Must |

Staff authentication is a Must before real-world deployment. The course schedules its implementation for Week 11; the Week 4 prototype remains open locally.

## MVP

**MVP IDs:** FR-01, FR-02, FR-03, FR-05, FR-06, FR-07, FR-08, FR-09, NFR-01, NFR-02, NFR-03, NFR-05, NFR-06, NFR-07.

This version lets students join and monitor a fair queue, lets staff manage tickets and services, preserves queue data, and restricts staff actions to authorized staff. Queue availability information, notifications, and estimated waits can follow once their rules and reliability are established.

**Out of scope:**

- Integration with the official Student Information System, because it requires institutional authorization and is not needed to demonstrate queue management.
- Online submission or processing of registrar documents, because this app manages the walk-in queue rather than the registrar's full transaction workflow.
- Paid SMS notifications, because students can check the app while they wait and in-browser queue status is sufficient for the prototype.
- AI-based waiting-time prediction, because a reliable basic estimate should be established before considering a more complex approach.

## Evidence from Week 3

The Week 3 usability test also found that a participant confused ticket number with queue position and found the Call Next action difficult to locate. FR-02 makes ticket number and place in line distinct; FR-05 and FR-06 specify the ordered queue and service-specific Call Next action. See [Week 3 usability test notes](week3/usability-test.md).

## Student interview feedback

One student from the intended user group reviewed the requirements. No name is recorded.

| Who (role only, no full name) | What they said | What I changed |
| --- | --- | --- |
| Student | Clear queue position, persistent queue data, and staff-only access matter most, in that order. | Listed FR-02, NFR-01, and NFR-03 as the top three MVP priorities in that order. |
| Student | Availability would help students know whether the registrar is open before joining. | Added FR-04 as a Should requirement for later work. |
| Student | Notifications can wait because students can check the app; wait estimates are fine if they can be calculated reliably. | Set FR-11 to Could and FR-12 to Should; both are Later. |
| Student | Ticket number can be confused with place in line especially if other numbers already got served | Updated Jad's scenario to remote phone use and clarified FR-02. |
