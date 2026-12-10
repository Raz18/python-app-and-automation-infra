# Security Log Management

A platform where security staff collect log events from external sources and work the incidents those events reveal.

## Language

**Log Event**:
A single immutable record of something security-relevant that happened at a point in time.
_Avoid_: Log, log entry, record, alert

**Incident**:
A case that a person works on, grouping related log events and carrying a lifecycle status.
_Avoid_: Case, ticket, alert

**Log Source**:
An external service that produces log events for the platform to collect.
_Avoid_: Log service, provider, feed

**Synchronization**:
One run of collecting new log events from a log source into the platform.
_Avoid_: Sync job, import, pull

**User**:
A person with stored credentials who signs in to the platform.
_Avoid_: Account, profile, member

**Admin**:
A user who manages other users: changing their role and deactivating them.

**Analyst**:
A user who works incidents; the only role that creates incidents from log events.

**Viewer**:
A user who can read log events and incidents but change nothing; the role every newly registered user starts with.
