# Notion Documentation Framework - Migration Guide

## Overview

This directory contains ready-to-use templates for creating Marcus AI's Notion documentation framework. All content is pre-filled based on the current project state.

## Directory Structure

```
notion-framework/
├── 00-README-MIGRATION-GUIDE.md (this file)
├── pages/
│   ├── 01-HOME.md                  # Project home page
│   ├── 02-ARCHITECTURE-OVERVIEW.md # System architecture
│   ├── 03-DIALOGUE-BUCKET.md       # Dialogue/routing module
│   ├── 04-RETRIEVAL-BUCKET.md      # RAG system module
│   ├── 05-MEMORY-BUCKET.md         # Event sourcing module
│   └── 06-SAFETY-BUCKET.md         # Safety/compliance module
└── databases/
    ├── DB1-ADRS.md                 # Architecture decisions
    ├── DB2-MILESTONES.md           # Roadmap/milestones
    ├── DB3-TASKS.md                # Task index
    └── DB4-EXPERIMENTS.md          # Experiments/evals
```

## Migration Steps

### Step 1: Create Notion Workspace Structure

1. Open Notion and create a new page called "Marcus AI - Project Documentation"
2. This will be your root page

### Step 2: Create Databases (Do This First)

**Order matters! Create databases before pages so you can link to them.**

1. **Create ADRs Database**
   - In Notion: Create new database (table view)
   - Name it "Architecture Decision Records (ADRs)"
   - Copy properties schema from `databases/DB1-ADRS.md`
   - Add all 7 ADR entries from the file

2. **Create Milestones Database**
   - Create new database (timeline view recommended)
   - Name it "Milestones & Roadmap"
   - Copy properties from `databases/DB2-MILESTONES.md`
   - Add 3 milestone entries

3. **Create Tasks Database**
   - Create new database (board view by Status)
   - Name it "Tasks Index"
   - Copy properties from `databases/DB3-TASKS.md`
   - Add sample task entries

4. **Create Experiments Database**
   - Create new database (table view)
   - Name it "Experiments & Evaluations"
   - Copy properties from `databases/DB4-EXPERIMENTS.md`
   - Add 3 experiment entries

### Step 3: Create Pages

1. **Home Page**
   - Copy entire content from `pages/01-HOME.md`
   - Paste into your root Notion page
   - Link database views at bottom (use `/linked view` in Notion)

2. **Architecture Overview**
   - Create new page under Home
   - Copy content from `pages/02-ARCHITECTURE-OVERVIEW.md`
   - Add system diagram (use draw.io or Notion's diagram blocks)

3. **Bucket Pages**
   - Create 4 new pages under Home (or in a "Buckets" section)
   - Copy content from:
     - `pages/03-DIALOGUE-BUCKET.md`
     - `pages/04-RETRIEVAL-BUCKET.md`
     - `pages/05-MEMORY-BUCKET.md`
     - `pages/06-SAFETY-BUCKET.md`

### Step 4: Create Relations & Cross-Links

1. **Database Relations:**
   - In ADRs database: Add "Affected Buckets" property (relation to Buckets)
   - In Tasks database: Add "Related ADR" property (relation to ADRs)
   - In Experiments database: Add "Decision" property (relation to ADRs)
   - In Milestones database: Add "Related Tasks" property (relation to Tasks)

2. **Page Cross-Links:**
   - Go through each page and replace `[link]` placeholders with actual Notion links
   - Link buckets to ADRs, ADRs to buckets, etc.

### Step 5: Verify Metadata

Each page should have footer metadata:
- Owner (DRI)
- Stakeholders
- Status
- Last Updated
- Next Review
- Related Buckets/ADRs
- Code Location
- What Changed (last 3)

### Step 6: Test Navigation

Try this user journey:
1. Start at Home → See mission, objectives, quick links
2. Click Architecture → Understand system design
3. Click a Bucket (e.g., Dialogue) → See interfaces, decisions, metrics
4. Click an ADR link → See decision rationale
5. Return to Home → Check databases for milestones/tasks

If you can complete this in < 5 minutes, the structure is good!

## Tips for Notion

### Database Views
- **ADRs**: Create filtered views for "Accepted" vs "Proposed"
- **Milestones**: Use timeline view sorted by Target Date
- **Tasks**: Use board view grouped by Status
- **Experiments**: Use table view with Status filter

### Templates
- Create a "New Bucket Page" template in Notion with the standard structure
- Create a "New ADR" template with all required fields

### Maintenance
- Set calendar reminders for "Next Review" dates
- Update "What's New" on Home page weekly
- Add new ADRs as decisions are made (don't edit existing)

## Success Criteria

✅ All 6 pages created and accessible from Home  
✅ All 4 databases created with sample data  
✅ Cross-links work (can navigate Buckets ↔ ADRs)  
✅ Database relations configured (Tasks → ADRs, etc.)  
✅ New team member can understand system in 30 min  

## Need Help?

- **Question about content**: Check original docs in `/docs/planning/`
- **Question about structure**: Re-read the plan in `/notion-documentation-framework.plan.md`
- **Question about Notion features**: See Notion's official docs

## What This Does NOT Include

- Code snippets (>20 lines) → Link to GitHub instead
- API schemas → Link to `/docs/reference/API_REFERENCE.md`
- Build instructions → Link to `QUICKSTART.md`
- Detailed implementation → Link to source files

Keep Notion for strategy/architecture, keep `/docs` for code-level details!

---

**Created**: Oct 30, 2025  
**By**: AI Assistant  
**For**: Marcus AI Notion Migration Phase 1 MVP


