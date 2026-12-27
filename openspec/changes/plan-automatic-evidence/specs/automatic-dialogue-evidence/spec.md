## ADDED Requirements

### Requirement: Select local evidence from the question

When a local `ask` invocation omits `--evidence-query`, Soulkiller SHALL select
bounded passages from the eligible rows of the complete saved Inez run using
the question as input. It SHALL preserve the exact excerpt and its local source
reference. An explicit `--evidence-query` SHALL continue to use literal
matching. Selecting the answer backend SHALL remain explicit.

#### Scenario: A paraphrase retrieves the relevant lamp passage

- **WHEN** the user asks « Quel éclairage conserves-tu ? » in French against the synthetic Inez fixture where only the blue-lamp passage is eligible, without supplying an evidence expression
- **THEN** the selected evidence SHALL include the blue-lamp passage
- **AND** a supported answer SHALL cite its exact excerpt on PDF page 1

#### Scenario: The saved run contains two accounts of one lamp

- **WHEN** the user asks « De quelle couleur est ta lampe ? » in French against the complete Inez lamp-conflict fixture without supplying an evidence expression
- **THEN** the evidence sent to the answer backend SHALL include both the blue and red descriptions
- **AND** the grounded answer SHALL describe the unresolved disagreement about one lamp and cite both local PDF pages

#### Scenario: The saved run lacks relevant evidence

- **WHEN** the user asks “What is your date of birth?” in English against the synthetic Inez run without an evidence expression
- **THEN** Soulkiller SHALL report that it does not know
- **AND** it SHALL return no citations and make zero calls to the answer backend
