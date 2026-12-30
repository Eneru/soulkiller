## ADDED Requirements

### Requirement: Automatically retain explicit conversational statements

The local experiment SHALL save a verbatim statement submitted by an
interlocutor as a usable memory of the current persona. It SHALL preserve
the speaker label and a reference to the original turn. Questions and
generated answers SHALL be ineligible for automatic capture.

#### Scenario: Another interlocutor recalls a saved statement after restart

- **WHEN** Corin tells Inez “I moved to Lyon” and Mara later asks Inez about Corin's move after restarting
- **THEN** the answer SHALL attribute the statement to Corin and provide a resolvable conversational reference
- **AND** the same statement SHALL be unavailable as evidence in a different persona's scope

#### Scenario: A generated answer invents a fact

- **WHEN** a generated answer adds a claim the interlocutor never submitted as a statement
- **THEN** the generated claim SHALL remain ineligible for memory capture

### Requirement: Inspect and forget a conversational memory locally

The local manager SHALL be able to inspect a memory and its attributed
origin, and delete the memory and its retrieval derivatives while retaining
the original turn. The experiment SHALL persist exact-origin suppression
for the deleted memory.

#### Scenario: A deleted memory cannot inform a fresh answer or return on replay

- **WHEN** the local manager deletes Corin's memory, restarts the application and replays the original turn
- **THEN** the original turn SHALL remain in the transcript and its memory SHALL remain absent
- **AND** a later question with no other eligible evidence SHALL abstain without calling the answer backend
