# Virtual Registrar Queue System requirements

**Setting:** MSU-IIT University Registrar walk-in services, including Enrollment Concern, Academic Record Inquiry, and Document Request.

**People who wait:** Students seeking registrar services; see [Jad in the Week 3 personas](week3/personas.md)

**People who serve:** Registrar staff; see [Ms. Elena in the Week 3 personas](week3/personas.md).

**Problem statement:** A student seeking an in-person registrar service needs to join and monitor the queue remotely so they can plan around classes, because they need to know their place and whether staff have called before returning to the counter.

**ID continuity:** FR-01–FR-05 and NFR-01–NFR-05 retain the meanings of the requirements already used from the Week 0 proposal. FR-05 remains **Won't (this semester)**. Part 9 brings FR-09 into scope; both IDs are retained. Other Week 4 and interview-driven requirements keep their assigned IDs.

## Functional requirements

| ID | Requirement | Priority | Stores data? | Status |
| --- | --- | --- | --- | --- |
| FR-01 ★ | A student can join the queue for a selected registrar service by entering their name, student ID, and email. | Must | Yes | Built (Week 4) |
| FR-02 | A student can view their queue position and the number being served, with the ticket number clearly distinguished from queue position. | Must | Yes | Built (Week 4) |
| FR-03 | An authorized registrar staff member can call the next student and record the call time, and mark the transaction as served or no-show. | Must | Yes | Built (Week 4) |
| FR-04 ★ | A student can confirm their arrival when they reach the office. | Should | Yes | Built (Week 4) |
| FR-05 | An authorized registrar staff member can view basic queue and waiting-time summaries by service. | Won't  | Yes | Dropped |
| FR-06 ★ | A student can see whether a registrar service is open and accepting queue entries before joining. | Should | Yes | Built (Week 4) |
| FR-07 | A student can leave the queue before their ticket is called. | Must | Yes | Built (Week 4) |
| FR-08 | A registrar staff member can view waiting and called tickets for a selected service in queue order. | Must | Yes | Built (Week 4) |
| FR-09 ★ | A registrar staff member can add and rename services, edit average service minutes and availability, deactivate services and delete only services without ticket history. | Should | Yes | Built (Week 4) |
| FR-10 | A student can receive an in-browser notification when staff call their ticket. | Could | No | Later |
| FR-11 | A student's My Place page updates their status and queue position within 10 seconds after a staff action, without a manual page refresh. | Should | Yes | Built (Week 4) |
| FR-12 | Staff can permanently delete a mistaken active ticket after confirming. Cancelling keeps the ticket. | Should | Yes | Built (Week 4) |

FR-12 records the ticket correction workflow introduced in Part 9c. FR-02 covers queue position and the number being served. This version has no waiting-time estimates, predictions, or waiting-time summaries.

## Non-functional requirements

| ID | Requirement | Category | Priority |
| --- | --- | --- | --- |
| NFR-01 | Under a test load of 30 concurrent simulated users, queue-status changes appear to connected clients within 5 seconds under normal test conditions. | Performance | Should |
| NFR-02 | At least 4 out of 5 participants can join a queue and find their position without help after receiving the same brief instructions. | Usability | Must |
| NFR-03 | Staff queue-management actions require authentication; ordinary students cannot call, skip, or reorder tickets. Only necessary student information is collected, and development uses test data. | Security / Privacy | Must |
| NFR-04 | Student-facing pages work on current Chrome and Firefox on a 360-pixel mobile viewport and on desktop. | Compatibility | Should |
| NFR-05 | Queue numbers are unique within the defined service and operating period, including simultaneous joins, and a student cannot silently enter two active queues for the same service. | Reliability / Data integrity | Must |
| NFR-06 | No ticket is lost when the Flask app or PostgreSQL database restarts. | Reliability | Must |
| NFR-07 | No database password or secret key is tracked in the repository. | Security | Must |
| NFR-08 | Each primary screen scores at least 90 in the Lighthouse accessibility audit. | Accessibility | Must |

Staff authentication is required before real-world deployment. [Issue #5](https://github.com/TianGustilo/CCC181-Gustilo-Repository/issues/5) tracks NFR-03 for Week 11. The Week 4 prototype remains open locally.

## MVP

**MVP IDs:** FR-01, FR-02, FR-03, FR-07, FR-08, NFR-02, NFR-03, NFR-05, NFR-06, NFR-07, NFR-08.

The interviewee's top three are FR-02 (clear queue position), NFR-06 (persistent queue data), and NFR-03 (staff-only access), in that order. The MVP lets students join and monitor a fair queue, lets staff manage tickets, preserves queue data, and restricts staff actions to authorized staff.

**Out of scope:**

- Integration with the official Student Information System, because it requires institutional authorization and is not needed to demonstrate queue management.
- Online submission or processing of registrar documents, because this app manages the walk-in queue rather than the registrar's full transaction workflow.
- Paid SMS notifications, because students can check the app while they wait and in-browser queue status is sufficient for the prototype.
- Waiting-time estimates, predictions, and staff queue or waiting-time reports. The app shows ticket status and queue position instead.

## Evidence from Week 3

The Week 3 usability test also found that a participant confused ticket number with queue position and found the Call Next action difficult to locate. FR-02 distinguishes ticket number and queue position; FR-03 and FR-08 cover staff queue actions. See [Week 3 usability test notes](week3/usability-test.md).

## Student interview feedback

One student from the intended user group reviewed the requirements. No name is recorded.

| Who (role only, no full name) | What they said | What I changed |
| --- | --- | --- |
| Student | Clear queue position, persistent queue data, and staff-only access matter most, in that order. | Prioritized FR-02, NFR-06, and NFR-03 in that order. |
| Student | Availability would help students know whether the registrar is open before joining. | Added FR-06 as a Should requirement for later work. |
| Student | Notifications can wait because students can check the app; wait estimates are fine if they can be calculated reliably. | Recorded the preference, but excluded waiting-time features from this version; notifications remain FR-10, a Could requirement for later. |
| Student | Ticket number can be confused with place in line, especially after other tickets have been served. | Updated Jad's scenario to remote phone use and clarified the distinction in FR-02. |
