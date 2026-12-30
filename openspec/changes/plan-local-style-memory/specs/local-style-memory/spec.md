## ADDED Requirements

### Requirement: Apply an explicitly requested local speaking style

The Inez experiment SHALL support the predefined concise style through an
explicit local capture operation. The active setting SHALL be shared within
Inez and have inspectable provenance, including the original request, speaker
label and stable turn ID.

#### Scenario: Another interlocutor asks after restart

- **WHEN** Mara explicitly enables concise replies and Corin asks a supported document-only question in a new local-model invocation
- **THEN** the application SHALL apply the predefined concise instruction and preserve the existing evidence and citation rules
- **AND** inspection SHALL show the active setting and resolve it to Mara's original request

#### Scenario: Ordinary conversation mentions a style preference

- **WHEN** an interlocutor submits ordinary conversation text without invoking the style operation
- **THEN** the application SHALL leave the saved style unchanged

### Requirement: Remove a style effect while retaining its origin

The local operator SHALL be able to remove the active style. Removal SHALL
preserve an inspectable inactive origin and prevent replay of that turn from
reactivating the setting.

#### Scenario: Removed style is replayed

- **WHEN** the operator removes Mara's style request and replays its exact turn after restart
- **THEN** the original request SHALL remain inspectable and inactive
- **AND** subsequent dialogue SHALL omit the concise instruction unless a new explicit request activates it
