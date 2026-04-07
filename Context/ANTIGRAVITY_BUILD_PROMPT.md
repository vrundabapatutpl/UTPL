# Build Prompt — Unitech Texmech Document Management Application

You are building a production-ready web application for a real client. All the information you need is in the `context/` folder. Read every file in that folder completely before writing any code. The documents are authoritative — do not invent requirements, do not skip details, do not add anything not listed.

---

## Context files and what each one is

**`Pre-Development Framework Analysis.md`**
The raw business requirement document. Start here to understand the client's problem, who the users are, what the current process looks like, and what pain points the app solves. This is your "why".

**`unitech_texmech_product_spec.md`**
The complete product specification. This is your primary build reference. It contains the user roles and permissions, the full data model with every field of every entity, all 5 workflows with step-by-step detail, every business rule, every calculation formula, the feature list split into MVP / Phase 2 / Implied, and all automations. Every decision you make must be consistent with this document.

**`unitech_texmech_tech_stack.md`**
The technology decisions for this project with the reasoning behind each choice. Use exactly the stack described here — language, framework, frontend approach, database, auth, hosting, and integrations. The rationale is provided so you understand why each choice was made; respect those constraints.

**`designbrief.md`**
The visual and UX design specification. It defines the exact color palette (with hex values), typography, background treatment, motion behaviour, layout rules, and a list of things to explicitly avoid. Every screen you build must follow this brief.

**`modules.md`**
The build plan broken into 15 modules. Each module tells you its complexity, the specific technologies to use, what it takes as input and produces as output, which other modules it depends on, whether it has automations, whether it has a UI, and what manual setup is required before it can go live. Build in dependency order as described.

---

## How to approach the build

1. Read all 5 files fully before starting.
2. Build modules in the dependency order defined in `modules.md`.
3. For each module, cross-reference `unitech_texmech_product_spec.md` to make sure every business rule, validation, and workflow step that touches that module is implemented.
4. Apply the design system from `designbrief.md` to every screen that has a UI.
5. At the end, generate a `SETUP.md` file that compiles all the `MANUAL SETUP` instructions from `modules.md` into a single deployment checklist for the client.

Build the complete application. Do not scaffold, do not leave placeholders, do not defer anything listed as MVP.
