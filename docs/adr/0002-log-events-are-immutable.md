# Log Events are immutable

A Log Event is never edited or deleted after creation, by any role, whether it was synchronized or created manually. It is evidence, so a mistake in a manual event is corrected by creating a new one. The API therefore has no update or delete operation for Log Events, and that absence is deliberate.
