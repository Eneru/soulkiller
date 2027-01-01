## ADDED Requirements

### Requirement: Resolve simple follow-ups within an Inez chat session

When a follow-up has one clear topic in the immediately preceding supported
exchange, chat SHALL use that topic to clarify the question. It SHALL retrieve
and validate current support for the new answer, including attribution and
citation to the original source for a remembered statement. The context SHALL
be bounded and local to the current session.

#### Scenario: Mara asks which city Corin mentioned

- **WHEN** Inez answers where Corin moved from an active attributed statement and Mara asks “And which city was that?”
- **THEN** Inez SHALL answer using current support and attribute Corin's statement to him with a citation to its saved turn

#### Scenario: No clear preceding topic is available

- **WHEN** Mara asks the same follow-up at the start of a new session or its reference is ambiguous
- **THEN** Inez SHALL ask Mara to clarify without calling the answer backend

#### Scenario: Previous support is no longer available

- **WHEN** the topic can still be resolved but its only supporting conversational memory has been removed between turns
- **THEN** Inez SHALL abstain without exposing the removed statement or reusing its citation
