---
name: date-time
description: Get the real current date and time from the system clock instead of guessing. Use whenever you need to know what "now" is, such as today's date, the time, or how recent something is, and before writing a date or time into a file, filename or log. Not for time zone conversion or date arithmetic.
---

# Date and Time

Never guess the current date or time, or work it out from the conversation. Run `date`, and run it again each time you need it: an earlier result is already out of date.

Pick the format that fits the use. If the project or the file you are editing already has a format, match that instead.

| Use | Command | Example |
|---|---|---|
| Knowing what "now" is, or telling the user | `date +"%A %Y-%m-%d %H:%M:%S %Z (UTC%z)"` | `Friday 2026-08-28 14:30:45 EDT (UTC-0400)` |
| Filenames | `date +"%Y-%m-%dT%H%M%S"` | `2026-08-28T143045` |
| Log lines | `date +"[%d-%b-%Y %T]"` | `[28-Aug-2026 14:30:45]` |
| Time only | `date +"%T"` | `14:30:45` |
| UTC, only when asked for | `date -u +"%Y-%m-%dT%H%M%SZ"` | `2026-08-28T183045Z` |

- In prose, write the time naturally. If you mention the time zone, give both its name and offset: `2:30 PM EDT (UTC-4)`.
- Use local system time unless asked for UTC. `Z` means UTC, so only use it with `date -u`.
- In a container or remote machine, the system clock may be set to UTC rather than the user's time zone. If the zone shows as UTC, say so when telling the user the time.
