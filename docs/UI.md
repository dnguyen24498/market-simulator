# Market Simulator UI/UX Design Specification

## 1. Purpose

This document is the authoritative visual and interaction specification for the Market Simulator web application.

It is written so that an implementation agent can build a polished interface without inventing its own visual style. The application must look like a modern university learning platform combined with a professional business simulation dashboard.

The desired result is:

- Beautiful and modern
- Appropriate for university students and lecturers
- Professional enough for business education
- Friendly, energetic, and easy to learn
- Comfortable during long classroom sessions
- Responsive on mobile, tablet, laptop, desktop, projector, and large displays
- Consistent across player, lecturer, and administrator screens
- Easy to implement with Django Templates, Bootstrap 5.3, HTMX, Alpine.js, and Chart.js

This document describes UI architecture, visual language, component anatomy, page composition, responsive behavior, accessibility, and implementation constraints. It does not contain Django business logic.

---

## 2. Design Vision

### 2.1 Product personality

The Market Simulator should feel like:

- A modern university learning platform
- A collaborative business lab
- A strategic decision-making workspace
- A friendly but serious academic product

It must not feel like:

- An accounting system from the 2000s
- A generic Bootstrap admin template
- A dark cryptocurrency dashboard
- A childish educational game
- A cluttered enterprise ERP
- A marketing landing page full of gradients and animations

### 2.2 Design keywords

Use these words to guide every design decision:

**Academic, modern, calm, intelligent, optimistic, structured, collaborative, trustworthy, spacious, focused.**

### 2.3 Visual mood

The visual direction should combine:

- A soft off-white page background
- Clean white surfaces
- Deep navy text
- A confident indigo primary color
- A fresh teal secondary accent
- Warm amber for attention and progress
- Rounded but not childish corners
- Subtle shadows
- Clear hierarchy
- Generous whitespace
- Limited use of gradients

The interface should feel bright and welcoming during daytime classes. The default theme is light mode.

---

## 3. Required Frontend Stack

| Concern | Technology |
|---|---|
| Page rendering | Django Templates |
| Layout and responsive grid | Bootstrap 5.3 |
| Partial updates | HTMX |
| Small local interactions | Alpine.js |
| Charts | Chart.js |
| Icons | Bootstrap Icons |
| Custom styling | CSS variables and small SCSS/CSS modules |
| Typography | Inter, with system fallback |

### 3.1 Implementation rule

Bootstrap provides layout primitives, but the finished interface must not look like unmodified Bootstrap.

Do not use default Bootstrap colors, default card borders, default button styling, or default spacing without customization.

Create a small application design system through CSS variables and reusable component classes.

---

## 4. Design Tokens

All pages must use the same tokens. Do not invent random colors, radii, shadows, or spacing for individual pages.

### 4.1 Color palette

#### Core brand colors

| Token | Value | Usage |
|---|---|---|
| `--color-primary-900` | `#25316D` | Deep headings, active navigation, important dark surfaces |
| `--color-primary-800` | `#303F8C` | Strong brand areas |
| `--color-primary-700` | `#3F51B5` | Primary buttons and interactive controls |
| `--color-primary-600` | `#5264CE` | Hover and selected states |
| `--color-primary-100` | `#E9ECFF` | Selected row backgrounds, soft callouts |
| `--color-primary-50` | `#F4F5FF` | Very light branded backgrounds |

#### Secondary academic accent

| Token | Value | Usage |
|---|---|---|
| `--color-teal-700` | `#0F766E` | Positive academic accent |
| `--color-teal-600` | `#0D9488` | Secondary buttons and highlights |
| `--color-teal-100` | `#CCFBF1` | Success-tinted surfaces |
| `--color-teal-50` | `#F0FDFA` | Soft positive backgrounds |

#### Attention accent

| Token | Value | Usage |
|---|---|---|
| `--color-amber-700` | `#B45309` | Warnings and attention text |
| `--color-amber-500` | `#F59E0B` | Progress highlights |
| `--color-amber-100` | `#FEF3C7` | Warning surfaces |
| `--color-amber-50` | `#FFFBEB` | Soft reminder surfaces |

#### Semantic colors

| Purpose | Strong | Background | Border |
|---|---|---|---|
| Success | `#15803D` | `#F0FDF4` | `#BBF7D0` |
| Warning | `#B45309` | `#FFFBEB` | `#FDE68A` |
| Error | `#B91C1C` | `#FEF2F2` | `#FECACA` |
| Information | `#0369A1` | `#F0F9FF` | `#BAE6FD` |

#### Neutral palette

| Token | Value | Usage |
|---|---|---|
| `--color-page` | `#F6F8FC` | Main page background |
| `--color-surface` | `#FFFFFF` | Cards and panels |
| `--color-surface-muted` | `#F8FAFC` | Secondary panel surfaces |
| `--color-border` | `#E2E8F0` | Standard borders |
| `--color-border-strong` | `#CBD5E1` | Strong dividers |
| `--color-text` | `#172033` | Main body text |
| `--color-text-muted` | `#64748B` | Secondary text |
| `--color-text-subtle` | `#94A3B8` | Placeholder and tertiary text |
| `--color-heading` | `#1E2A4A` | Headings |

### 4.2 Color usage limits

- Use indigo as the main interactive color.
- Use teal for positive outcomes and secondary learning accents.
- Use amber for warnings, pending steps, or time-sensitive information.
- Use red only for actual errors or destructive actions.
- Do not use more than two accent colors in one card.
- Do not use colored backgrounds on every card.
- Keep most surfaces white or light neutral.
- Never place low-contrast gray text on a gray background.

### 4.3 Typography

Use **Inter** for the interface. If unavailable, use:

```css
font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
```

Typography scale:

| Role | Size | Weight | Line height |
|---|---:|---:|---:|
| Display title | 36 px | 700 | 1.15 |
| Page title | 30 px | 700 | 1.2 |
| Section title | 22 px | 700 | 1.3 |
| Card title | 17 px | 650 | 1.35 |
| Body large | 16 px | 400 | 1.6 |
| Body | 14 px | 400 | 1.55 |
| Small label | 12 px | 600 | 1.4 |
| Microcopy | 11 px | 500 | 1.35 |
| Metric value | 28–36 px | 700 | 1.1 |

Rules:

- Use sentence case, not title case, for most headings and buttons.
- Avoid all-uppercase except tiny labels such as “ROUND 1”.
- Body text must not be smaller than 14 px on desktop or mobile.
- Input text must be at least 16 px on mobile to prevent browser zoom.
- Keep paragraphs between 55 and 75 characters per line where possible.
- Use tabular numerals for financial figures.

### 4.4 Spacing system

Use a 4 px base scale:

`4, 8, 12, 16, 20, 24, 32, 40, 48, 64`

Preferred spacing:

- Between label and input: 8 px
- Between related form fields: 16 px
- Between card sections: 20–24 px
- Between major page sections: 32–40 px
- Desktop page padding: 24–32 px
- Mobile page padding: 16 px
- Card padding: 20–24 px desktop, 16–20 px mobile

Do not compress the interface to fit more content. Long pages with clear spacing are better than dense pages.

### 4.5 Border radius

| Element | Radius |
|---|---:|
| Buttons | 10 px |
| Inputs | 10 px |
| Standard cards | 16 px |
| Large feature panels | 20 px |
| Badges | 999 px |
| Modals | 20 px |

Avoid overly round 30–40 px cards. The interface should remain professional.

### 4.6 Shadows

Use subtle shadows only:

```css
--shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
--shadow-md: 0 8px 24px rgba(30, 41, 59, 0.08);
--shadow-lg: 0 16px 40px rgba(30, 41, 59, 0.12);
```

Rules:

- Standard cards use `--shadow-sm` or no shadow.
- Floating summaries and modals use `--shadow-md`.
- Never use dark heavy shadows.
- Use borders more often than shadows.

### 4.7 Motion

Transitions should be short and calm:

- Hover: 120–160 ms
- Expand/collapse: 180–220 ms
- Modal: 180–240 ms
- Loading skeleton shimmer: 1.2–1.6 s

Only animate opacity, transform, background, border color, and shadow.

Do not animate layout aggressively. Do not use bouncing, spinning, or game-like effects.

---

## 5. Global Page Shell

### 5.1 Desktop application shell

Use a three-part shell:

1. Fixed left sidebar
2. Sticky top context bar
3. Scrollable main content area

Recommended desktop dimensions:

- Sidebar width: 248 px expanded
- Sidebar width: 80 px collapsed
- Top bar height: 72 px
- Content max width: 1600 px

```text
┌───────────────┬─────────────────────────────────────────────────────────┐
│ Brand         │ Top context bar: simulation, team, round, timer, user │
│               ├─────────────────────────────────────────────────────────┤
│ Dashboard     │                                                         │
│ Round workspace│ Main page content                                      │
│ Reports       │                                                         │
│ Team          │                                                         │
│ Help          │                                                         │
│               │                                                         │
│ User footer   │                                                         │
└───────────────┴─────────────────────────────────────────────────────────┘
```

### 5.2 Sidebar design

The sidebar should use a deep navy-to-indigo surface, but avoid a bright gradient.

Suggested background:

```css
background: linear-gradient(180deg, #25316D 0%, #202A5E 100%);
```

Sidebar content:

- Product logo and “Market Simulator” name
- Simulation navigation
- Current round group
- Reports group
- Help link
- User profile and role at the bottom

Navigation item anatomy:

- 20 px icon
- 14 px medium label
- 44 px minimum height
- 12 px horizontal radius
- Active state uses a translucent white background and a narrow teal indicator
- Hover state uses subtle white transparency

Do not put every action in the sidebar. It is navigation, not a control panel.

### 5.3 Top context bar

The top bar must show context, not duplicate sidebar navigation.

Left side:

- Breadcrumb or current page title
- Optional short subtitle

Right side:

- Simulation name
- Team badge
- Round badge
- Timer chip
- Notifications
- User avatar menu

The timer must be visible during active rounds but not visually alarming unless less than 10% of time remains.

### 5.4 Mobile shell

On mobile:

- Replace the sidebar with an off-canvas drawer.
- Use a 60 px top bar.
- Keep the page title visible.
- Put team, round, and timer in a compact context row below the top bar.
- Use a sticky bottom action bar on decision screens.

---

## 6. Page Background and Surface Composition

The page background must be `#F6F8FC`.

Use subtle academic decoration sparingly:

- A soft radial glow behind the page title area
- A faint dot or grid pattern only in hero/header sections
- A light indigo gradient in selected high-level banners

Do not use decorative shapes behind forms, tables, or financial data.

A typical page should contain:

- One page header
- One dominant content panel
- Optional supporting cards
- Clear whitespace between sections

Avoid placing ten equal cards in a grid. Use hierarchy: one large important card, several smaller supporting cards.

---

## 7. Core Layout Patterns

### 7.1 Dashboard pattern

Desktop:

```text
Page header
├── Welcome and current simulation message
└── Primary action

Hero summary panel
├── Current round
├── Completion progress
├── Time remaining
└── Resume round button

Metrics row
├── Cash
├── Fit score
├── Decision completion
└── Team rank

Two-column section
├── Recent activity / round tasks
└── Team status / announcements
```

Mobile:

- Stack hero content vertically.
- Use two metric cards per row.
- Replace long activity tables with cards.

### 7.2 Round workspace pattern

Desktop uses three zones:

```text
┌────────────────┬─────────────────────────────────┬──────────────────┐
│ Step navigator │ Main decision form              │ Live summary     │
│                │                                 │                  │
│ 1 Market       │ Instructions                    │ Cash             │
│ 2 Product      │ Input groups                    │ Estimated cost   │
│ 3 Channel      │ Validation                      │ Fit score        │
│ 4 Review       │                                 │ Warnings         │
└────────────────┴─────────────────────────────────┴──────────────────┘
```

Recommended widths:

- Step navigator: 220 px
- Main workspace: flexible, minimum 560 px
- Summary: 300–340 px

On tablet:

- Step navigator becomes horizontal.
- Summary moves below or becomes a slide-over panel.

On mobile:

- Show one step at a time.
- Use a compact progress bar at the top.
- Put summary in an expandable “Decision summary” drawer.
- Keep Previous, Save, and Next in a sticky bottom bar.

### 7.3 Report pattern

Reports should use:

- A clear report title and period selector
- A row of 3–4 KPI cards
- One primary chart
- One supporting chart or comparison table
- Explanatory notes below the chart

Do not put more than two charts side by side.

### 7.4 Admin pattern

Admin pages can be denser than player pages but must use the same design system.

Admin layout should include:

- Clear page title and actions
- Search and filters in a toolbar
- Data table in a large card
- Status badges
- Row action menu
- Pagination
- Empty state

Avoid exposing raw database terminology to lecturers.

---

## 8. Components

## 8.1 Buttons

### Primary button

Use for the main action on a page.

Appearance:

- Indigo background
- White text
- 10 px radius
- 44 px minimum height
- Medium weight text
- Optional leading icon
- Small shadow only on hover

Examples:

- Continue to next step
- Save decision
- Start simulation
- Submit round

### Secondary button

Use for non-primary actions.

Appearance:

- White background
- Indigo or dark text
- Neutral border
- No strong shadow

### Tertiary button

Use for low-priority actions.

Appearance:

- Transparent background
- Indigo text
- No border

### Destructive button

Use only for irreversible actions.

Appearance:

- Red text and light red surface by default
- Solid red only inside final confirmation states

### Button rules

- One primary button per visual region.
- Do not use five colored buttons in one row.
- Button labels must be verbs.
- Do not use vague labels such as “OK” or “Process”.
- Use icons only when they add meaning.
- Do not use icon-only buttons without tooltips and accessible labels.

---

## 8.2 Cards

Cards are the main surface unit.

Standard card:

- White background
- 1 px neutral border
- 16 px radius
- 20–24 px padding
- Optional small shadow

Card anatomy:

```text
Card header
├── Eyebrow label or icon
├── Title
├── Description
└── Optional action

Card body
└── Main content

Card footer
└── Supporting information or action
```

Rules:

- Do not wrap every paragraph in a card.
- Do not nest more than one card level.
- Avoid equal card heights unless comparing equal metrics.
- Use tinted cards only for meaningful status or special guidance.

### Metric card

Includes:

- Small icon in a 40 px tinted square
- Muted label
- Large metric
- Optional change indicator
- Optional tiny sparkline

Metrics must use tabular numerals.

### Learning tip card

Use a light indigo background, small academic icon, title, and concise explanation.

It should feel like guidance from an instructor, not an advertisement.

---

## 8.3 Form controls

Forms are central to the simulation. They must feel calm and trustworthy.

### Standard input

- Height: 44–48 px
- Border: `#CBD5E1`
- Radius: 10 px
- Background: white
- Label above input
- Helper text below input
- Focus ring: 3 px translucent indigo

### Labels

- 13–14 px
- 600 weight
- Dark neutral text
- Required marker shown as text or a small red asterisk

### Grouped decisions

Related decisions should appear inside a soft panel with:

- Group title
- Brief explanation
- Fields
- Live subtotal or impact summary

### Numeric inputs

- Right-align values only in financial tables; keep form input text left-aligned unless a calculator-like interaction requires otherwise.
- Show units or currency as an input suffix.
- Use stepper buttons only when the valid range is small.
- Show min, max, and recommended range when relevant.

### Sliders

Use sliders only when visual exploration is useful, such as product positioning or advertising allocation.

Always pair a slider with:

- Visible numeric value
- Keyboard controls
- Min and max labels
- Reset or recommended option where appropriate

### Radio-card choices

For selecting channels, segments, or strategy options, use selectable cards rather than plain radio buttons.

Each choice card should include:

- Icon or small illustration
- Name
- One-line description
- Cost or effect
- Selected indicator

Selected state:

- Indigo border
- Light indigo background
- Check icon

### Validation

Validation should appear:

- Near the affected field
- In plain language
- Without technical error codes
- With clear recovery instructions

Example:

“Your advertising allocation totals 115%. Reduce it by 15% before continuing.”

Do not show validation only in a banner at the top.

---

## 8.4 Step navigator

The round step navigator is one of the most important components.

Each step has:

- Number or check icon
- Step name
- Short status label
- Connecting line

States:

- Not started: neutral
- Current: indigo with strong emphasis
- Completed: teal with check icon
- Warning: amber
- Locked: muted with lock icon

The current step should be visually obvious but not oversized.

On mobile, use:

- “Step 2 of 5”
- A horizontal progress bar
- Current step title
- Optional dropdown to view all steps

---

## 8.5 Badges and status chips

Badges should be compact and pill-shaped.

Examples:

- Draft
- Saved
- Submitted
- Active
- Locked
- Pending
- Completed

Rules:

- Use muted backgrounds.
- Do not use fully saturated badge backgrounds.
- Include an icon for complex status when useful.
- Status color meaning must remain consistent everywhere.

---

## 8.6 Alerts and callouts

Use four callout types:

- Information
- Success
- Warning
- Error

Callout anatomy:

- Icon
- Short title
- One concise explanation
- Optional action

Do not use browser alert dialogs.

Use inline callouts for recoverable issues. Use modal confirmation only for destructive or final submission actions.

---

## 8.7 Tables

Tables must be designed, not left as default Bootstrap tables.

Appearance:

- White card container
- Subtle header background
- 12–14 px cell text
- 48–52 px row height
- Light horizontal separators
- No vertical borders
- Hover highlight on interactive rows
- Right-aligned numeric values
- Sticky header for long tables

Rules:

- Keep primary text dark.
- Use muted secondary text under primary cell values.
- Use status badges rather than colored text alone.
- Use icons and tooltips for compact row actions.
- Avoid horizontal scrolling on mobile when a card transformation is possible.

Mobile behavior:

- Convert each record into a stacked card.
- Show the 3–5 most important fields.
- Put secondary fields behind “View details”.

Use horizontal scrolling only for comparison matrices where preserving columns is essential.

---

## 8.8 Charts

Charts should support learning, not decoration.

Chart style:

- White or transparent background
- Minimal gridlines
- Clear title and one-sentence interpretation
- Indigo as primary series
- Teal as comparison series
- Amber for goals or thresholds
- Red only for negative or critical values
- Rounded line caps and bars
- Accessible tooltips

Every chart must include:

- Title
- Unit
- Legend when multiple series exist
- Empty state
- Loading state
- Textual summary below or beside the chart

Do not use:

- 3D charts
- Pie charts with more than five segments
- Rainbow palettes
- Tiny chart labels
- Decorative chart gradients that reduce readability

Recommended chart types:

- Line chart for performance over rounds
- Bar chart for segment or team comparison
- Horizontal bar chart for ranked values
- Doughnut chart for simple allocation with at most five categories
- Scatter chart for product positioning
- Radar chart only if students are taught how to interpret it

---

## 8.9 Empty states

Every list, table, report, and activity panel must have a designed empty state.

Empty state includes:

- Simple line icon or lightweight illustration
- Clear title
- Helpful explanation
- Optional action

Example:

“No decisions saved yet”

“Start with product design to see your Round 1 summary here.”

Do not show blank cards or “No data” alone.

---

## 8.10 Loading states

HTMX updates must show feedback.

Use:

- Skeleton placeholders for cards and tables
- Small spinner inside buttons for save actions
- “Saving…” text for autosave
- A subtle progress bar for longer operations

Do not block the whole page for a small partial update.

---

## 8.11 Modals and drawers

Use modals for:

- Final submission confirmation
- Destructive actions
- Important one-time choices

Use side drawers for:

- Mobile decision summary
- Filters
- Contextual market information
- Team member details

Modal requirements:

- Clear title
- Short explanation
- Main action and cancel action
- No more than one form section
- Close with Escape unless completing a critical non-dismissible process

---

## 9. Key Screens

## 9.1 Login screen

Visual direction:

- Split layout on desktop
- Left side: branded academic illustration or abstract business-learning graphic
- Right side: focused login card
- Full card layout on mobile

Content:

- Logo
- Welcome heading
- Short description
- Email/username
- Password
- Sign in button
- Join simulation link if enabled
- Help link

Do not use a large photograph. Use abstract vector-style visuals or subtle geometric forms.

### Login visual treatment

- Background: soft indigo-tinted gradient
- Login card: white, 20 px radius, moderate shadow
- Illustration colors: indigo, teal, amber, and neutral
- Keep the form width between 360 and 440 px

---

## 9.2 Player dashboard

Page header:

- “Good morning, [name]” or neutral welcome
- Simulation name
- Team identity
- Primary action: Continue Round 1

Hero panel:

- Soft indigo background
- Current round title
- Short learning objective
- Large progress indicator
- Time remaining
- Continue button

Metrics:

- Available cash
- Round progress
- Current fit score
- Team rank or placeholder when unavailable

Supporting content:

- Checklist of current round tasks
- Announcements from lecturer
- Recent team activity
- Learning resources

Do not show all reports on the dashboard. The dashboard is orientation, not analysis.

---

## 9.3 Round 1 market overview

Purpose: help students understand the market before making decisions.

Structure:

- Clear objective callout
- Market segments as comparison cards
- Product attribute preference chart
- Supporting market facts
- “What to notice” learning tip
- Continue button

Segment cards should include:

- Segment name
- Short persona description
- Key preferences
- Market size or potential
- Price sensitivity
- Small icon or illustration

Do not overload segment cards with raw numbers. Put detailed data in expandable sections or a comparison table.

---

## 9.4 Product design screen

Structure:

- Step title and short instruction
- Product name and identity area
- Attribute configuration groups
- Fit score preview panel
- Estimated development cost
- Save and continue actions

Desktop layout:

- Main form left
- Sticky score preview right

Visual attribute input:

- Use sliders, segmented controls, or radio cards depending on the data type
- Show recommended range based on selected target segment
- Highlight trade-offs in a calm callout

Fit score preview:

- Large score value
- Visual progress ring or bar
- Segment match indicators
- Explanation of strongest and weakest fit dimensions
- “Preview only” label before server confirmation

The score panel must not look like a casino or game reward screen.

---

## 9.5 Channel or store selection screen

Use selectable cards for each channel/store option.

Each card includes:

- Channel icon
- Name
- Description
- Setup cost
- Reach
- Suitable segment tags
- Trade-off summary

Selected channel cards should clearly show:

- Indigo border
- Soft indigo background
- Check icon
- Updated total cost

A sticky summary card shows selected channels and remaining budget.

---

## 9.6 Round review screen

This screen should feel calm, clear, and final.

Structure:

- Completion header
- Decision summary sections
- Financial impact summary
- Validation checklist
- Warnings and unresolved issues
- Edit links for each section
- Final submit button

Use a review timeline or grouped cards, not one huge table.

Final submission confirmation must explain:

- Decisions will become locked
- Results may not appear until lecturer processing
- The user should verify all values

---

## 9.7 Results screen

Results should be educational and explainable.

Structure:

- Result summary banner
- Key KPIs
- Performance chart
- Segment performance
- Financial summary
- Explanation of why results occurred
- Suggested reflection questions
- Next round preview

Use neutral language. Avoid “You failed” or excessive celebration.

Preferred language:

- “Your product matched the Urban segment well, but channel reach limited sales.”
- “Consider balancing product fit and distribution coverage in the next round.”

---

## 9.8 Team page

Purpose: support collaboration without becoming a social network.

Content:

- Team name and identity
- Member list with roles
- Decision completion by member or responsibility
- Recent activity
- Optional notes area

Use avatars with initials when profile images are unavailable.

Do not add chat unless explicitly required.

---

## 9.9 Lecturer dashboard

The lecturer dashboard should prioritize classroom control.

Top area:

- Simulation status
- Active round
- Time remaining
- Start, pause, close, and process actions

Main content:

- Team progress table
- Submission status
- Warnings
- Quick announcements
- Recent activity

Use a clear distinction between monitoring actions and destructive controls.

Do not use red for “Close round” until the confirmation stage; use amber or neutral first.

---

## 10. Responsive Behavior

### 10.1 Breakpoints

Use Bootstrap breakpoints:

| Breakpoint | Width | Layout |
|---|---:|---|
| xs | <576 px | Single-column mobile |
| sm | ≥576 px | Large mobile |
| md | ≥768 px | Tablet |
| lg | ≥992 px | Laptop |
| xl | ≥1200 px | Desktop |
| xxl | ≥1400 px | Large desktop |

### 10.2 Mobile rules

- One main column.
- Page padding 16 px.
- Cards use 16 px padding.
- Full-width form controls.
- Minimum target size 44 × 44 px.
- Use sticky bottom actions in multi-step workflows.
- Avoid persistent right-side panels.
- Convert tables into cards when possible.
- Collapse long instructions but show the first sentence.
- Keep progress and save state visible.
- Do not hide essential context inside tooltips.

### 10.3 Tablet rules

- Sidebar may remain collapsed or become off-canvas.
- Two-column layouts are allowed when each column remains at least 320 px.
- Move supporting panels below the main content when crowded.
- Use horizontal step navigation.

### 10.4 Large-screen rules

- Do not stretch content edge to edge.
- Use a max content width of 1600 px.
- Keep text blocks narrower than data surfaces.
- Increase whitespace instead of increasing font size excessively.
- Projector mode should preserve strong contrast and large labels.

---

## 11. Accessibility Requirements

The application must target WCAG 2.2 AA.

Requirements:

- Minimum contrast ratio 4.5:1 for body text
- Visible keyboard focus
- Full keyboard navigation
- Semantic headings
- Labels for all controls
- Error messages connected to inputs
- `aria-live` for HTMX save and validation messages
- Text alternatives for icons and illustrations
- Reduced-motion support
- No information conveyed by color alone
- Screen-reader-friendly charts with textual summaries
- Minimum 44 × 44 px touch targets

Do not remove focus outlines. Customize them to match the design system.

---

## 12. HTMX Interaction Standards

Use HTMX for:

- Saving a decision section
- Updating fit score preview
- Updating cost or budget summary
- Loading report sections
- Filtering tables
- Changing round steps
- Refreshing team status

Every HTMX action must provide:

1. Loading state
2. Success feedback
3. Error feedback
4. Preserved user input after validation failure
5. Accessible status announcement

Use partial replacement at the smallest reasonable region.

Do not replace the entire page for one field update.

### Autosave behavior

Autosave is allowed for drafts.

Display one of these states near the page title or action area:

- Unsaved changes
- Saving…
- Saved just now
- Save failed — retry

Do not autosubmit a round.

---

## 13. Alpine.js Usage

Use Alpine.js only for small local UI behavior:

- Open and close drawers
- Expand and collapse instructions
- Local tabs
- Dropdown menus
- Client-side preview toggles
- Temporary form display logic

Do not put authoritative scoring, finance, validation, or round-state rules in Alpine.js.

---

## 14. Content and Microcopy Style

The interface should speak like a clear university instructor.

Tone:

- Direct
- Supportive
- Concise
- Neutral
- Educational

Use:

- “Choose the segment your product will target.”
- “Your draft has been saved.”
- “Review two missing decisions before submitting.”

Avoid:

- “Awesome! You crushed it!”
- “Oopsie!”
- “Invalid request code 422.”
- “Execute transaction.”

Button labels:

- Save draft
- Continue
- Review decisions
- Submit round
- Edit product
- View report

Do not use “Click here”.

---

## 15. Illustration and Icon Direction

Use simple vector-style illustrations with:

- Clean geometric shapes
- Limited palette
- Soft shadows
- Academic and business themes
- Diverse but non-specific student figures when human figures are used

Appropriate subjects:

- Students collaborating around charts
- Product strategy boards
- Market segments
- Business decisions
- Classroom simulation

Avoid:

- Stock photography
- Photorealistic corporate teams
- Cartoon mascots
- 3D clay icons
- Neon cyberpunk visuals
- Cryptocurrency imagery

Use Bootstrap Icons consistently. Do not mix multiple icon libraries.

Icon size:

- Inline: 16 px
- Button: 18 px
- Navigation: 20 px
- Feature card: 24 px
- Empty state: 40–56 px

---

## 16. Dark Mode

Dark mode is not required for the first release.

Do not implement partial or low-quality dark mode. A strong light theme is more important.

If implemented later:

- Use deep blue-gray surfaces, not pure black.
- Preserve semantic colors and contrast.
- Re-test charts, borders, shadows, and illustrations.

---

## 17. File and Template Structure

```text
frontend/
├── templates/
│   ├── layouts/
│   │   ├── base.html
│   │   ├── public_layout.html
│   │   ├── player_layout.html
│   │   └── lecturer_layout.html
│   ├── components/
│   │   ├── app_shell/
│   │   ├── navigation/
│   │   ├── buttons/
│   │   ├── cards/
│   │   ├── forms/
│   │   ├── inputs/
│   │   ├── stepper/
│   │   ├── badges/
│   │   ├── alerts/
│   │   ├── tables/
│   │   ├── charts/
│   │   ├── modal/
│   │   ├── drawer/
│   │   ├── loading/
│   │   └── empty_state/
│   ├── partials/
│   │   ├── round_status.html
│   │   ├── round_navigation.html
│   │   ├── decision_form.html
│   │   ├── decision_summary.html
│   │   ├── fit_score.html
│   │   ├── financial_summary.html
│   │   ├── validation_messages.html
│   │   ├── autosave_status.html
│   │   └── team_progress.html
│   ├── public/
│   ├── player/
│   └── lecturer/
├── static/
│   ├── css/
│   │   ├── tokens.css
│   │   ├── base.css
│   │   ├── layout.css
│   │   ├── components.css
│   │   ├── utilities.css
│   │   └── pages/
│   ├── js/
│   │   ├── app.js
│   │   ├── htmx-config.js
│   │   └── charts.js
│   └── images/
│       ├── brand/
│       ├── illustrations/
│       └── empty-states/
```

---

## 18. CSS Variable Foundation

The implementation should begin with a token layer similar to this:

```css
:root {
  --color-primary-900: #25316d;
  --color-primary-800: #303f8c;
  --color-primary-700: #3f51b5;
  --color-primary-600: #5264ce;
  --color-primary-100: #e9ecff;
  --color-primary-50: #f4f5ff;

  --color-teal-700: #0f766e;
  --color-teal-600: #0d9488;
  --color-teal-100: #ccfbf1;
  --color-teal-50: #f0fdfa;

  --color-amber-700: #b45309;
  --color-amber-500: #f59e0b;
  --color-amber-100: #fef3c7;
  --color-amber-50: #fffbeb;

  --color-page: #f6f8fc;
  --color-surface: #ffffff;
  --color-surface-muted: #f8fafc;
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #172033;
  --color-text-muted: #64748b;
  --color-text-subtle: #94a3b8;
  --color-heading: #1e2a4a;

  --radius-control: 10px;
  --radius-card: 16px;
  --radius-panel: 20px;

  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.05);
  --shadow-md: 0 8px 24px rgba(30, 41, 59, 0.08);
  --shadow-lg: 0 16px 40px rgba(30, 41, 59, 0.12);
}
```

Customize Bootstrap variables to match these values rather than fighting Bootstrap component by component.

---

## 19. Explicit Do and Do Not Rules for the Implementation Agent

### Do

- Use generous whitespace.
- Use a clear visual hierarchy.
- Create one dominant action per screen.
- Use custom Bootstrap styling based on the tokens in this document.
- Use responsive grids and stack content intentionally.
- Use icons consistently.
- Create thoughtful empty, loading, error, and success states.
- Show students where they are in the round workflow.
- Keep financial and score summaries visible while editing decisions.
- Use plain language and educational explanations.
- Make important information readable from a classroom projector.
- Use reusable components instead of page-specific styling.

### Do not

- Do not use default Bootstrap blue.
- Do not use a generic admin dashboard template unchanged.
- Do not place every piece of content inside identical cards.
- Do not create dense tables for player-facing screens.
- Do not use dark mode as the default.
- Do not use black backgrounds.
- Do not use neon colors.
- Do not use excessive gradients.
- Do not use glassmorphism.
- Do not use large blurred shadows.
- Do not use 3D charts.
- Do not use random icon styles.
- Do not use tiny text.
- Do not hide validation until final submission.
- Do not show raw Django errors to users.
- Do not put business logic in JavaScript.
- Do not make mobile a scaled-down desktop layout.
- Do not use animation as decoration.
- Do not use stock photos.

---

## 20. Acceptance Criteria

The UI is acceptable only when all the following are true:

1. The application has a consistent visual identity across all pages.
2. It does not look like default Bootstrap.
3. The player can identify the current round and step in under three seconds.
4. The main action on each screen is visually obvious.
5. Forms are readable and comfortable on a 13-inch laptop.
6. Mobile screens work without horizontal scrolling, except intentional comparison tables.
7. Tables transform appropriately on small screens.
8. All loading, empty, validation, success, and failure states are designed.
9. All colors and typography use shared tokens.
10. Financial figures are aligned and formatted consistently.
11. The visual style feels suitable for a university classroom.
12. The dashboard is friendly but not childish.
13. The app remains understandable on a classroom projector.
14. Keyboard navigation and visible focus states work.
15. HTMX updates never leave the user uncertain whether data was saved.
16. Final submission is clearly distinguished from draft saving.
17. Reports explain results rather than only displaying numbers.
18. The interface uses whitespace and hierarchy instead of visual clutter.

---

## 21. Implementation Priority

### Phase 1: Design foundation

- Tokens
- Typography
- Page shell
- Sidebar
- Top bar
- Buttons
- Forms
- Cards
- Alerts
- Badges
- Responsive utilities

### Phase 2: Player Round 1

- Dashboard
- Step navigator
- Market overview
- Product design
- Channel selection
- Live summary
- Review and submission
- Result preview states

### Phase 3: Lecturer experience

- Lecturer dashboard
- Team progress
- Round controls
- Announcements
- Results processing status

### Phase 4: Reports and polish

- Charts
- Responsive report tables
- Empty states
- Skeleton loading
- Accessibility review
- Projector testing
- Mobile usability testing

---

## 22. Final Design Direction

The final interface should resemble a thoughtfully designed university business simulation product, not a generic administrative website.

The most important visual characteristics are:

- Deep indigo academic identity
- Soft neutral background
- White structured surfaces
- Teal positive accents
- Warm amber guidance accents
- Spacious layout
- Strong page and step hierarchy
- Friendly instructional language
- Calm data visualization
- Responsive decision workflows

When an implementation choice is not explicitly described, choose the option that is simpler, calmer, more readable, and more academically professional.

---

## 23. Current UI/UX Implementation Status

This section maps the UI specification to what has been implemented and what is pending.

### 23.1 Global shell — implementation status

| Element | Status | Notes |
|---|---|---|
| Fixed left sidebar (desktop) | Implemented | Navy-indigo gradient `#25316D → #202A5E`, 248 px expanded |
| Sidebar navigation | Implemented | Dashboard, Round workspace, Reports, Team, Help links with icons; active state using translucent white + teal indicator |
| Top context bar | Implemented | 72 px height, breadcrumb, simulation name, team badge, round badge, timer chip, user avatar menu |
| Mobile off-canvas drawer | Implemented | Sidebar transforms to off-canvas with overlay via Alpine.js `x-show="sidebarOpen"`; mobile hamburger toggle added to topbar; CSS transitions for slide-in/out |
| Sticky bottom action bar | Implemented | `.sticky-bottom-bar` component: fixed bottom bar visible on mobile (\(\le\) 991px), hidden on desktop; Back/Continue buttons on product design and store selection pages |

### 23.2 Design tokens — implementation status

| Token layer | Status | File |
|---|---|---|
| CSS custom properties | Implemented | `static/css/tokens.css` — all Section 18 variables declared |
| Color palette (indigo/teal/amber) | Implemented | Full palette on `:root` |
| Typography scale (Inter) | Implemented | Google Fonts link, font-size/weight/line-height classes |
| Spacing system (4 px scale) | Implemented | Utility classes for spacing |
| Border radius tokens | Implemented | `--radius-control`, `--radius-card`, `--radius-panel` |
| Shadow tokens | Implemented | `--shadow-sm`, `--shadow-md`, `--shadow-lg` |
| Semantic color states | Implemented | Success, warning, error, info backgrounds/borders/text |

### 23.3 CSS files — implementation status

| File | Status | Purpose |
|---|---|---|
| `tokens.css` | Implemented | CSS custom properties, Bootstrap variable overrides |
| `base.css` | Implemented | Reset, typography, Inter font import, base element styles |
| `layout.css` | Implemented | Page shell, sidebar, topbar, content area, responsive grid |
| `components.css` | Implemented | Buttons, cards, forms, badges, alerts, tables, modals, drawers, loading skeletons |
| `utilities.css` | Implemented | Spacing, display, text, flex helpers |
| `pages.css` | Implemented | Page-specific overrides for dashboard, workspace, product design, etc. |
| `stepper.css` | Implemented | Step navigator states (not-started, current, completed, warning, locked) |
| `home.css` | Implemented | Landing/login page styles |

All CSS files override default Bootstrap styling to match the project's indigo academic identity as specified.

### 23.4 Components — implementation status

| Component | Spec section | Status | Notes |
|---|---|---|---|
| Primary button | 8.1 | Implemented | Indigo bg, 44 px min-height, 10 px radius, hover shadow |
| Secondary button | 8.1 | Implemented | White bg, indigo text, neutral border |
| Tertiary button | 8.1 | Implemented | Transparent bg, indigo text |
| Destructive button | 8.1 | Implemented | Red text + light red surface |
| Standard card | 8.2 | Implemented | White bg, 1 px border, 16 px radius, shaded shadow variant |
| Metric card | 8.2 | Implemented | Icon in 40 px tinted square, muted label, large tabular-numeral metric |
| Learning tip card | 8.2 | Implemented | Light indigo bg, academic icon, title, explanation |
| Standard input | 8.3 | Implemented | 44-48 px height, custom border, 10 px radius, labeled |
| Radio-card choices | 8.3 | Implemented | Selectable cards with icon, name, description, cost, selected indicator |
| Step navigator | 8.4 | Implemented | Numbered steps with status icons, connecting lines, current/complete/locked states |
| Badges / status chips | 8.5 | Implemented | Pill-shaped, muted backgrounds, icon support |
| Alerts / callouts | 8.6 | Implemented | 4 types (info, success, warning, error) with icon, title, message, optional action |
| Empty state | 8.9 | Implemented | Simple icon, title, explanation, optional CTA |
| Skeleton loading | 8.10 | Implemented | Card and table placeholder shimmer animation |
| Modals | 8.11 | Implemented | Clear title, explanation, confirm/cancel, Escape close |
| Side drawers | 8.11 | Implemented | Mobile sidebar off-canvas drawer via Alpine.js; overlay backdrop; slide transition |

### 23.5 Page templates — implementation status

#### Public pages

| Page | Status | Notes |
|---|---|---|
| Login | Implemented | Split layout (illustration left, form right), branded gradient bg, 400 px card, Inter font |
| Home / landing | Implemented | Welcome page with CTA for login or join simulation |

#### Player pages (12 of 12 implemented)

| Screen | Spec section | Data-bound? | HTMX? | Notes |
|---|---|---|---|---|
| Dashboard | 9.2 | Yes | Yes | Welcome header, hero panel with round progress, metric cards (cash, fit score, progress, rank), task checklist, announcements |
| Simulation overview | 9.3 | Yes | No | Market segments as comparison cards, preference chart, market facts, learning tip |
| Round workspace (market overview) | 9.3 | Yes | No | Segment cards, regional market potential table, **Chart.js market composition bar chart** |
| Company identity | 9.2 | Yes | No | Company name text input form, draft saving, name display when set |
| Target segment | 9.2 | Yes | No | 3 radio-card choices (Fashion/Sport/Budget), selected indicator, draft saving |
| Customer needs | 9.3 | Yes | No | Comparison table with importance scores per segment, primary-segment dot indicators |
| Initial capital | 9.2 | Yes | No | Hero panel with capital breakdown, committed costs, available cash |
| Product design | 9.4 | Yes | Yes (HTMX) | **5 per-group HTMX forms**, attribute selectors with cost preview, sticky score sidebar with live HTMX refresh |
| Store selection | 9.5 | Yes | No | Location cards with costs, capacity info, selected state, form submission |
| Fit score review | 9.4 | Yes | No | **json_script serialized** scores, bar chart + radar chart via Chart.js, contribution matrix with `widthratio` bars |
| Decision review | 9.6 | Yes | No | Read-only summary cards per decision area, validation checklist, edit links, submit button with modal confirmation |
| Results | 9.7 | Yes | No | **DPR-aware canvas gauge**, KPI cards, product configuration, company profile, financial summary, learning tip, "calculation pending" empty state |

#### Facilitator pages (8 of 8 data-bound)

| Screen | Spec section | Data-bound? | Notes |
|---|---|---|---|
| Dashboard | 9.9 | Yes | Active/total sessions, team counts, recent submissions table, domain events log |
| Simulation list | — | Yes | All sessions with status badges, team/round counts, join codes, facilitator names |
| Simulation setup | — | No | Wizard UI shell preserved |
| Team management | — | Yes | Teams with company profiles, target segments, round progress %, submission state badges |
| Round control | — | Yes | Session rounds with open/submitted/total team counts, per-round status |
| Round configuration | — | No | Step reorder UI shell preserved |
| Result review | — | Yes | Recent submissions with best fit scores aggregated from `FitScoreResult` |
| Audit log | — | Yes | Tabbed interface (Domain Events / Audit Log / Facilitator Actions) via Alpine.js `x-data` |

### 23.6 Interactive behavior — implementation status

| Feature | Spec section | Status |
|---|---|---|
| HTMX partial updates | 12 | Implemented — per-group product option forms (`hx-post`/`hx-trigger="change"`/`hx-target`), sidebar live refresh, CSRF via cookie in `htmx-config.js` |
| HTMX loading feedback | 12 | Implemented — `htmx:beforeRequest`/`htmx:afterRequest` event listeners with "Saving..."/"Saved just now" states |
| Autosave status indicator | 12 | Implemented — `autosave_status.html` partial with saved/saving/error states |
| Chart.js integration | 8.8 | Implemented — `charts.js` with Chart.js initialization |
| Client-side preview calculations | — | Implemented — instant fit score and cost previews when selecting options |

### 23.7 Responsive behavior — implementation status

| Breakpoint | Layout | Status |
|---|---|---|
| xs (<576 px) | Single-column mobile | Implemented — off-canvas sidebar drawer with overlay, hamburger toggle in topbar, sticky bottom action bars, single-column grids |
| sm (≥576 px) | Large mobile | Implemented |
| md (≥768 px) | Tablet | Implemented — horizontal step navigation, two-column layouts, stacked workspace |
| lg (≥992 px) | Desktop with sidebar | Implemented — three-panel round workspace |
| xl (≥1200 px) | Full desktop | Implemented — 1600 px max content width |
| xxl (≥1400 px) | Large desktop | Implemented |

### 23.8 Accessibility — implementation status

| Requirement | Section | Status |
|---|---|---|
| Color contrast (4.5:1 minimum) | 11 | Implemented — dark navy text on light backgrounds |
| Visible keyboard focus | 11 | Implemented — indigo focus ring on all interactive elements |
| Semantic headings | 11 | Implemented |
| Labels for all controls | 11 | Implemented |
| Error messages connected to inputs | 11 | Implemented |
| `aria-live` for HTMX updates | 11 | Partially implemented |
| Reduced-motion support | 11 | Not implemented |
| Minimum 44×44 px touch targets | 11 | Implemented for buttons and primary actions |
| Screen-reader chart summaries | 11 | Not implemented |
| No info conveyed by color alone | 11 | Partially implemented |

### 23.9 Implementation priority alignment

| Phase | Status |
|---|---|
| Phase 1 (Design foundation) | **Complete** — tokens, typography, page shell, sidebar, topbar (with hamburger toggle), buttons, forms, cards, alerts, badges |
| Phase 2 (Player Round 1) | **Complete** — 12 pages: dashboard, step navigator, market overview (with Chart.js chart), company identity, target segment, customer needs, product design (with per-group HTMX), store selection, fit score review (bar + radar charts), initial capital, decision review/submission, results (with DPR gauge) |
| Phase 3 (Lecturer experience) | **Complete** — 8 data-bound views: dashboard with live metrics, session list, team management, round control with submission counts, result review with fit scores, audit log with Alpine.js tabs |
| Phase 4 (Reports and polish) | **In progress** — Chart.js integration complete (4 chart types), responsive mobile drawer + sticky bars, empty states, skeleton loading; accessibility review, projector testing, and screen-reader chart summaries still pending |

### 23.10 Key remaining UI work

1. **Accessibility review** — reduced motion, screen-reader chart summaries, full keyboard testing
2. **Projector testing** — verify readability at 1920×1080 projection distance
3. **Notifications** — facilitator announcements visible to players
4. **Results page reflection** — suggested reflection questions, next round preview
5. **Autosave polling** — debounced HTMX autosave triggers for draft forms
6. **Tables → cards on mobile** — card transformation for facilitator tables at xs breakpoint
