## ADDED Requirements

### Requirement: Capture an explicit statement inside Inez chat

The local chat SHALL recognize `/say <turn-id> <statement>` as an explicit
memory submission. It SHALL use the session's persona and speaker label,
apply the existing memory validation and record the statement without calling
the model. The receipt SHALL identify the turn and its active state.

#### Scenario: Corin tells Inez about a move

- **WHEN** Corin enters `/say demo-chat-move-001 I moved to Lyon.`
- **THEN** the statement SHALL become available to the next question and to later sessions of the same persona
- **AND** a supporting citation SHALL resolve to Corin's exact statement

#### Scenario: The operator replays a forgotten turn

- **WHEN** Corin submits the same turn ID and statement after the local manager has forgotten it
- **THEN** the receipt SHALL report the turn as inactive and the statement SHALL stay out of subsequent answers

#### Scenario: The command is rejected

- **WHEN** a statement command is malformed or tries to change the origin attached to an existing turn ID
- **THEN** the existing memory SHALL be preserved and chat SHALL show a safe diagnostic and accept another line
