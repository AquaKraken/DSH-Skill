---
name: cursorrules-lookup
description: Look up established, community-curated coding conventions for a specific framework, language, or tool (Next.js, React, Python/FastAPI, Go, SvelteKit, Rust, testing setups, PR review conventions, and 150+ others) from the awesome-cursorrules collection, and apply them when writing or reviewing code in that stack. Use when starting a new project in a recognized stack, when the user asks for "best practices" or "conventions" for a framework, or when existing project code should be checked against established community patterns for its stack.
---

# Cursor-rules lookup

[`PatrickJS/awesome-cursorrules`](https://github.com/PatrickJS/awesome-cursorrules) is a
community-curated, CC0-licensed (public domain) collection of coding-convention files for over
150 frameworks, languages, and tools — originally written for the Cursor AI editor, but the
substance (naming conventions, architecture patterns, common pitfalls to avoid, idiomatic
library usage) is editor-agnostic and directly useful for any coding task, this one included.

## When to use this

- Starting a new project in a recognized framework/language and the user hasn't specified their
  own conventions — check whether a matching entry exists before defaulting to generic advice.
- The user explicitly asks for "best practices," "conventions," or "how should this be
  structured" for a specific stack.
- Reviewing existing code and wanting to check it against established community patterns for
  that stack, not just general-purpose style.

Don't reach for this on a stack with no clear match, or when the user has already stated their
own project conventions — their stated conventions always win over a generic community rule set.

## How to use it

1. **Get the current index — don't rely on a memorized list.** This repository adds and renames
   entries frequently (dozens of open PRs at any time). Fetch the current README to see the
   actual current file list before picking one:
   ```
   https://raw.githubusercontent.com/PatrickJS/awesome-cursorrules/main/README.md
   ```
   Rules are indexed there by category (Frontend Frameworks, Backend and Full-Stack, Mobile,
   Testing, State Management, Language-Specific, Security, Documentation, and more) as a flat
   list of `rules/<descriptive-slug>.mdc` files — e.g. `rules/nextjs15-supabase-cursorrules-prompt-file.mdc`,
   `rules/python-fastapi-best-practices-cursorrules-prompt-file.mdc`. Match the user's actual
   stack (framework **and** notable libraries — e.g. "Next.js + Supabase" has its own more
   specific entry distinct from plain "Next.js") rather than grabbing the first plausible name.
2. **Fetch the specific rule file** once you know its exact current path:
   ```
   https://raw.githubusercontent.com/PatrickJS/awesome-cursorrules/main/rules/<exact-slug>.mdc
   ```
3. **Adapt, don't transplant.** Each file starts with Cursor-specific frontmatter
   (`description`, `globs`, `alwaysApply`) that controls when *Cursor* auto-attaches the rule to
   its context — that mechanism doesn't apply here, so skip past the frontmatter and apply the
   substantive guidance in the body directly to the task at hand, in your own words, in context,
   rather than dumping the raw file at the user.
4. **If nothing matches well, say so** rather than forcing a loose fit — this collection is
   broad but not exhaustive, and generic good judgment beats a stretched analogy to an unrelated
   stack's conventions.

## A note on staleness

Treat any specific file path or example above as illustrative, not guaranteed current — the
index step (1) is what actually matters, since slugs, categories, and coverage all shift as the
repository grows. If a fetch 404s, re-fetch the README rather than guessing a nearby filename.
