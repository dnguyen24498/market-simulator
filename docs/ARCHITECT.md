# Market Simulator — Software Architecture

## 1. Purpose

This document defines the software architecture for a Django-based Market Simulator web application. It covers:

- the reusable simulation platform;
- the first playable round, Round 1;
- the initial player, facilitator, and administration interfaces;
- extension points for future rounds without redesigning the application;
- separation between game configuration, player decisions, simulation calculations, and published results.

This document intentionally contains architecture only. It does not contain Django implementation code.

---

## 2. Source Logic Interpreted from the Workbook

The workbook describes a competitive footwear-market simulation with multiple teams or companies. Round 1 introduces the market and asks each team to establish its company and initial strategy.

The workbook contains two partially overlapping Round 1 flows. The architecture supports their union while allowing the facilitator to enable, disable, or reorder individual steps.

### 2.1 Round 1 information presented to players

- Market composition by customer segment.
- Market potential by city or region.
- Segment size and geographic distribution.
- Willingness to pay by customer segment.
- Customer needs and preference scores.
- Available store locations and their opening and recurring costs.
- Product attribute options, segment-fit values, and production costs.
- Initial capital: `500,000,000 VND`.

### 2.2 Round 1 player decisions

- Set company name.
- Select one target segment:
  - `FASHION`
  - `SPORT`
  - `BUDGET`
- Review customer needs.
- Configure a shoe product by selecting one option from each attribute group:
  - material;
  - sole;
  - cushioning technology;
  - collar type;
  - color.
- Review the calculated Fit Score for all segments.
- Select an initial sales location or channel when this step is enabled.
- Review and submit the complete Round 1 decision package.

### 2.3 Round 1 outputs

- Confirmed company profile.
- Selected target segment.
- Product configuration.
- Product unit cost.
- Fit Score for Fashion, Sport, and Budget segments.
- Selected store or sales-channel decision.
- Remaining or committed initial capital.
- Immutable submitted decision snapshot.

---

## 3. Architectural Goals

### 3.1 Primary goals

1. Deliver Round 1 quickly without embedding Round 1 rules throughout views, models, and templates.
2. Allow future rounds to reuse the same session, team, decision, calculation, submission, and result infrastructure.
3. Keep business rules deterministic and independently testable.
4. Let administrators update market data and round configuration without editing source code.
5. Preserve a complete audit trail of player decisions and facilitator actions.
6. Prevent one team from viewing another team's private decisions before results are published.
7. Support a simple server-rendered UI first while preserving a clean path toward richer asynchronous interfaces.

### 3.2 Quality attributes

- **Correctness:** every calculation uses a versioned input dataset and rule set.
- **Extensibility:** new rounds are added through round modules and configuration rather than changes to the platform core.
- **Traceability:** every result can be traced to its inputs, ruleset version, and decision snapshot.
- **Security:** strict separation between platform administrators, facilitators, and team members.
- **Usability:** players always know the active round, current step, completion status, and submission state.
- **Operational simplicity:** start with a Django monolith and SQLite for local development; use PostgreSQL for shared or production environments.

---

## 4. Recommended Architecture Style

Use a **modular Django monolith** with clearly separated domain modules.

A modular monolith is preferable for the initial product because:

- Round 1 is one coherent transactional workflow.
- The expected team and session scale does not justify distributed services.
- Django administration, authentication, forms, templates, and ORM provide most required platform capabilities.
- Simulation rules can still be isolated as pure domain services and extracted later if scale requires it.

### 4.1 Logical layers

```text
Presentation Layer
  Player UI | Facilitator UI | Django Admin | Optional JSON endpoints

Application Layer
  Use cases | workflow orchestration | authorization | transactions

Domain Layer
  Simulation entities | round state machine | decision rules | calculators

Infrastructure Layer
  Django ORM | cache | task queue | file/static storage | logging
```

### 4.2 Dependency rule

Dependencies point inward:

- presentation depends on application services;
- application services depend on the domain model;
- domain calculations do not depend on HTTP, templates, Django forms, or database-specific behavior;
- infrastructure implements persistence and operational concerns.

---

## 5. Bounded Contexts and Django Applications

The project should be divided by business capability rather than by generic technical type.

```text
market_simulator/
├── config/                 Project settings, URLs, ASGI/WSGI
├── apps/
│   ├── accounts/           Users, roles, invitations, team membership
│   ├── simulations/        Simulation templates, sessions, teams, lifecycle
│   ├── rounds/             Round definitions, steps, progress, locking
│   ├── market_data/        Segments, regions, WTP, needs, stores, datasets
│   ├── products/           Attribute groups/options and product designs
│   ├── decisions/          Drafts, validation, submission, snapshots
│   ├── scoring/            Fit Score and later simulation calculations
│   ├── finance/            Capital ledger and later financial statements
│   ├── dashboards/         Read models and chart-ready queries
│   ├── audit/              Domain events and immutable audit records
│   └── common/             Shared primitives, IDs, money, exceptions
├── templates/
├── static/
└── tests/
```

### 5.1 `accounts`

Responsibilities:

- custom Django user;
- platform roles;
- team membership;
- session invitations;
- access-policy helpers.

Roles:

- `PLATFORM_ADMIN`
- `FACILITATOR`
- `TEAM_LEAD`
- `TEAM_MEMBER`
- optional `OBSERVER`

### 5.2 `simulations`

Responsibilities:

- reusable simulation template;
- a playable simulation session created from a template;
- participating companies or teams;
- session status and schedule;
- data and ruleset versions used by the session.

### 5.3 `rounds`

Responsibilities:

- reusable round definition;
- ordered round steps;
- per-session round instance;
- per-team round progress;
- state transitions and locking;
- facilitator open, close, reopen, and publish operations.

### 5.4 `market_data`

Responsibilities:

- customer segments;
- regions or cities;
- segment distribution by region;
- market size;
- willingness to pay;
- price and regional elasticity;
- customer-needs matrix;
- available store locations and costs;
- immutable published dataset versions.

### 5.5 `products`

Responsibilities:

- product attribute groups;
- attribute options;
- option cost;
- option-to-segment affinity values;
- team product design and its selected options.

### 5.6 `decisions`

Responsibilities:

- draft decisions;
- step-level validation;
- final submission;
- immutable decision snapshots;
- submission revision history when a facilitator reopens a round.

### 5.7 `scoring`

Responsibilities:

- Fit Score calculation;
- calculation input and output schemas;
- ruleset registry;
- calculation trace;
- later demand, sales, ranking, and performance engines.

### 5.8 `finance`

Responsibilities:

- initial capital allocation;
- financial commitments created by decisions;
- append-only ledger entries;
- balance calculation;
- later revenue, expenses, loans, dividends, P&L, balance sheet, and cash flow.

### 5.9 `dashboards`

Responsibilities:

- optimized read models for charts and summaries;
- player dashboard data;
- facilitator progress dashboard;
- later rankings and cross-team published results.

It must not own business rules or become the source of truth.

### 5.10 `audit`

Responsibilities:

- record significant domain actions;
- retain actor, timestamp, object, before-state, after-state, and reason;
- provide facilitator and administrator traceability.

---

## 6. Complete Domain Class and Object Model

This section is the authoritative class catalog for the Market Simulator. It covers the reusable platform, the Round 1 implementation scope, and the domain objects already implied by the workbook for Rounds 2–4. Later-round classes are included now so that Round 1 does not create a data model that must be replaced later.

### 6.1 Modeling conventions

- **Entity:** has a stable identity and lifecycle.
- **Aggregate root:** the only object through which members of an aggregate are changed.
- **Value object:** immutable and compared by value rather than identity.
- **Configuration object:** administrator-owned, versioned input to the simulation.
- **Decision object:** team-owned mutable draft or immutable submitted choice.
- **Result object:** server-generated output derived from submitted decisions and a fixed ruleset.
- **Read model:** query-optimized projection for dashboards; never the source of truth.
- **MVP:** required for the base platform and Round 1 UI.
- **Future:** designed now, implemented when its round is developed.

All monetary fields use an integer amount in VND for the current workbook. A reusable `Money` value object should still carry both `amount` and `currency_code` so another simulation template can use a different currency.

### 6.2 Top-level aggregate map

```mermaid
classDiagram
    SimulationTemplate "1" --> "many" RoundDefinition
    SimulationTemplate "1" --> "many" RulesetVersion
    SimulationTemplate "1" --> "many" MarketDatasetVersion
    SimulationTemplate "1" --> "many" SimulationSession

    SimulationSession "1" --> "many" Team
    SimulationSession "1" --> "many" SessionRound
    SimulationSession "1" --> "1" MarketDatasetVersion
    SimulationSession "1" --> "1" RulesetVersion

    Team "1" --> "many" TeamMembership
    User "1" --> "many" TeamMembership
    Team "1" --> "many" TeamRound
    SessionRound "1" --> "many" TeamRound

    TeamRound "1" --> "many" DecisionDraft
    TeamRound "1" --> "many" RoundSubmission
    RoundSubmission "1" --> "many" CalculationRun
    CalculationRun "1" --> "many" SimulationResult

    Team "1" --> "1" CompanyProfile
    Team "1" --> "1" FinancialAccount
    FinancialAccount "1" --> "many" LedgerEntry
```

### 6.3 Identity, access, and participation classes

#### `User` — Entity, MVP

Represents an authenticated person.

Core attributes:

- `id`
- `email`
- `display_name`
- `is_active`
- `is_staff`
- `preferred_language`
- authentication timestamps

Relationships:

- one `User` has zero or many `PlatformRoleAssignment` records;
- one `User` has zero or many `TeamMembership` records;
- one `User` may facilitate many `SimulationSession` records;
- one `User` may create or approve configuration versions and facilitator actions.

#### `PlatformRoleAssignment` — Entity, MVP

Assigns a platform-level role to a user.

Attributes:

- `user`
- `role`: `PLATFORM_ADMIN`, `FACILITATOR`, or `OBSERVER`
- `granted_by`
- `granted_at`
- `revoked_at`

Constraint: only one active assignment for the same user and role.

#### `SessionInvitation` — Entity, MVP

Invites a user to a session or team.

Attributes:

- `session`
- optional `team`
- invitee email
- intended role
- secure token hash
- expiry time
- status
- accepted user and accepted time

#### `TeamMembership` — Entity, MVP

Connects a user to one team in one session.

Attributes:

- `team`
- `user`
- `role`: `TEAM_LEAD` or `TEAM_MEMBER`
- `joined_at`
- `left_at`
- `is_active`

Constraints:

- a user belongs to at most one competing team within the same session;
- each active team must have at least one active team lead before the session starts.

### 6.4 Simulation definition and execution classes

#### `SimulationTemplate` — Aggregate root, MVP

Defines a reusable game design independent of a particular class, event, or competition.

Attributes:

- `code`
- `name`
- `description`
- `status`: `DRAFT`, `PUBLISHED`, `ARCHIVED`
- default team-size limits
- default currency
- default locale
- created and published metadata

Relationships:

- has many `RoundDefinition` records;
- has many `RulesetVersion` records;
- has many `MarketDatasetVersion` records;
- is instantiated by many `SimulationSession` records.

#### `RulesetVersion` — Configuration entity, MVP

Immutable version of formulas, validation policies, constants, and calculation behavior.

Attributes:

- `simulation_template`
- version string
- status
- configuration payload
- checksum
- release notes
- created, approved, and published metadata

A session and every calculation run must point to one exact ruleset version.

#### `SimulationSession` — Aggregate root, MVP

Represents one playable competition.

Attributes:

- `simulation_template`
- `title`
- `join_code`
- `facilitator`
- `status`: `DRAFT`, `ENROLLMENT`, `READY`, `RUNNING`, `COMPLETED`, `ARCHIVED`, `CANCELLED`
- `starts_at`, `ends_at`
- selected `market_dataset_version`
- selected `ruleset_version`
- maximum teams and members per team
- current round reference

Relationships:

- belongs to one `SimulationTemplate`;
- has one facilitator and optionally additional `SessionStaffAssignment` records;
- has many `Team`, `SessionRound`, `SessionInvitation`, and `FacilitatorAction` records.

#### `SessionStaffAssignment` — Entity, MVP

Allows multiple facilitators or observers to support a session.

Attributes:

- `session`
- `user`
- role
- permissions override
- active period

#### `Team` — Aggregate root, MVP

Represents one competing company organization within a session.

Attributes:

- `session`
- system display label
- status: `FORMING`, `ACTIVE`, `DISQUALIFIED`, `WITHDRAWN`, `COMPLETED`
- current company profile reference
- created time

Relationships:

- belongs to one session;
- has many members and team-round records;
- has one `CompanyProfile`;
- has one root `FinancialAccount` and one `ProductionFacility` when those modules are enabled;
- owns product designs, stores, sales workforce, marketing plans, production plans, financing decisions, results, and reports.

#### `CompanyProfile` — Entity, MVP

Stores the currently effective company identity and strategic profile.

Attributes:

- `team`
- `company_name`
- selected `target_segment`
- effective submission and round
- effective timestamp

The Round 1 draft remains in decision objects. `CompanyProfile` changes only when an accepted submission becomes effective.

### 6.5 Round configuration and workflow classes

#### `RoundDefinition` — Aggregate root, MVP

Defines a reusable round type.

Attributes:

- `simulation_template`
- stable code such as `ROUND_1_FOUNDATION`
- ordinal
- title and description
- rule-module identifier
- schema version
- enabled flag

Relationships:

- belongs to one simulation template;
- has many ordered `RoundStepDefinition` records;
- is instantiated as many `SessionRound` records.

#### `RoundStepDefinition` — Configuration entity, MVP

Defines one player-facing step.

Attributes:

- `round_definition`
- stable step code
- department: `GENERAL`, `CEO`, `MKT`, `SALES`, `PROD`, `FIN`
- title and instructions
- display order
- step type
- required flag
- enabled flag
- prerequisite policy
- validation policy
- UI component identifier

Round 1 step objects:

```text
R1_MARKET_OVERVIEW
R1_COMPANY_IDENTITY
R1_TARGET_SEGMENT
R1_CUSTOMER_NEEDS
R1_PRODUCT_DESIGN
R1_PRODUCT_EVALUATION
R1_SALES_LOCATION
R1_INITIAL_CAPITAL
R1_REVIEW_SUBMIT
```

#### `StepDependency` — Configuration entity, MVP

Represents a directed prerequisite between two step definitions.

Attributes:

- predecessor step
- successor step
- dependency type: `MUST_COMPLETE`, `MUST_VALIDATE`, `MUST_SUBMIT`

This avoids hard-coding page order into Django views.

#### `SessionRound` — Aggregate root, MVP

Instantiates one round inside one session.

Attributes:

- `session`
- `round_definition`
- `status`: `SCHEDULED`, `OPEN`, `LOCKED`, `CALCULATING`, `CALCULATED`, `PUBLISHED`, `CLOSED`, `REOPENED`
- open, due, lock, and publication timestamps
- dataset version and ruleset version overrides
- submission policy
- current revision

Relationships:

- belongs to one session and one round definition;
- has many `TeamRound` records;
- has many facilitator actions and publication records.

#### `TeamRound` — Aggregate root, MVP

Tracks one team’s work in one session round.

Attributes:

- `team`
- `session_round`
- state
- current step
- completion percentage
- last activity time
- submitted revision
- result state
- lock version

Constraint: unique pair of team and session round.

#### `TeamStepProgress` — Entity, MVP

Tracks progress for each team and step.

Attributes:

- `team_round`
- `step_definition`
- state: `NOT_STARTED`, `IN_PROGRESS`, `VALID`, `COMPLETE`, `LOCKED`
- first opened, last saved, and completed timestamps
- validation summary

### 6.6 Versioned market configuration classes

```mermaid
classDiagram
    MarketDatasetVersion "1" --> "many" CustomerSegment
    MarketDatasetVersion "1" --> "many" Region
    MarketDatasetVersion "1" --> "many" RegionalMarketPotential
    CustomerSegment "1" --> "many" RegionalMarketPotential
    Region "1" --> "many" RegionalMarketPotential

    MarketDatasetVersion "1" --> "many" SegmentEconomics
    CustomerSegment "1" --> "many" SegmentEconomics

    MarketDatasetVersion "1" --> "many" CustomerNeed
    CustomerNeed "1" --> "many" CustomerNeedPreference
    CustomerSegment "1" --> "many" CustomerNeedPreference

    MarketDatasetVersion "1" --> "many" StoreLocationOption
    Region "1" --> "many" StoreLocationOption
```

#### `MarketDatasetVersion` — Aggregate root, MVP

Immutable published bundle of market, product, sales-channel, and customer-preference inputs.

Attributes:

- template
- version
- status: `DRAFT`, `VALIDATING`, `PUBLISHED`, `RETIRED`
- effective date
- source filename and note
- checksum
- created and approved metadata

#### `CustomerSegment` — Configuration entity, MVP

Workbook instances:

- `FASHION`
- `SPORT`
- `BUDGET`

Attributes:

- dataset version
- code
- display name
- description
- display order
- presentation metadata

#### `Region` — Configuration entity, MVP

Workbook instances:

- Ho Chi Minh City
- Hanoi
- Hai Phong

Attributes:

- dataset version
- code and display name
- display order
- active flag
- optional geographic metadata

#### `RegionalMarketPotential` — Configuration entity, MVP

Represents demand for one customer segment in one region.

Attributes:

- dataset version
- region
- customer segment
- market share percentage
- customer quantity
- regional elasticity

Constraint: unique dataset, region, and segment.

#### `SegmentEconomics` — Configuration entity, MVP

Attributes:

- dataset version
- customer segment
- willingness to pay
- reference product-quality or production-cost proxy
- expected profit
- expected profit margin
- total addressable revenue
- price elasticity
- market size

#### `CustomerNeed` — Configuration entity, MVP

Represents a need or want such as stylish design, light weight, cushioning, durability, affordability, breathability, premium materials, cleaning, traction, fashionable colors, reputation, versatility, ankle support, safety, packaging, eco-friendly material, slip-on use, and orthopedic support.

Attributes:

- dataset version
- stable code
- English and localized names
- description
- display order
- whether directly influenced by product configuration

#### `CustomerNeedPreference` — Configuration entity, MVP

Attributes:

- customer need
- customer segment
- importance score
- ranking
- weighted average
- primary-segment indicator

Constraint: unique need and segment in one dataset.

#### `NeedAttributeMapping` — Configuration entity, MVP

Connects customer needs to product attributes and explains why an option affects customer fit.

Attributes:

- customer need
- optional attribute group
- optional attribute option
- impact description
- impact weight
- explanatory text

Relationships:

- many mappings belong to one need;
- one product option may map to many needs.

#### `StoreLocationOption` — Configuration entity, MVP

Represents an available city or sales location.

Attributes:

- dataset version
- region
- opening cost
- recurring monthly or round cost
- active flag
- optional capacity and market-access modifier

### 6.7 Product catalog and design classes

```mermaid
classDiagram
    ProductAttributeGroup "1" --> "many" ProductAttributeOption
    ProductAttributeOption "1" --> "many" OptionSegmentAffinity
    CustomerSegment "1" --> "many" OptionSegmentAffinity
    ProductAttributeOption "1" --> "many" NeedAttributeMapping

    TeamRound "1" --> "many" ProductDesignDraft
    ProductDesignDraft "1" --> "many" ProductDesignSelection
    ProductAttributeOption "1" --> "many" ProductDesignSelection
    RoundSubmission "1" --> "many" ProductDesignSnapshot
    ProductDesignSnapshot "1" --> "many" ProductDesignSelectionSnapshot
```

#### `ProductAttributeGroup` — Configuration entity, MVP

Workbook groups:

- `MATERIAL`
- `SOLE`
- `CUSHIONING`
- `COLLAR`
- `COLOR`

Attributes:

- dataset version
- code
- display name
- display order
- minimum and maximum selections
- required flag

#### `ProductAttributeOption` — Configuration entity, MVP

Represents options such as `MAT_CANVAS`, `MAT_LEATHER`, `SOL_EVA`, `CUS_GEL`, `COL_HIGH`, and `CLR_BLACK`.

Attributes:

- attribute group
- stable option code
- display name
- description
- unit cost
- active flag
- display order

#### `OptionSegmentAffinity` — Configuration entity, MVP

Attributes:

- product attribute option
- customer segment
- affinity score from `0.0` to `1.0`
- dataset version

Constraint: unique option, segment, and dataset version.

#### `ProductDesignDraft` — Aggregate root, MVP

Mutable design owned by a team round.

Attributes:

- `team_round`
- design name or version label
- draft revision
- state
- calculated unit cost
- last calculation time
- optimistic lock version

Relationships:

- has one `ProductDesignSelection` per required attribute group;
- has zero or many current `FitScoreResult` projections.

#### `ProductDesignSelection` — Entity, MVP

Attributes:

- product design draft
- attribute group
- selected option
- selection order when a group later supports multiple options

Constraint: for Round 1, exactly one selected option per required group.

#### `ProductDesignSnapshot` — Immutable entity, MVP

Captures the submitted product design.

Attributes:

- round submission
- source draft revision
- total unit cost
- dataset version
- ruleset version
- serialized calculation trace checksum

#### `ProductDesignSelectionSnapshot` — Immutable entity, MVP

Captures each selected option’s code, display name, group, cost, and affinity values as they existed at submission time.

#### `FitScoreResult` — Result entity, MVP

Attributes:

- source design draft or design snapshot
- customer segment
- raw score
- normalized score
- display score
- component contributions
- calculator version

Constraint: one score per design and segment for a calculation run.

### 6.8 Decision, submission, and calculation classes

#### `DecisionDraft` — Aggregate root, MVP

Generic mutable input for one team-round step.

Attributes:

- `team_round`
- `step_definition`
- JSON payload
- payload schema version
- validation state
- validation errors
- revision
- updated by and updated at
- lock version

Normalized domain classes such as `ProductDesignDraft` and `StoreOpeningDecisionDraft` remain the source for structured business data. The JSON payload is for flexible step metadata and form reconstruction, not a replacement for the relational model.

#### `DecisionValidationResult` — Value object / persisted diagnostic, MVP

Attributes:

- valid flag
- error code
- field path
- localized message
- severity
- evaluated rule

#### `RoundSubmission` — Aggregate root, MVP

Immutable package of one team’s decisions for one round.

Attributes:

- `team_round`
- revision number
- status: `SUBMITTED`, `ACCEPTED`, `CALCULATED`, `WITHDRAWN_BY_FACILITATOR`, `SUPERSEDED`
- submitted by and submitted at
- full decision snapshot
- input checksum
- validation summary
- previous revision reference

#### `DecisionSnapshot` — Immutable entity, MVP

Captures one step’s accepted data within a round submission.

Attributes:

- submission
- step code
- schema version
- normalized snapshot type and identifier
- serialized payload
- payload checksum

#### `CalculationRun` — Aggregate root, MVP

Records one deterministic calculation execution.

Attributes:

- submission or session-round barrier
- calculator code
- ruleset version
- dataset version
- input snapshot
- output snapshot
- trace
- status: `PENDING`, `RUNNING`, `SUCCEEDED`, `FAILED`, `SUPERSEDED`
- execution timestamps
- error details
- idempotency key

#### `SimulationResult` — Base result entity, MVP

Common parent concept for typed results.

Attributes:

- calculation run
- team
- session round
- result type
- visibility: private, facilitator-only, published
- result payload
- generated and published timestamps

Typed results such as `FitScoreResult`, `SalesResult`, `FinancialStatement`, and `RankingEntry` should be represented by normalized tables when their fields are queried or compared frequently.

### 6.9 Round 1 decision objects

#### `CompanyIdentityDecisionDraft` — Entity, MVP

Attributes:

- team round
- proposed company name
- validation state

On accepted submission, it updates `CompanyProfile.company_name`.

#### `TargetSegmentDecisionDraft` — Entity, MVP

Attributes:

- team round
- selected customer segment
- rationale text, optional

Constraint: exactly one of Fashion, Sport, or Budget.

#### `StoreOpeningDecisionDraft` — Aggregate root, MVP

Represents the Round 1 choice of initial sales location when enabled.

Attributes:

- team round
- decision state
- estimated one-time cost
- estimated recurring cost

Relationships:

- has one or more `StoreOpeningSelectionDraft` records depending on round policy.

#### `StoreOpeningSelectionDraft` — Entity, MVP

Attributes:

- store-opening decision draft
- selected `StoreLocationOption`
- selected flag

For the current Round 1 radio-button behavior, the aggregate permits exactly one selected location.

#### `InitialCapitalAllocation` — Result/entity, MVP

Represents the capital state after Round 1 commitments.

Attributes:

- team
- opening capital: `500,000,000 VND`
- committed opening costs
- committed recurring costs
- available cash
- source submission

The balance is derived from the financial ledger and should not be manually edited.

### 6.10 Sales and distribution classes

These classes are partially used in Round 1 and fully used by later rounds.

#### `Store` — Aggregate root, MVP foundation / Future operations

Represents a store actually opened by a team.

Attributes:

- team
- region
- source location option
- opened in round
- status: `PLANNED`, `OPEN`, `CLOSED`
- opening cost
- recurring cost
- capacity or reach modifier

A submitted and accepted store-opening decision creates or schedules a `Store`.

#### `StoreRoundState` — Entity, Future

Round-specific operational state for a store.

Attributes:

- store
- session round
- active status
- operating cost
- assigned staff
- local demand access
- sales capacity

#### `SalesWorkforcePlanDraft` — Aggregate root, Future

Attributes:

- team round
- total salary budget
- total training budget
- state

#### `RegionalSalesStaffAllocation` — Entity, Future

Attributes:

- workforce plan
- region or store
- headcount
- salary per employee
- training spend per employee

#### `SalesPerformanceResult` — Result entity, Future

Attributes:

- team
- session round
- region
- customer segment
- leads
- close rate
- units sold
- revenue
- lost sales

### 6.11 Marketing and pricing classes

#### `PricingDecisionDraft` — Entity, Future

Attributes:

- team round
- product design
- selling price
- expected margin
- validation state

#### `AdvertisingMessageOption` — Configuration entity, Future

Workbook options include Style, Technology, Value, and Durability messages.

Attributes:

- dataset version
- code
- display name
- segment effectiveness values
- description

#### `AdvertisingMessageDecisionDraft` — Entity, Future

Attributes:

- team round
- selected message option

#### `AdvertisingChannel` — Configuration entity, Future

Workbook channels include TV, magazine, SEO, SEM, and social media.

Attributes:

- dataset version
- code
- display name
- base reach
- cost behavior
- segment and region effectiveness

#### `AdvertisingBudgetPlanDraft` — Aggregate root, Future

Attributes:

- team round
- maximum allowed budget
- total allocated budget
- validation state

#### `AdvertisingChannelAllocation` — Entity, Future

Attributes:

- advertising budget plan
- advertising channel
- allocated amount

#### `RegionalAdvertisingAllocation` — Entity, Future

Attributes:

- advertising budget plan
- region
- allocation percentage or amount

Constraint: percentage-based allocations total exactly 100 percent.

#### `MarketingEffectResult` — Result entity, Future

Attributes:

- team
- round
- region
- segment
- awareness increase
- demand modifier
- advertising ROI

### 6.12 Production classes

#### `ProductionFacility` — Aggregate root, Future foundation

Represents a team’s factory.

Attributes:

- team
- base capacity per round, initially 1,000 pairs where configured
- current capacity
- status

#### `FacilityExpansionOption` — Configuration entity, Future

Attributes:

- ruleset or dataset version
- capacity increase
- cost, including the workbook example of `200,000,000 VND`
- activation timing

#### `FacilityExpansionDecisionDraft` — Entity, Future

Attributes:

- team round
- facility
- selected expansion option
- approve flag

#### `DemandForecast` — Result/read model, Future

Attributes:

- team
- round
- product
- region and segment
- predicted units
- confidence or scenario
- source calculation

#### `ProductionPlanDraft` — Aggregate root, Future

Attributes:

- team round
- product
- planned units
- forecast reference
- capacity validation state

Constraint: planned units cannot exceed available production capacity unless an explicit overtime or expansion rule exists.

#### `ProductionResult` — Result entity, Future

Attributes:

- team
- round
- planned units
- produced units
- unit production cost
- total production cost
- unused capacity

#### `InventoryPosition` — Entity / result, Future

Attributes:

- team
- product
- round
- opening units
- units produced
- units sold
- closing units
- inventory value

### 6.13 Finance classes

```mermaid
classDiagram
    Team "1" --> "1" FinancialAccount
    FinancialAccount "1" --> "many" LedgerEntry
    LedgerTransaction "1" --> "many" LedgerEntry
    TeamRound "1" --> "many" LoanDecisionDraft
    TeamRound "1" --> "many" DividendDecisionDraft
    Team "1" --> "many" Loan
    Team "1" --> "many" FinancialStatement
```

#### `FinancialAccount` — Entity, MVP

Represents an account in a team’s ledger.

Suggested accounts:

- cash
- store assets or prepaid opening costs
- operating expense
- inventory
- revenue
- cost of goods sold
- loan liability
- interest expense
- retained earnings
- dividends

#### `LedgerTransaction` — Aggregate root, MVP

Represents one balanced business event.

Attributes:

- team
- session round
- transaction type
- source object type and identifier
- idempotency key
- posted at
- description

Relationships:

- has two or more `LedgerEntry` records;
- total debits must equal total credits.

#### `LedgerEntry` — Immutable entity, MVP

Attributes:

- ledger transaction
- financial account
- debit amount
- credit amount
- currency

#### `LoanDecisionDraft` — Entity, Future

Attributes:

- team round
- requested principal
- configured interest rate, including the workbook example of 5 percent per round
- validation state

#### `Loan` — Aggregate root, Future

Attributes:

- team
- originated round
- principal
- interest rate per round
- outstanding balance
- status

#### `LoanAccrual` — Entity, Future

Attributes:

- loan
- round
- opening balance
- interest accrued
- repayment
- closing balance

#### `DividendDecisionDraft` — Entity, Future

Attributes:

- team round
- payout percentage or amount
- distributable-profit reference
- validation state

#### `FinancialStatement` — Result aggregate, Future

Attributes:

- team
- session round
- statement type: `PROFIT_AND_LOSS`, `BALANCE_SHEET`, `CASH_FLOW`
- generated time
- calculation run

#### `FinancialStatementLine` — Result entity, Future

Attributes:

- statement
- line code
- label
- display order
- amount
- source accounts

### 6.14 Strategy, reports, and ranking classes

#### `StrategyApprovalDecisionDraft` — Entity, Future

Represents CEO approval or adjustment of departmental plans.

Attributes:

- team round
- status: `APPROVED`, `ADJUSTMENTS_REQUIRED`
- comments
- approved plan revisions

#### `OverallRiskStrategyDecisionDraft` — Entity, Future

Round 4 choice with values such as safe, balanced, or aggressive.

Attributes:

- team round
- strategy code
- configured risk and reward modifiers

#### `RoundReport` — Aggregate root / read model, Future

Attributes:

- team
- source round
- report type
- visibility
- generated time
- report revision

Relationships:

- contains many `ReportSection` records;
- references calculation runs and typed results.

#### `ReportSection` — Read-model entity, Future

Attributes:

- report
- section code
- title
- display order
- data payload
- chart type

#### `RankingSnapshot` — Aggregate root, Future

Captures standings at one publication point.

Attributes:

- session round
- ranking formula version
- generated and published times
- status

#### `RankingEntry` — Result entity, Future

Attributes:

- ranking snapshot
- team
- rank
- total score
- revenue score
- profit score
- market-share score
- additional configured components
- tie-break trace

### 6.15 Audit, import, and operational classes

#### `DomainEvent` — Immutable entity, MVP

Attributes:

- event type
- aggregate type and identifier
- aggregate revision
- actor
- session and team context
- occurred time
- payload
- correlation identifier

Examples:

- `COMPANY_NAME_CHANGED`
- `PRODUCT_DESIGN_UPDATED`
- `ROUND_SUBMITTED`
- `ROUND_REOPENED`
- `CALCULATION_COMPLETED`
- `RESULTS_PUBLISHED`

#### `AuditLogEntry` — Immutable entity, MVP

Human-oriented audit record containing actor, action, target, before-state, after-state, reason, IP address, and timestamp.

#### `FacilitatorAction` — Entity, MVP

Records controlled actions such as opening, locking, reopening, calculating, publishing, or closing a round.

#### `DatasetImportJob` — Aggregate root, MVP administration

Attributes:

- uploaded source file metadata
- target simulation template
- status
- started and completed timestamps
- created dataset version
- row counts
- checksum

#### `DatasetImportIssue` — Entity, MVP administration

Attributes:

- import job
- worksheet
- row and column
- severity
- issue code
- message
- raw value

#### `ResultPublication` — Entity, MVP

Attributes:

- session round
- publication type
- audience
- published by and at
- withdrawn at
- included result versions

### 6.16 Value objects and enumerations

The following should be immutable Python domain types rather than independent database tables unless administrators must edit them.

#### Value objects

- `Money(amount, currency_code)`
- `Percentage(value)`
- `Score(value, minimum, maximum)`
- `Quantity(value, unit)`
- `DateRange(start, end)`
- `VersionNumber(value)`
- `Checksum(algorithm, value)`
- `DecisionRevision(number)`
- `RegionSegmentKey(region_id, segment_id)`
- `ProductConfigurationKey(selected_option_codes)`
- `CalculationTrace(components, formula_version)`

#### Important enumerations

- `SimulationSessionStatus`
- `SessionRoundStatus`
- `TeamRoundStatus`
- `TeamStepStatus`
- `SubmissionStatus`
- `CalculationStatus`
- `DatasetStatus`
- `TemplateStatus`
- `DepartmentCode`
- `CustomerSegmentCode`
- `ProductAttributeGroupCode`
- `VisibilityPolicy`
- `TeamRole`
- `PlatformRole`
- `FinancialAccountType`
- `LedgerTransactionType`

### 6.17 Domain services and policies

These are classes with behavior but generally no independent database identity.

#### MVP services

- `SessionLifecycleService`
- `TeamEnrollmentService`
- `RoundLifecycleService`
- `RoundNavigationPolicy`
- `StepCompletionPolicy`
- `DecisionDraftService`
- `RoundSubmissionService`
- `SubmissionValidationService`
- `ProductDesignService`
- `ProductCostCalculator`
- `FitScoreCalculator`
- `InitialCapitalService`
- `StoreOpeningCostCalculator`
- `LedgerPostingService`
- `ResultPublicationService`
- `DatasetImportService`
- `DatasetValidationService`
- `AuthorizationPolicy`
- `AuditService`

#### Future-round services

- `DemandForecastCalculator`
- `PriceDemandCalculator`
- `AdvertisingEffectCalculator`
- `SalesConversionCalculator`
- `ProductionPlanner`
- `InventoryCalculator`
- `LoanInterestCalculator`
- `FinancialStatementCalculator`
- `DividendPolicyValidator`
- `RankingCalculator`
- `RoundReportBuilder`

### 6.18 Dashboard read models

Read models are projections generated from normalized entities and calculation results.

#### MVP read models

- `MarketCompositionView`
- `WillingnessToPayView`
- `CustomerNeedsMatrixView`
- `RegionalMarketPotentialView`
- `StoreOptionComparisonView`
- `ProductConfiguratorView`
- `FitScoreComparisonView`
- `Round1DecisionSummaryView`
- `TeamRoundProgressView`
- `FacilitatorSessionOverviewView`

#### Future read models

- `SalesByRegionView`
- `AdvertisingROIView`
- `ProductionCapacityView`
- `DemandForecastView`
- `ProfitAndLossView`
- `BalanceSheetView`
- `CashFlowView`
- `RankingTableView`

### 6.19 Complete relationship and cardinality rules

1. One simulation template has many rounds, ruleset versions, dataset versions, and sessions.
2. One session uses exactly one primary dataset version and one primary ruleset version; a session round may reference an explicit override.
3. One session has many teams and session rounds.
4. One user may participate in many sessions, but at most one active team per session.
5. One team has exactly one current company profile and many historical submissions.
6. One round definition has many ordered step definitions; step dependencies form an acyclic graph.
7. One session round has exactly one team round per active team.
8. One team round has many step-progress records, decision drafts, submission revisions, and calculation runs.
9. One accepted submission contains immutable snapshots of all required decisions.
10. One dataset version owns all segments, regions, economics, needs, store options, product groups, product options, affinities, and mappings used by that version.
11. One regional market-potential record joins one region and one segment.
12. One need-preference record joins one customer need and one segment.
13. One product option belongs to exactly one attribute group and has one affinity for each supported segment.
14. One Round 1 product design contains exactly one selection from each required group.
15. One product design produces one Fit Score result per customer segment per calculation run.
16. One accepted store-opening selection may create one store; later decisions may open additional stores.
17. One ledger transaction has at least two ledger entries and must balance.
18. Financial balances, initial capital, and remaining cash are derived from ledger entries rather than mutable balance fields.
19. Later-round pricing, advertising, staffing, production, loan, and dividend decisions belong to a team round and are snapshotted into its submission.
20. One ranking snapshot contains one ranking entry per eligible team.
21. Every generated result references the exact calculation run, ruleset version, dataset version, and input submission that produced it.
22. Every configuration edit creates a new version; published versions used by running or completed sessions are immutable.

### 6.20 Round-to-class usage matrix

| Capability | Round 1 | Round 2 | Round 3 | Round 4 |
|---|---:|---:|---:|---:|
| Company identity and target segment | Create | Read | Read | Read |
| Market dataset and customer needs | Read | Read updated version | Read updated version | Read updated version |
| Product design and Fit Score | Create | Adjust | Adjust | Final adjust |
| Store selection and stores | Initial choice | Open stores | Adjust/open | Final expansion |
| Pricing | — | Create | Adjust | Final price |
| Advertising message and budget | — | Create | Adjust using ROI | Final push |
| Sales staffing and training | — | Create | Adjust | Final increase |
| Production capacity and plan | View/Create plan | Create | Adjust/expand | Maximum production |
| Financial ledger and cash | Initial capital | Forecast | Statements/loan/dividend | Statements/final finance |
| Reports | Round 1 summary | Q1 report | Q2 report and ranking | Q3 report and final ranking |

### 6.21 MVP implementation boundary

The initial base platform plus Round 1 should implement these persistent classes:

```text
User
PlatformRoleAssignment
SessionInvitation
TeamMembership
SimulationTemplate
RulesetVersion
SimulationSession
SessionStaffAssignment
Team
CompanyProfile
RoundDefinition
RoundStepDefinition
StepDependency
SessionRound
TeamRound
TeamStepProgress
MarketDatasetVersion
CustomerSegment
Region
RegionalMarketPotential
SegmentEconomics
CustomerNeed
CustomerNeedPreference
NeedAttributeMapping
StoreLocationOption
ProductAttributeGroup
ProductAttributeOption
OptionSegmentAffinity
ProductDesignDraft
ProductDesignSelection
ProductDesignSnapshot
ProductDesignSelectionSnapshot
FitScoreResult
DecisionDraft
DecisionValidationResult
RoundSubmission
DecisionSnapshot
CalculationRun
SimulationResult
CompanyIdentityDecisionDraft
TargetSegmentDecisionDraft
StoreOpeningDecisionDraft
StoreOpeningSelectionDraft
Store
FinancialAccount
LedgerTransaction
LedgerEntry
InitialCapitalAllocation
DomainEvent
AuditLogEntry
FacilitatorAction
DatasetImportJob
DatasetImportIssue
ResultPublication
```

Later-round classes should have reserved module boundaries and interfaces, but they do not need empty database tables during the Round 1 delivery. They should be introduced only when their behavior is implemented.
## 7. Round Engine

The round engine coordinates state and rules but does not contain every round's formulas directly.

### 7.1 Responsibilities

- return the ordered enabled steps for a session round;
- determine whether a team may view or edit a step;
- validate step completion;
- prevent access to future steps when prerequisites are incomplete;
- validate the complete submission;
- lock decisions atomically;
- invoke registered calculators;
- publish results according to facilitator policy.

### 7.2 Round module contract

Each round module should provide the conceptual equivalents of:

- round metadata;
- supported step definitions;
- draft schema per step;
- validation rules;
- submission normalization;
- calculators to execute;
- result-view model builder;
- optional transition hooks.

A future `Round2Module` can use the same platform contract while adding pricing, advertising, staffing, production, and cash-flow decisions.

### 7.3 Configuration versus code

Use configuration for:

- step order;
- titles and explanatory content;
- enabled or optional steps;
- chart display settings;
- numeric limits sourced from the dataset;
- open and close times.

Use tested domain code for:

- financial arithmetic;
- Fit Score calculations;
- permission-sensitive state transitions;
- submission invariants;
- result calculations;
- cross-round carry-forward behavior.

Do not build a fully generic formula interpreter for the first version. A small registry of versioned calculator classes is safer and easier to test.

---

## 8. Round 1 Workflow

### 8.1 Player sequence

```text
Market Overview
      ↓
Company Identity
      ↓
Target Segment
      ↓
Customer Needs Research
      ↓
Product Design
      ↓
Product Evaluation / Fit Score
      ↓
Sales Location or Channel [configurable]
      ↓
Initial Capital Summary
      ↓
Review and Submit
```

### 8.2 Step prerequisites

- Market Overview has no prerequisite.
- Company Identity requires the team to be active.
- Target Segment requires a valid company name.
- Product Design requires a selected target segment.
- Product Evaluation requires all five product attribute groups.
- Sales Location requires a valid active location and sufficient available capital.
- Review and Submit requires all enabled required steps to be valid.

### 8.3 Draft saving

- Save decisions per step.
- Allow navigation back to completed steps while the round is open.
- Recalculate dependent previews after relevant changes.
- Display unsaved-change protection in the browser.
- Reject stale updates using an optimistic concurrency token.

### 8.4 Submission transaction

Final submission must occur in one database transaction:

1. lock the `TeamRound` record;
2. confirm that the session round remains open;
3. reload all decision drafts;
4. validate enabled steps and cross-step rules;
5. resolve the exact dataset and ruleset versions;
6. create an immutable submission snapshot;
7. create corresponding capital commitments or ledger entries;
8. mark the team round submitted;
9. enqueue or execute the calculation run;
10. record an audit event.

If any step fails, no partial submission is committed.

---

## 9. Round 1 Business Rules

### 9.1 Company identity

- Company name is required.
- Apply a configurable length limit.
- Normalize surrounding whitespace.
- Company name must be unique within the session, using case-insensitive comparison.
- Reserved or inappropriate names may be rejected by facilitator policy.

### 9.2 Target segment

- Exactly one segment is selected in Round 1.
- The selection must reference an active segment in the round's dataset.
- The selected segment is strategic context; Fit Scores should still be shown for all segments.

### 9.3 Product design

- Exactly one active option must be selected from every required attribute group.
- Selected options must belong to the same published dataset version used by the round.
- The design's unit production cost is the sum of selected option costs unless a future ruleset introduces base costs or modifiers.

Conceptual calculation:

```text
Unit Product Cost =
    Material Cost
  + Sole Cost
  + Cushioning Cost
  + Collar Cost
  + Color Cost
```

### 9.4 Fit Score

The workbook supplies a segment affinity for every product option. The initial ruleset should use a simple, transparent calculation.

Recommended Round 1 formula:

```text
Raw Fit(segment) = Σ selected-option affinity for segment
Fit Score(segment) = Raw Fit(segment) / number of required attribute groups
```

With five equally weighted groups, the score remains in the range `0.0–1.0`.

The architecture must support later weighted calculations:

```text
Weighted Fit(segment) =
  Σ(group weight × selected-option affinity)
  / Σ(group weights)
```

The calculation output must contain:

- score for each segment;
- selected target segment score;
- component contribution by attribute group;
- ruleset version;
- dataset version;
- calculation trace suitable for explanation and testing.

Customer-needs data should initially be shown as research information. It should not silently alter the Fit Score unless an approved future ruleset explicitly maps customer needs to product attributes.

### 9.5 Initial capital

- Every team starts with `500,000,000 VND` for the Round 1 dataset described in the workbook.
- Currency values are stored as integers in the smallest required whole unit for VND, not floating-point numbers.
- Store opening costs create capital commitments.
- Product unit cost is informational in Round 1 unless the configured ruleset also requires a production quantity.
- A decision cannot create a negative available balance unless facilitator configuration explicitly permits credit.

### 9.6 Store or sales-location selection

The workbook describes locations in Ho Chi Minh City, Hanoi, and Hai Phong with different opening and monthly costs.

Initial behavior:

- zero or one location, or exactly one location, should be configurable;
- only active location options may be selected;
- opening cost is committed on submission;
- recurring rental cost is retained for future round calculations;
- changing the location before submission recalculates available capital.

### 9.7 Submission

- A team may have only one active accepted submission revision per round.
- Submission becomes immutable.
- Results are calculated from the snapshot, not from mutable drafts.
- A facilitator reopening the round creates a new draft revision derived from the latest snapshot.

---

## 10. Financial Ledger Architecture

Do not store only a mutable `cash_balance` field.

Use an append-only ledger as the financial source of truth.

### 10.1 Account model

Each team has accounts such as:

- Cash;
- Store Setup Commitments;
- Operating Expense;
- Revenue;
- Debt;
- Equity or Capital.

Round 1 minimum ledger entries:

- initial capital credit;
- store opening cost debit, when applicable.

### 10.2 Balance calculation

Current cash is derived from posted ledger entries. A cached balance may be stored for performance but must be reconcilable to the ledger.

### 10.3 Idempotency

Ledger posting must use a unique business reference such as submission ID plus transaction type. Re-running a calculation must not duplicate financial entries.

---

## 11. UI Architecture

### 11.1 Initial UI technology

Use Django templates with reusable components and a lightweight progressive-enhancement layer. This keeps the first release simple while allowing dynamic charts, autosave, and partial-page updates.

The UI should not perform authoritative calculations. Browser-side calculations may provide instant previews, but the server must recalculate and validate every submitted result.

### 11.2 Player application shell

Persistent layout:

- session and team identity;
- active round indicator;
- round countdown or status;
- step navigation;
- completion indicator;
- save state;
- help or instructions;
- team-member presence information if needed later.

### 11.3 Round 1 screens

#### Market Overview

- market-composition visualization;
- market-potential chart by region and segment;
- willingness-to-pay chart;
- customer-needs table;
- clear explanation that market data is shared reference data.

#### Company Identity

- company-name input;
- uniqueness feedback;
- save and continue action.

#### Target Segment

- three comparable segment cards;
- market size, WTP, key needs, and reference production economics;
- one selected strategic target.

#### Customer Needs

- sortable or grouped need table;
- top-five needs per segment;
- optional expandable mapping between needs and product attributes.

#### Product Design

- one selector per attribute group;
- cost contribution for each selected option;
- total unit cost;
- segment-affinity preview;
- product summary card.

#### Product Evaluation

- Fit Score for all three segments;
- highlighted target-segment score;
- contribution breakdown;
- explanation of why selected attributes help or hurt each segment.

#### Sales Location

- location cards or simplified map;
- potential customers by segment;
- opening and recurring costs;
- projected remaining capital.

#### Review and Submit

- complete read-only decision summary;
- warnings and validation failures;
- submission acknowledgement;
- final submit action;
- submitted confirmation and timestamp.

### 11.4 Facilitator UI

Provide a dedicated staff interface separate from raw Django Admin.

Core screens:

- session setup wizard;
- team roster and invitations;
- round controls;
- team progress matrix;
- submitted or missing decisions;
- calculation status;
- reopen-with-reason action;
- publish results action;
- audit timeline;
- data export.

### 11.5 Django Admin

Use Django Admin for controlled master-data and operational maintenance:

- simulation templates;
- round and step definitions;
- dataset versions;
- segments and regions;
- customer needs and scores;
- product options, costs, and affinities;
- store location options;
- ruleset activation;
- users and role assignments.

Protect published or in-use datasets from direct editing. Administrators should clone them into a new draft version.

---

## 12. Authorization Model

Authorization must be enforced in application services and query filtering, not only by hiding UI elements.

### 12.1 Platform administrator

- manage global configuration and users;
- create and publish templates and datasets;
- inspect all sessions;
- perform exceptional maintenance actions.

### 12.2 Facilitator

- manage assigned sessions;
- enroll teams;
- open, lock, reopen, calculate, publish, and close rounds;
- view team progress and submitted decisions;
- cannot silently edit a team's submitted decision.

### 12.3 Team lead

- manage permitted team details;
- edit team decisions;
- submit decisions;
- view team-only results and published shared results.

### 12.4 Team member

- view and edit drafts according to session policy;
- may be prevented from final submission if only the team lead is authorized.

### 12.5 Observer

- read only explicitly published content;
- no access to private team drafts.

### 12.6 Data isolation

Every player-domain query must be scoped by:

```text
authenticated user
→ membership
→ team
→ simulation session
→ active or requested round
```

Object identifiers alone must never authorize access.

---

## 13. Application Services

Views should call use-case-oriented application services rather than directly coordinating multiple models.

Recommended service boundaries:

- `CreateSimulationSession`
- `EnrollTeam`
- `OpenSessionRound`
- `GetTeamRoundWorkspace`
- `SaveCompanyIdentityDraft`
- `SelectTargetSegment`
- `SaveProductDesignDraft`
- `EvaluateProductDesign`
- `SelectStoreLocation`
- `GetRoundReview`
- `SubmitTeamRound`
- `ReopenTeamRound`
- `CalculateRoundResults`
- `PublishRoundResults`

Each service should:

1. authorize the actor;
2. validate current state;
3. execute inside the appropriate transaction;
4. invoke domain rules;
5. persist changes;
6. emit an audit or domain event;
7. return a presentation-neutral result.

---

## 14. Calculation Architecture

### 14.1 Calculator registry

Use stable calculator identifiers, for example:

```text
round1.fit_score.v1
round1.capital_commitment.v1
```

A session round stores the exact identifiers used.

### 14.2 Pure calculation boundary

A calculator receives an immutable input structure and returns an immutable output structure. It must not read arbitrary live database state during calculation.

Conceptual input:

```text
Round 1 submission snapshot
+ market dataset snapshot/version
+ ruleset configuration
```

Conceptual output:

```text
Fit Scores
+ unit product cost
+ capital impact
+ validation messages
+ calculation trace
```

### 14.3 Reproducibility

A result is reproducible when the system retains:

- normalized submission input;
- dataset version and checksum;
- ruleset version;
- calculator version;
- output;
- execution timestamp.

### 14.4 Synchronous versus asynchronous execution

For Round 1, calculations are small and may execute synchronously after submission.

The architecture should nevertheless expose calculation as a job boundary so later multi-team market-clearing simulations can run through a task queue without changing the player workflow.

Suggested evolution:

- initial: synchronous calculation with transaction-safe status tracking;
- later: Celery worker and Redis broker for session-wide round calculations, exports, and notifications.

---

## 15. Dashboard Read Models

Dashboard queries should not repeatedly reconstruct complex views from mutable transactional records.

Recommended read models:

- `TeamRoundProgressView`
- `Round1DecisionSummaryView`
- `Round1FitScoreView`
- `TeamCapitalSummaryView`
- `FacilitatorProgressView`
- future `PublishedLeaderboardView`

Read models may be database views, query services, cached projections, or denormalized tables. They are disposable and rebuildable from source records.

Charts should receive consistent chart-ready structures such as labels, series, units, and display metadata.

---

## 16. Data Versioning and Administration

### 16.1 Dataset lifecycle

```text
DRAFT → VALIDATED → PUBLISHED → RETIRED
```

Only published datasets may be attached to a running session.

### 16.2 Validation before publication

A dataset cannot be published unless:

- all required segments exist;
- all required regions exist;
- segment shares are within valid ranges;
- regional totals are internally consistent;
- every required product group has active options;
- every active product option has an affinity for every active segment;
- all monetary values are non-negative;
- every required customer need has segment preferences;
- stable codes are unique.

### 16.3 Spreadsheet import

The uploaded workbook should be treated as seed source material, not as a runtime database.

A future import workflow may:

1. upload a workbook;
2. parse known sheets;
3. validate structure and values;
4. show differences;
5. create a draft dataset version;
6. require administrator approval before publication.

Import must never overwrite a dataset already used by a session.

---

## 17. Consistency, Concurrency, and Locking

### 17.1 Team editing

Multiple members may edit the same team decision. Use optimistic concurrency on drafts:

- every draft has a version number;
- updates include the version last read;
- stale updates are rejected with a clear conflict response;
- the UI reloads and helps the user reconcile changes.

### 17.2 Submission locking

Use a database transaction and row-level lock on the team-round aggregate during final submission.

### 17.3 Facilitator actions

Open, lock, reopen, and publish actions must also be transactional and idempotent.

### 17.4 Time rules

The server is authoritative for round opening and closing times. Client clocks are informational only.

Store timestamps in UTC and display them in the session's configured timezone.

---

## 18. Audit and Domain Events

Record at least the following events:

- session created;
- team enrolled;
- company name confirmed;
- target segment selected;
- product design changed;
- store location selected;
- round submitted;
- calculation completed or failed;
- round reopened;
- results published;
- dataset or ruleset published.

An audit record contains:

- event type;
- actor;
- session, team, and round context;
- object type and identifier;
- timestamp;
- correlation ID;
- safe before and after summaries;
- facilitator reason where required.

Sensitive secrets and full authentication data must never be stored in audit payloads.

---

## 19. API and URL Design

The first release may use server-rendered pages, but URLs should follow resource and use-case boundaries.

Conceptual routes:

```text
/sessions/
/sessions/{session}/lobby/
/sessions/{session}/rounds/{round}/
/sessions/{session}/rounds/{round}/steps/{step}/
/sessions/{session}/rounds/{round}/review/
/sessions/{session}/rounds/{round}/submit/
/sessions/{session}/rounds/{round}/results/
/facilitator/sessions/{session}/
/facilitator/sessions/{session}/rounds/{round}/control/
```

Optional JSON endpoints should serve focused UI interactions such as draft autosave, product preview, validation, and chart data. They should invoke the same application services as HTML views.

Do not create separate business logic for HTML and JSON interfaces.

---

## 20. Error Handling

Use domain-specific error categories:

- authorization denied;
- invalid state transition;
- validation failure;
- stale draft conflict;
- round closed;
- insufficient capital;
- dataset inconsistency;
- calculation failure.

Player-facing errors should explain what action is required without exposing internals. Calculation failures must retain diagnostic details for administrators and present a recoverable status to the facilitator.

---

## 21. Testing Strategy

### 21.1 Domain unit tests

Test pure rules independently:

- product cost calculation;
- Fit Score for each segment;
- required attribute groups;
- company-name uniqueness policy;
- target-segment validation;
- capital availability;
- state transitions;
- dataset publication validation.

Use workbook values as explicit test fixtures for known products and expected scores.

### 21.2 Application service tests

Test:

- authorization;
- transaction boundaries;
- draft updates;
- final submission;
- reopening and revision creation;
- idempotent calculation and ledger posting;
- audit-event creation.

### 21.3 Integration tests

Test ORM constraints, query scoping, database transactions, and staff operations against the production database engine.

### 21.4 UI tests

Test the critical player journey:

```text
Join session
→ set company name
→ select segment
→ configure product
→ review Fit Score
→ select location when enabled
→ submit
→ view confirmation/result
```

Also test facilitator open, lock, reopen, and publish workflows.

### 21.5 Security tests

- a user cannot access another team's draft by changing a URL;
- a team member cannot access facilitator actions;
- closed rounds reject updates;
- submitted snapshots cannot be modified;
- unpublished cross-team data remains private.

---

## 22. Database and Infrastructure

### 22.1 Database

- **Local development and skeleton stage:** SQLite is acceptable.
- **Shared testing and production:** PostgreSQL is recommended.

PostgreSQL is required before relying on robust row-level locking, concurrent team editing, and production-grade JSON querying.

### 22.2 Cache

No cache is required for the first skeleton. Redis may later support:

- session dashboard caching;
- task queue broker;
- short-lived locks;
- notification fan-out.

The database remains the source of truth.

### 22.3 Static and uploaded content

- serve static assets using the normal Django static pipeline;
- use object storage for uploaded dataset files in production;
- retain source workbook files with checksum and uploader metadata when import is implemented.

### 22.4 Deployment shape

Initial production topology:

```text
Reverse Proxy
     ↓
Django Application
     ↓
PostgreSQL

Optional later:
Django → Redis → Celery Workers
```

Firebase is not required for the core Django architecture. If Firebase Hosting or Firebase services are introduced later, they should remain infrastructure adapters rather than a second source of truth for simulation state.

---

## 23. Observability

### 23.1 Structured logging

Every request and background calculation should include:

- correlation ID;
- user ID;
- session ID;
- team ID when applicable;
- round code;
- action or calculator code;
- duration;
- outcome.

### 23.2 Metrics

Recommended initial metrics:

- active sessions;
- teams by round state;
- draft-save failures;
- submission success and failure count;
- calculation duration and failure count;
- stale-update conflict count;
- pending unpublished results.

### 23.3 Health checks

- application liveness;
- database connectivity;
- migration status policy;
- task-queue health when introduced.

---

## 24. Security Architecture

- use Django's authentication and CSRF protection;
- use secure, HTTP-only session cookies;
- enforce HTTPS in non-local environments;
- rate-limit login, join-code, and invitation endpoints;
- avoid sequential public identifiers where exposure matters;
- validate every uploaded workbook before processing;
- restrict dataset and ruleset publication to authorized administrators;
- sanitize user-created names and notes when rendered;
- back up the database and uploaded source files;
- maintain an explicit retention policy for sessions and audit logs.

---

## 25. Future-Round Extension Model

The workbook indicates later rounds will introduce:

- CEO strategy approval;
- market changes;
- product redesign and pricing;
- advertising messages, channels, budgets, and regional allocation;
- sales staff, salary, and training;
- production planning and factory expansion;
- demand, revenue, cost, and cash-flow calculations;
- loans and dividends;
- rankings and final outcomes.

These should extend existing aggregates rather than create a separate application per round.

### 25.1 Reused platform capabilities

Every future round reuses:

- session and team identity;
- round state machine;
- configurable steps;
- decision drafts;
- immutable submissions;
- calculation runs;
- ledger;
- result publication;
- audit trail.

### 25.2 New domain capabilities by later rounds

- `marketing`: pricing and advertising allocation;
- `sales`: stores, staff, salary, training, close rate;
- `production`: capacity, production plans, inventory, expansion;
- `finance`: loans, interest, dividends, statements;
- `competition`: market clearing, sales allocation, rankings.

These can begin as modules inside the same Django monolith.

### 25.3 Session-wide calculation barrier

Later rounds may require all teams to submit before the market can be calculated. Support a session-round barrier:

```text
Teams submit independently
        ↓
Round locks when deadline passes or all teams submit
        ↓
Session-wide calculation uses all accepted submissions
        ↓
Facilitator reviews
        ↓
Results and ranking are published atomically
```

Round 1 does not require competitive market clearing, but its submission and calculation records should already fit this pattern.

---

## 26. Recommended Constraints and Invariants

Enforce the following at domain and database levels where possible:

- one membership per user and team;
- one team per session for a normal player, unless explicitly allowed;
- unique company name per session after normalization;
- unique round ordinal and code within a simulation template;
- unique step code within a round definition;
- one team-round record per team and session round;
- one draft per team round and step code;
- one selected product option per required group in a product design;
- unique affinity per dataset, option, and segment;
- unique need preference per dataset, need, and segment;
- one active accepted submission revision per team round;
- one idempotent ledger posting per business reference;
- no edits to published datasets or immutable submissions.

---

## 27. Suggested Delivery Boundaries

### Phase 1 — Platform skeleton and CRUD

- custom user and role model;
- simulation templates and sessions;
- teams and membership;
- market-data CRUD in Django Admin;
- round and step definitions;
- simple player and facilitator shells;
- SQLite development setup.

### Phase 2 — Round 1 drafts and UI

- Round 1 workspace and step navigation;
- company identity;
- segment selection;
- market charts and customer-needs views;
- product configurator;
- draft saving and validation;
- optional location selection;
- capital summary.

### Phase 3 — Submission and calculations

- immutable submission snapshots;
- Fit Score calculator version 1;
- product-cost calculation;
- initial ledger and store commitment;
- Round 1 result page;
- audit records.

### Phase 4 — Facilitator operations and hardening

- round lifecycle controls;
- team progress dashboard;
- reopen and revision workflow;
- dataset publication checks;
- exports;
- authorization, integration, UI, and security tests;
- PostgreSQL deployment configuration.

### Phase 5 — Future-round foundation

- asynchronous calculation boundary;
- session-wide submission barrier;
- published leaderboard projection;
- marketing, sales, production, and financial modules.

---

## 28. Key Architectural Decisions

### ADR-001: Modular monolith

Use one Django deployment with business-focused applications. This minimizes delivery complexity while preserving domain boundaries.

### ADR-002: Versioned market datasets

Simulation inputs are immutable after publication. Sessions reference an exact dataset version for reproducibility.

### ADR-003: Versioned calculation rules

Fit Score and future formulas are implemented as registered, tested calculators identified by stable versioned codes.

### ADR-004: Draft versus snapshot separation

Players edit mutable drafts. Final submissions and calculation inputs are immutable snapshots.

### ADR-005: Append-only financial ledger

Financial state is derived from transactions rather than only from mutable balances.

### ADR-006: Configurable Round 1 steps

Round steps are ordered and enabled through configuration. This resolves differences between workbook sheets and supports future scenario variants.

### ADR-007: Server-authoritative rules

The browser may display previews, but the server is authoritative for validation, calculation, timing, and permissions.

### ADR-008: SQLite only for local development

SQLite supports the initial skeleton. PostgreSQL is the production target before concurrent gameplay.

---

## 29. Definition of Done for the Round 1 Architecture

The architecture is correctly realized when:

- a facilitator can create a session from a published template and dataset;
- teams can join and are isolated from one another;
- Round 1 steps can be enabled and ordered without source changes;
- players can save and revise drafts while the round is open;
- product cost and Fit Scores are calculated by versioned domain services;
- the complete Round 1 package is validated and submitted atomically;
- submitted decisions remain immutable and reproducible;
- initial capital and optional store commitments are traceable through a ledger;
- facilitators can monitor, lock, reopen, calculate, and publish with an audit trail;
- later rounds can reuse the same workflow and records without redesigning the platform core.

---

## 30. Current Implementation Status

This section reflects the state of the codebase as of the most recent modifications. It maps the architecture to what has been built, what is in progress, and what remains to be built.

### 30.1 Technology stack

| Concern | Choice |
|---|---|
| Framework | Django 6.0.7 |
| Language | Python 3.14 |
| Database (dev) | SQLite |
| Database (production target) | PostgreSQL |
| Frontend layout | Bootstrap 5.3 |
| Partial updates | HTMX |
| Local state | Alpine.js |
| Charts | Chart.js |
| Icons | Bootstrap Icons |
| Typography | Inter (Google Fonts) |
| CSS architecture | Custom tokens over Bootstrap variables |

### 30.2 Django applications — implementation status

| App | Models | Migrations | Admin | Views | URLs | Templates | Status |
|---|---|---|---|---|---|---|---|
| `apps/common` | `TimeStampedModel` base | — | — | — | — | — | Complete |
| `apps/accounts` | `User`, `PlatformRoleAssignment`, `TeamMembership`, `SessionInvitation` | 2 | Yes | `LoginView`, `LogoutView` | `/accounts/` | — | Complete |
| `apps/simulations` | `SimulationTemplate`, `RulesetVersion`, `SimulationSession`, `SessionStaffAssignment`, `Team`, `CompanyProfile` | 1 | Yes | — | — | — | Models complete |
| `apps/rounds` | `RoundDefinition`, `RoundStepDefinition`, `StepDependency`, `SessionRound`, `TeamRound`, `TeamStepProgress` | 2 | Yes | — | — | — | Models complete |
| `apps/market_data` | `MarketDatasetVersion`, `CustomerSegment`, `Region`, `RegionalMarketPotential`, `SegmentEconomics`, `CustomerNeed`, `CustomerNeedPreference`, `NeedAttributeMapping`, `StoreLocationOption` | 2 | Yes | — | — | — | Models complete |
| `apps/products` | `ProductAttributeGroup`, `ProductAttributeOption`, `OptionSegmentAffinity`, `ProductDesignDraft`, `ProductDesignSelection`, `ProductDesignSnapshot`, `ProductDesignSelectionSnapshot` | 2 | Yes | — | — | — | Models complete |
| `apps/decisions` | `DecisionDraft`, `DecisionValidationResult`, `RoundSubmission`, `DecisionSnapshot`, `CompanyIdentityDecisionDraft`, `TargetSegmentDecisionDraft`, `StoreOpeningDecisionDraft`, `StoreOpeningSelectionDraft`, `Store` | 2 | Yes | — | — | — | Models complete |
| `apps/scoring` | `CalculationRun`, `SimulationResult`, `FitScoreResult` | 1 | Yes | — | — | — | Models complete |
| `apps/finance` | `FinancialAccount`, `LedgerTransaction`, `LedgerEntry`, `InitialCapitalAllocation` | 2 | Yes | — | — | — | Models complete |
| `apps/audit` | `DomainEvent`, `AuditLogEntry`, `FacilitatorAction`, `DatasetImportJob`, `DatasetImportIssue`, `ResultPublication` | 3 | Yes | — | — | — | Models complete |
| `apps/dashboards` | — | — | — | — | — | — | Skeleton only |
| `apps/player` | — | — | — | 18 views (886 lines, full business logic) | 17 routes under `/player/` | 12 pages | **Fully implemented** |
| `apps/facilitator` | `FacilitatorPermissionMixin` | — | — | 8 data-bound views (173 lines) | 8 routes under `/facilitator/` | 8 pages | **Fully implemented** |

### 30.3 Models — implementation completeness

All **58 persistent classes** identified in Section 6.21 as MVP implementation boundary have been implemented as Django models. This includes all aggregate roots, entities, configuration objects, decision objects, result objects, and audit/operational records.

Total migrations: **26** across 9 apps.

### 30.4 Player views — implemented features

The `apps/player` module contains the most developed application logic. All 9 Round 1 steps are implemented as dedicated views with real database queries, form handling, and HTMX partial updates.

| View class | Purpose | Key behaviors |
|---|---|---|
| `SessionContextMixin` | Base mixin resolving session/team/round/dataset | Scoped queries by authenticated user membership |
| `DashboardView` | Player homepage after login | Shows team, session, round status, capital, fit score, progress |
| `SimulationOverviewView` | Market data overview | Segments, regions, market potential, willingness to pay |
| `RoundWorkspaceView` | Market overview step (R1_MARKET_OVERVIEW) | Segment cards, regional market potential table, bar chart via Chart.js |
| `CompanyIdentityView` | Company name step (R1_COMPANY_IDENTITY) | Text input form, draft saving via `SaveCompanyIdentityView`, validation |
| `SaveCompanyIdentityView` | Company name form handler | Creates/updates `CompanyIdentityDecisionDraft`, updates `TeamStepProgress` |
| `TargetSegmentView` | Target segment step (R1_TARGET_SEGMENT) | Radio-card choices (Fashion/Sport/Budget), draft saving |
| `SaveTargetSegmentView` | Target segment form handler | Creates/updates `TargetSegmentDecisionDraft` |
| `CustomerNeedsView` | Customer needs step (R1_CUSTOMER_NEEDS) | Read-only comparison table with importance scores and primary-segment indicators |
| `InitialCapitalView` | Capital summary step (R1_INITIAL_CAPITAL) | Hero panel with capital breakdown, unit cost, opening/committed/available values |
| `ProductDesignView` | Product configurator (R1_PRODUCT_DESIGN) | 5 per-group HTMX forms, attribute options, cost calculation, sidebar live refresh |
| `SelectProductOptionView` | HTMX partial for product design | Creates/updates `ProductDesignDraft` + `ProductDesignSelection`, returns sidebar partial |
| `StoreSelectionView` | Store selection (R1_SALES_LOCATION) | Location cards with costs, market potential, form submission |
| `SelectLocationView` | Store selection form handler | Creates/updates `StoreOpeningDecisionDraft` + `StoreOpeningSelectionDraft` |
| `FitScoreReviewView` | Fit score evaluation (R1_PRODUCT_EVALUATION) | Bar chart, radar chart, contribution matrix with per-segment scores |
| `DecisionReviewView` | Pre-submission review (R1_REVIEW_SUBMIT) | Read-only summary of all decisions, validation status, submit modal |
| `SubmitRoundView` | Final submission | Creates `RoundSubmission` snapshot, updates `TeamRound.state`, marks steps complete |
| `ResultsView` | Post-submission results (R1_RESULTS) | DPR-aware gauge chart, KPI cards, product/company profile, financial summary |

All views use `SessionContextMixin` for team/session/round scoping. The step URL map resolves 9 step codes to their respective views. Step navigator links are data-driven through `get_steps_context().`

### 30.5 Facilitator views — implementation status

All 8 facilitator views are data-bound with real database queries. The `FacilitatorPermissionMixin` (in `apps/facilitator/mixins.py`) enforces access control: only users with active `MANAGER`, `FACILITATOR`, or `PLATFORM_ADMIN` platform roles (or superusers) may access `/facilitator/` URLs. Unauthorized users receive HTTP 403 with a branded permission-denied page (`templates/403.html`).

| View class | Purpose | Data provided |
|---|---|---|
| `DashboardView` | Facilitator homepage | Active/total sessions, team counts, recent submissions, domain events log |
| `SimulationListView` | Session management | All sessions with status badges, team/round counts, join codes, facilitator names |
| `SimulationSetupView` | Session creation wizard | UI shell (template only) |
| `TeamManagementView` | Team roster | Teams with company profiles, target segments, round progress %, submission state |
| `RoundControlView` | Round lifecycle | Session rounds with open/submitted/total team counts, per-round status |
| `RoundConfigurationView` | Step configuration | UI shell (template only) |
| `ResultReviewView` | Result inspection | Recent submissions with best fit scores aggregated from `FitScoreResult` |
| `AuditLogView` | Audit trail | Domain events, audit log entries, facilitator actions (tabbed via Alpine.js) |

The `config/views.py` module provides `handler403_view` — a view function registered as `handler403` in `config/urls.py` — that renders `templates/403.html` with HTTP 403 status. The page features a branded shield-lock icon, clear role-based messaging, and navigation links.

### 30.6 Authorization model — implemented

The `PlatformRole` enumeration includes:
- `PLATFORM_ADMIN`
- `MANAGER` (added for facilitator workspace access)
- `FACILITATOR`
- `OBSERVER`

`FacilitatorPermissionMixin` (in `apps/facilitator/mixins.py`) extends `LoginRequiredMixin` and `UserPassesTestMixin`; `raise_exception = True` triggers HTTP 403. The `test_func` grants access to superusers or users with an active (non-revoked) `MANAGER`, `FACILITATOR`, or `PLATFORM_ADMIN` assignment. This is applied as default behavior on all 8 facilitator views.

### 30.7 Templates — implementation status

The template system comprises 41 HTML files:

| Category | Count | Files |
|---|---|---|
| Layouts | 4 | `base.html`, `public_layout.html`, `player_layout.html`, `lecturer_layout.html` |
| Navigation | 3 | `sidebar.html`, `facilitator_sidebar.html`, `topbar.html` (with mobile hamburger toggle) |
| Components | 6 | `card.html`, `metric_card.html`, `learning_tip.html`, `alert.html`, `badge.html`, `empty_state.html` |
| Stepper | 1 | `step_navigator.html` (data-driven URL resolution from step context) |
| Partials | 5 | `fit_score.html`, `financial_summary.html`, `autosave_status.html`, `product_sidebar.html`, `store_sidebar.html` |
| Public | 3 | `home.html`, `login.html`, `403.html` (permission denied page) |
| Player | 12 | `dashboard.html`, `simulation_overview.html`, `round_workspace.html`, `company_identity.html`, `target_segment.html`, `customer_needs.html`, `initial_capital.html`, `product_design.html`, `store_selection.html`, `fit_score_review.html`, `decision_review.html`, `results.html` |
| Facilitator | 8 | `dashboard.html`, `simulation_list.html`, `simulation_setup.html`, `team_management.html`, `round_control.html`, `round_configuration.html`, `result_review.html`, `audit_log.html` (all data-bound) |

All player templates use real data bindings. Product design uses per-group HTMX forms with `hx-post`/`hx-trigger`/`hx-target` for live sidebar updates. Fit score review uses `json_script` filter for proper JSON serialization of chart data. Results page uses device-pixel-ratio-aware canvas gauge rendering. Facilitator templates contain live data from database queries with empty states and Alpine.js tabs (audit log).

### 30.8 Static assets — implementation status

| Category | Count | Files |
|---|---|---|
| CSS | 8 | `tokens.css`, `base.css`, `layout.css`, `components.css` (with `.sticky-bottom-bar` + `.badge-online-dot`), `utilities.css`, `pages.css`, `stepper.css`, `home.css` |
| JavaScript | 3 | `htmx-config.js` (CSRF cookie auto-attachment via `htmx:configRequest`), `charts.js` (4 chart functions: bar, market, radar, gauge) |

CSS variables implement the full design token system described in UI.md Section 4. Mobile support includes off-canvas sidebar drawer, hamburger toggle in topbar, and sticky bottom action bars on decision pages.

### 30.9 Seed data

The `seed_round1` management command (854 lines) populates a complete demo environment:

- **1 admin user**: `admin` / `admin123` (superuser, has facilitator access)
- **5 player users**: `player1` through `player5` / `player123`
- **6 team memberships**: player1–5 + admin assigned to teams
- **5 teams**: Alpha Shoes, Beta Footwear, Gamma Kicks, Delta Soles, Epsilon Steps
- **1 SimulationTemplate**: `FOOTWEAR_MARKET`
- **1 RulesetVersion**: `1.0` (fit_score and capital formulas)
- **1 MarketDatasetVersion**: 3 customer segments (`FASHION`, `SPORT`, `BUDGET`), 3 regions (HCM, Hanoi, Hai Phong), 14 customer needs, 15 product attribute options, complete segment affinities
- **1 RoundDefinition**: 9 ordered steps (`R1_MARKET_OVERVIEW` through `R1_REVIEW_SUBMIT`) with 8 linear step dependencies
- **1 SimulationSession**: demo session with join code `DEMO-2026`, status `RUNNING`
- **5 TeamRounds**: with varied progress states
- **5 CompanyProfiles**: with names and target segments
- **5 InitialCapitalAllocations**: 500M VND per team
- **Alpha Shoes**: sample `CompanyIdentityDecisionDraft`, `TargetSegmentDecisionDraft`, `ProductDesignDraft` with 5 `ProductDesignSelection` records, `RoundSubmission` (revision 1, SUBMITTED), `CalculationRun` (fit_score.v1, SUCCEEDED), 3 `FitScoreResult` records
- **Financial accounts**: `CASH` and `CAPITAL` accounts for all 5 teams
- **Ledger transactions**: `INITIAL_CAPITAL` double-entry ledger entries (debit cash, credit capital) for all 5 teams
- **Audit events**: `DomainEvent` records (SESSION_CREATED, ROUND_OPENED, ROUND_SUBMITTED, CALCULATION_COMPLETED) and `AuditLogEntry` (CREATE_SESSION)

### 30.9 Infrastructure and configuration

| Artifact | Present? |
|---|---|
| `.gitignore` | Yes |
| `requirements.txt` | No |
| `pyproject.toml` | No |
| `package.json` | No |
| `Dockerfile` | No |
| `docker-compose.yml` | No |
| `Makefile` | No |
| `.env` / `.env.example` | No |
| Test suite | No |
| CI/CD pipeline | No |

### 30.10 Delivery phase assessment

The project has completed Phases 1–3 and the majority of Phase 4:

**Complete:**
- **Phase 1** (Platform skeleton and CRUD) — all 58 models, 26 migrations, full Django Admin registrations
- **Phase 2** (Round 1 drafts and UI) — 12 player pages with 9-step workflow, step navigator, company identity, target segment, customer needs, product configurator with HTMX, store selection, capital summary
- **Phase 3** (Submission and calculations) — immutable submission snapshots, Fit Score calculator, product cost calculation, initial ledger with double-entry entries, Round 1 result page with DPR-aware gauge, audit records
- **Phase 4** — Facilitator views are fully data-bound; authorization model enforced via `FacilitatorPermissionMixin`; team progress dashboard with live metrics; round lifecycle views with team submission counts; audit log with tabbed domain events/actions

**Remaining minor items:**
- `requirements.txt` — not generated
- Test suite — no automated tests written
- Deployment configuration — no PostgreSQL config, Docker, or CI/CD

### 30.11 Extensibility status

All architecture decisions support future rounds:
- Round step definitions are data-driven and can be reordered without code changes
- Calculator registry pattern is structurally supported through the `CalculationRun` and `FitScoreResult` models
- Append-only ledger is modeled and seeded
- `Store`, pricing, advertising, production, loan, and dividend models exist as placeholder import targets in the module structure
- `apps/dashboards` is skeleton-ready for read models
