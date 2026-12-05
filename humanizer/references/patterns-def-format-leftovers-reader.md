# Humanizer Reference D–F: Formatting, leftovers, wrong reader (§19–§26)

## D. Formatting by rule

Templates and visual editors also produce clean formatting. The tell is decoration on every item.

### 19. Bold as decoration
**Problem:** Words are bolded without reason, and vertical lists give every item a bold label and a colon. Remove decorative bold and turn label-heavy lists into prose when the labels add no information.
- *Before:* It blends **OKRs (Objectives and Key Results)**, **KPIs (Key Performance Indicators)**, and visual strategy tools such as the **Business Model Canvas (BMC)** and **Balanced Scorecard (BSC)**.
- *After:* It blends OKRs, KPIs, and visual strategy tools like the Business Model Canvas and Balanced Scorecard.
- *Before (labeled list):* `- **User Experience:** The user experience has been significantly improved with a new interface.` / `- **Performance:** Performance has been enhanced through optimized algorithms.` / `- **Security:** Security has been strengthened with end-to-end encryption.`
- *After:* The update adds a new interface, faster algorithms, and end-to-end encryption.

### 20. Decorative headings
**Problem:** Title Case on every heading, emojis or arrows (`→`) on headings/items, horizontal rules between every section, a top-level heading repeating the document title, or headings written for effect ("The decision, on one screen") instead of naming the content ("How the six options compare"). Use sentence case, remove decoration and rules, and let the title stand once.
- *Before:* `## Strategic Negotiations And Global Partnerships` -> *After:* `## Strategic negotiations and global partnerships`
- *Before:* `🚀 **Launch Phase:** The product launches in Q3` / `💡 **Key Insight:** Users prefer simplicity` -> *After:* `The product launches in Q3. Users prefer simplicity.`

### 21. Curly quotation marks
**Problem:** Curly quotes (“...”) appear where the writer or target format uses straight quotes ("..."). Most editors auto-curl, so this is *weak alone*.

## E. Leftovers from the chat and draft (remove outright)

### 22. Chatbot residue
**Watch for:** I hope this helps, Of course!, Certainly!, Great question!, You're absolutely right, Would you like..., Want me to...?, Should I continue?, let me know, here is a...
**Fix:** Strip the greeting, praise, offer, or closing and keep only the content.

### 23. Knowledge-limit disclaimers and guesses
**Watch for:** as of [date], up to my last training update, while specific details are limited, based on available information, not publicly/widely documented, maintains a low profile, keeps personal details private, likely [grew up/studied/began], it is believed that.
**Fix:** State plainly what the source does not show, or cut the sentence. Never fill a missing source with a plausible guess.

### 24. A heading repeated in the first sentence
**Problem:** A heading followed by a one-line paragraph that restates it (`## Performance` -> `Speed matters.` -> `When users hit a slow page, they leave.`). Delete the restatement line.

### 25. Writing about the document instead of its subject
**Watch for:** what the text replaced ("was added to replace"), how it was assembled ("generated from", "compiled from", "anything unconfirmed is flagged rather than guessed"), or layout narration ("the table below compares", "this section is organized by owner").
**Fix:** Mention previous versions only in changelogs/release notes/migration guides. Keep source credits and actionable caveats; cut method narration. *Weak alone.*
- *Before:* The figures below are drawn from each vendor's published pricing; anything we could not confirm is flagged rather than guessed.
- *After:* Prices are each vendor's published rate. Two vendors publish nothing; call them.

## F. Writing for the wrong reader

Act on this when you can see the surrounding thread or the text is clearly a reply; otherwise leave it alone.

### 26. Re-explaining what the reader knows
**Watch for:** a reply that restates the problem, walks through the diagnosis, and dumps proof queries/numbers before putting the decision in the last line.
**Fix:** Lead with the decision and keep only the reasoning that would change whether the reader agrees (usually one missing fact and any link they need to act). Put diagnosis and proof in the ticket or follow-up doc.
- *Before:* Yeah, you're right, this works around the issue rather than fixing it. The real fix is in `MergeService`: when we move a child under a new parent, it should update `pipeline_id` along with `parent_id`. We can backfill the bad rows from the audit log with `Change.where(field: "pipeline_id", source: "merge")`. I checked QA: 123 past merges, only 6 rows wrong now, so the cleanup is small. Since `MergeService` is shared and not specific to this account, I'd rather open a separate ticket than widen this PR. The fallback here is fine to keep until then.
- *After:* Agreed, this is a workaround. Fixing it properly in `MergeService` would widen this ticket well past its scope: it is shared code, so it means checking the merge flow for every account, plus a backfill for the rows that are already wrong. I'd rather keep this PR account specific and open a separate ticket for the `MergeService` fix and the backfill. Let me know if that works.

## When not to act

Leave watched phrases alone inside quotations, titles, proper names, or meta-discussion of the phrase. Salutations and sign-offs predate chatbots. Text written before November 30, 2022 is not AI-written. Keep details that carry genuine human voice:
- Specific, unusual details ("the lawyer who used to work upstairs from my dentist").
- Mixed feelings and unresolved tension.
- Dated, era-bound slang, memes, or in-jokes.
- First-person choices, genuine asides, or self-corrections.

## Source

Based on [`blader/humanizer`](https://github.com/blader/humanizer) v4.0.0 (MIT) and Wikipedia's ["Signs of AI writing"](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) (WikiProject AI Cleanup).
