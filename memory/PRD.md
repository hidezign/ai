# Prompt2UI Web - Product Requirements Document

## Original Problem Statement
Build "Prompt2UI Web" - a web platform that generates multi-screen UI prototypes from text prompts and allows users to directly export the generated UI into their Figma account as a new editable file.

## Architecture
- **Frontend**: React + Tailwind CSS + shadcn/ui + Framer Motion
- **Backend**: FastAPI (Python) + MongoDB (Motor)
- **AI**: OpenAI GPT-4o via Emergent LLM key
- **Auth**: Figma OAuth2 flow
- **Export**: Figma node tree JSON + SVG generation

## User Personas
1. **UI/UX Designers** - Want quick prototypes from concepts
2. **Product Managers** - Need visual mockups for stakeholder reviews
3. **Developers** - Want UI scaffolding to start building from

## Core Requirements (Static)
1. Prompt input with device/preset/brand configuration
2. AI-generated 3 variant prototypes per prompt
3. Visual preview of each variant's screens
4. Figma OAuth connection
5. Export to Figma (JSON node tree + SVG)
6. Quality checks before export (contrast, CTA, button height, auto-layout)

## What's Been Implemented (Feb 2026)
- [x] Landing page with prompt input, device selector, preset dropdown, brand config
- [x] OpenAI GPT-4o integration for 3-variant generation
- [x] Results page with variant tabs, preview/JSON toggle
- [x] Screen preview renderer (navbar, hero, card, list, cta, form, footer)
- [x] Figma OAuth2 flow (auth, callback, status, disconnect)
- [x] Figma node tree serializer (all 7 component types)
- [x] SVG export generator
- [x] Quality checks (contrast, button height, CTA presence, auto-layout)
- [x] Export section with download JSON, download SVG, copy to clipboard
- [x] MongoDB project storage with history

## Prioritized Backlog
### P0 (Critical)
- None remaining

### P1 (Important)
- Figma file creation via Plugin API companion (REST API limitation)
- Token refresh flow for expired Figma access tokens
- Generation history page with search/filter

### P2 (Nice-to-have)
- Real-time generation streaming
- Variant comparison side-by-side
- Custom component library support
- Collaborative sharing of generated prototypes
- User accounts with project management

## Next Tasks
1. Build generation history dashboard
2. Add Figma token refresh logic
3. Implement variant comparison view
