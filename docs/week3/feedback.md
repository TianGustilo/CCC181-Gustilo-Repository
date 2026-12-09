# Self-review of personas and wireframes

I reviewed both the desktop/laptop and phone wireframes for each screen. The screens are generally recognizable within five seconds, but the changes below should be made to the wireframes before Part 4.

## 1. Join Queue (FR-01)

**Works well:** On both desktop and phone, “Join the queue,” the service selector, and the Join Queue button make the main task clear at a glance. The Student ID field is clearly labeled for a registrar setting, and the phone layout keeps the form and action visible without requiring much scrolling. The queue count give Jad useful context before joining.

**Problem:** The queue count and fixed 30-minute estimate do not say which service they describe or when they were last updated. Jad could treat the 30 minutes as a reliable, personalized wait even if it is only a general or stale figure. This is a **visibility of status** issue: the screen presents an estimate without enough context to judge how current or applicable it is.

**Change:** Since a trustworthy estimate is unavailable, omit it rather than show a fixed 30-minute value. Keep the clear service selector and Join Queue action.

## 2. My Place (FR-02)

**Works well:** Both versions put ticket A-023 near the top and show the waiting status, people ahead, and now-serving number. The phone frame keeps the ticket number and position prominent, so Jad can quickly check progress while away from the counter. “Now serving” and the instruction to proceed to the registrar counter match the setting better than unfamiliar queue terminology.

**Problem:** The WAITING badge is small and visually muted, so it does not meet Jad’s rule for a prominent status banner. The 30-minute estimate looks static rather than live, and a countdown should not be implied unless the system can update it reliably. The current text label helps avoid relying on color alone, but the status is not as prominent as the persona requires. This is a **visibility of status** issue.

**Change:** Enlarge and strengthen the status area on both frames, keeping the word “Waiting” visible alongside a distinct visual indicator; do not use color by itself. Keep the ticket number and people ahead near the top on phone. Label the wait as an estimate and show it only when there is enough current data; otherwise omit it rather than present a misleading countdown. 

## 3. Staff Dashboard (FR-03 and FR-05)

**Works well:** The desktop frame groups the waiting, called, and served counts above an ordered ticket list. The “Call Next,” “Mark as Served,” and “Mark No-show” actions are labeled in plain language and support Ms. Elena’s need to serve people in order without navigating through extra screens. The phone frame retains the counts, current ticket, and queue entries.

**Problem:** The action buttons are small and crowded together, especially on the phone frame. “Call Next” appears inside the current “Now Serving” card, which could make it unclear whether it acts on that student or advances the queue. These are **error prevention** and **recognition rather than recall** issues; staff should be able to identify the action and its target without guessing.

**Change:** Make the ordered list and current ticket visually distinct, and place “Call Next” in a clearly separate, prominent control area. Keep “Mark as Served” and “Mark No-show” grouped with the called ticket, with enough spacing to avoid accidental selection and clear feedback after an action.
