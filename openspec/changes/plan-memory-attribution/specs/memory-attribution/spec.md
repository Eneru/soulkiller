## ADDED Requirements

### Requirement: Present remembered statements as reported speech

When an answer uses a conversational memory, the visible answer SHALL identify
the saved speaker as the person who made the statement and present the content
as that person's report. The corresponding conversational citation SHALL
resolve to the exact saved turn. A citation or speaker label in the source
list alone fails this requirement. In mixed evidence, source-backed claims
and remembered statements SHALL remain distinguishable.

#### Scenario: Bare generated prose cites Corin's memory

- **WHEN** Mara asks where Corin moved and the answer backend returns “Corin moved to Lyon” with a valid citation to Corin's statement “I moved to Lyon”
- **THEN** the visible answer SHALL report that Corin said he moved to Lyon and cite that conversation turn
- **AND** the bare factual assertion SHALL be withheld as answer prose

#### Scenario: A document and a statement describe conflicting events

- **WHEN** a saved document and an attributed memory disagree about the same event
- **THEN** the visible answer SHALL attribute the statement to its saved speaker, identify the document as a separate source, cite both and leave the disagreement unresolved

#### Scenario: No valid support remains

- **WHEN** the only relevant memory is forgotten or the backend supplies an invalid conversational citation
- **THEN** the dialogue SHALL keep the existing abstention or citation failure behavior, respectively
- **AND** no text from an unverified or forgotten turn SHALL appear in the visible answer
