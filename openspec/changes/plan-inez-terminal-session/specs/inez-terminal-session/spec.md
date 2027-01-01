## ADDED Requirements

### Requirement: Ask multiple sourced questions in one local terminal session

The terminal command SHALL accept an existing Inez run, a speaker label and
a supported answer language. Each question SHALL be processed independently
through the existing local dialogue path with automatic evidence selection,
active persona memory and the local style setting. The terminal SHALL present
answers with their resolving citations.

#### Scenario: Mara tries the three Inez cases

- **WHEN** Mara asks separate questions about Inez's collection, Corin's move and Inez's unsupported date of birth in one session
- **THEN** the session SHALL display the document citation, the attributed memory with its turn citation and explicit uncertainty, respectively
- **AND** the unsupported question SHALL produce no model call
- **AND** neither questions nor generated answers SHALL write a conversation memory

### Requirement: Recover from a question error and exit cleanly

The session SHALL preserve the existing safe diagnostics for failed turns.
The session SHALL accept `/quit` or end of input as a clean exit.

#### Scenario: A turn fails before the session ends

- **WHEN** one question fails recoverably and the operator enters another question
- **THEN** the session SHALL display the failure and process the new question
- **AND** entering `/quit` SHALL end the session without a model call for that command
