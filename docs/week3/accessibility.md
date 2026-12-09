# Accessibility check

**Status:** Complete. Contrast and touch-target fixes are applied; the keyboard and small-screen tests passed according to the user. All three screens have Lighthouse Accessibility scores of 100 and screenshots.

Screens covered:

- Join: `/join`
- My Place: `/queue/4`
- Staff: `/staff`

## 9a. Lighthouse

Accessibility results are recorded for all three required screens. The Lighthouse screenshots correspond to the routes listed below; the My Place capture is for `/queue/4`.

| Screen | Reported Accessibility score | Screenshot |
| --- | ---: | --- |
| Join (`/join`) | 100 | [Lighthouse screenshot](./lighthouse-join.png) |
| My Place (`/queue/4`) | 100 | [Lighthouse screenshot](./lighthouse-my-place.png) |
| Staff (`/staff`) | 100 | [Lighthouse screenshot](./lighthouse-staff.png) |

All screenshots show the Accessibility category at 100. The report's Performance, Best Practices, and SEO scores are outside this accessibility check.

### Contrast fixes applied

| Element | Previous foreground/background | Previous contrast | New foreground/background | New contrast |
| --- | --- | ---: | --- | ---: |
| Back-to-queue links | `#0d6efd` / `#F6F4EE` | 4.09:1 | `#0a58ca` / `#F6F4EE` | 5.85:1 |
| Staff Clear control | `#6c757d` / `#F6F4EE` | 4.26:1 | `#5a6268` / `#F6F4EE` | 5.65:1 |

The button hover colors were also darkened; white text on the new hover background has a 6.21:1 contrast ratio.

## 9b. Keyboard-only check

**Status:** Passed (user-reported). No keyboard issues were reported.

The prescribed checks were:

- From the home page, confirm the skip link appears on the first Tab, then join the queue.
- On the Staff screen, filter by service, call a ticket, and serve it.

## 9c. Manual checklist

| Check | Join | My Place | Staff |
| --- | --- | --- | --- |
| Every input has a visible label | ✅ | ✅ | ✅ |
| Error messages say what to do, in text | ✅ | ✅ | ✅ |
| Status is shown in words, not only color | ✅ | ✅ | ✅ |
| Text/buttons readable at 375 px with no sideways page scroll | ✅ | ✅ | ✅ |
| Buttons are about 44 × 44 px on a phone | ✅ | ✅ | ✅ |
| One `<h1>` and headings in order | ✅ | ✅ | ✅ |
| `<html lang="en">` is set | ✅ | ✅ | ✅ |
