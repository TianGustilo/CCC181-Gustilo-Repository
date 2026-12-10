 Jad, the student waiting

> "Wish I could save less time waiting in offices"

| | |
| --- | --- |
| **Photo or sketch** | ![Girl Waiting](waiter.jpg) |
| Age, role and background | 21, 2nd year Nursing student, commutes, has back-to-back classes |
| **Goals** | Request official documents efficiently and process enrollment-related requirements faster |
| **Frustrations** | Unpredictable 20–40 minute wait times without transparency. Time could've been spent on something productive |
| **Devices and context** | Uses a smartphone between classes or while away from the registrar to join the queue and check her progress before returning to the counter |
| **Tech comfort** | High; routine smartphone user who expects real-time digital updates to manage a hectic academic schedule |
| **Accessibility needs** | Quick-glance UI (needs to read data instantly while walking), reliable performance on low mobile data or weak campus Wi-Fi |

### Scenario

Jad has a short gap between back-to-back nursing classes and needs to submit an enrollment requirement. Before heading to the registrar, Jad uses a phone to join the queue and check the ticket number, current status, and number of people ahead. Jad checks the app while away from the counter, then returns when the ticket status shows that staff have called them. The app does not promise a wait-time estimate or require push notifications.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| Check whether a registrar service is open before joining | Home / Dashboard | FR-04 |
| Join the digital line for document requests / enrollment | Join Queue | FR-01 |
| Check ticket number, status, and people ahead | My Place | FR-02 |
| See when staff call the ticket | My Place | FR-03 |
| View an estimated waiting time when it can be calculated reliably | My Place | FR-12 |
| Receive an in-browser notification when called | My Place | FR-11 |

### What this means for my interface

1. Because Jad checks the queue remotely, My Place must clearly show the ticket number, the number of people ahead, and whether staff have called the ticket.
2. The status must be a clear text label, not conveyed by color alone, and the ticket number must not be mistaken for queue position.
3. An estimated wait or notification should only be added if it can be made reliable; neither is required for Jad to check the app while waiting.


### Ms. Elena, the Registrar Staff Member

> "I need to assist each person in order while making sure the transactions are handled properly."

| | |
| --- | --- |
| **Photo or sketch** |![Staff member](registrar.jpg) |
| **Age, role and background** | 38, university registrar staff member who assists students with enrollment-related concerns, academic record inquiries, and document requests. Works at a service counter and handles requests throughout the day. |
| **Goals** | Assist students with their registrar concerns; serve people in the correct order; complete transactions efficiently without unnecessary delays. |
| **Frustrations** | Students may need to wait at the office without knowing how long the line will take; managing additional virtual requests could become inconvenient if the system adds extra steps |
| **Devices and context** | Uses an office desktop computer for administrative work while assisting students who are lined up at the counter |
| **Tech comfort** | Medium; can use common computer applications but prefers a system with a straightforward layout and clearly labeled actions. |
| **Accessibility needs** | Readable text, clear status labels, visible action buttons, and a simple layout that can be used quickly while attending to students. |

### Scenario

Ms. Elena starts her workday at the registrar counter, where students form a physical line and wait for assistance. She serves them in order while handling enrollment concerns and document requests. Some students may spend time waiting without knowing when their turn will come. If the Virtual Registrar Queue System is available, students can join the virtual queue and monitor their progress before approaching the office. Ms. Elena opens the staff dashboard to view virtual queue requests, calls the next student when appropriate, and updates the student's status after the transaction. The system should fit into her existing workflow without interfering with students who are already waiting in person.

### Top tasks in the app

| Task | Screen | Requirement ID |
| --- | --- | --- |
| View students who have joined the virtual queue | Staff Dashboard | FR-05 |
| Call the next student when ready to serve them | Staff Dashboard | FR-06 |
| Update a student's status to served or no-show | Staff Dashboard | FR-07 |

### What this means for my interface

1. Because the registrar already manages the physical line successfully, my interface must support the existing workflow rather than add unnecessary steps in managing the queue.  
2.  Because staff members must continue handling their regular registrar responsibilities, my interface must make calling students and updating queue statuses quick and straightforward.  
3.  Because the staff member must serve people in the correct order, my interface must clearly display queue positions and provide a straightforward way to call the next person.  
