# Humanizer Reference A: Staging instead of stating (§1–§5)

These are the strongest and most frequent tells in current model prose. Act on a single sighting.

## 1. Not X but Y

**Watch for:** not X but Y; not just, not only, or not merely X, but Y; it's not X, it's Y; X rather than Y; split across sentences ("This does not mean X. It means Y."); clipped negative tail ("..., no guessing"). Applies in every language.

**Problem:** The negative half names something no one claimed so the positive half sounds larger. State the point directly. Keep a contrast only when the negative half corrects a belief the reader actually holds, or when both halves carry real information.

- **Before:** It's not just about the beat riding under the vocals; it's part of the aggression and atmosphere. It's not merely a song, it's a statement.
- **After:** The heavy beat makes the song sound more aggressive.
- **Before (split):** This does not mean every choice is equal. It means there is no external system that confirms which choice is right.
- **After:** The choices differ, but no outside system will tell you which one is right.
- **Before (clipped tail):** The options come from the selected item, no guessing.
- **After:** The options come from the selected item, so the user does not have to guess.

## 2. One-line closers and dramatic fragments

**Watch for:** a one-sentence paragraph restating the paragraph before it; "That is the real win."; "That distinction matters."; "Read that again."; "Let that sink in."; repeated closers across sections; sentences explaining what an example just showed ("This shows the importance of...", "The message was clear:", "It was a lesson in patience."); stacked fragments ("No aesthetic prior. No nostalgia."); ALL CAPS or period-spaced emphasis ("every. single. day."); closing "Overall" or "Ultimately" sentences restating an already-given verdict.

**Problem:** Asks the reader to pause on a claim instead of adding to it. Cut restating closers; keep a short line only when it adds a new fact or consequence. Merge fragments into one specific claim.

- **Before:** Then AlphaEvolve arrived. It had no preference for symmetry. No aesthetic prior. No nostalgia for human taste. The old rules were gone.
- **After:** AlphaEvolve had no preference for symmetry or for designs that look human-made, so the old rules stopped applying.

## 3. Sayings that sound deep

**Watch for:** the real question is, at its core, in reality, what really matters, fundamentally, the deeper issue, the heart of the matter, X is the Y of Z, X becomes a trap, X is not a tool but a mirror, the language of, the currency of, the architecture of.

**Problem:** An ordinary point is dressed as a hidden truth or aphorism without adding detail. Replace the saying with the specific claim.

- **Before:** The real question is whether teams can adapt. At its core, what really matters is organizational readiness.
- **After:** The question is whether teams can adapt. That mostly depends on whether the organization is ready to change its habits.
- **Before (aphorism):** Symmetry is the language of trust. Efficiency becomes a trap when teams forget the human layer.
- **After:** Symmetric layouts often feel more predictable to users. Teams can over-optimize workflows and miss how people use them.

## 4. Staged run-up before the point

**Watch for:** Let's dive in, let's explore, let's break this down, here's what you need to know, now let's look at, without further ado, heads up, quick note, Honestly?, Look, Here's the thing, The thing is, Let's be honest, Real talk, casual staging ("one thing that bit me, so pay attention"), and `"the part"` in place of a named thing (the hard part is, the new part is that, the part that matters is, the part worth X).

**Problem:** Announces the point or stages candor instead of making the point. Remove the run-up; name the thing or state the claim directly. Leave literal uses ("one part of a multipart upload") alone.

- **Before:** Let's dive into how caching works in Next.js. Here's what you need to know.
- **After:** Next.js caches data at multiple layers, including request memoization, the data cache, and the router cache.
- **Before ("the part"):** Sharing one build folder nearly works. This post is about the part that doesn't. The slow part is the dependencies.
- **After:** Sharing one build folder saves space, but one checkout can end up running another checkout's code. Most of the build time goes to the dependencies.

## 5. Arguing with no one

**Watch for:** This isn't (mainly) about, I'm not saying, To be clear, Don't get me wrong, This is not to say, Some might say... but, A tempting/obvious approach would be, One might be tempted to, You might think... but, It would be easy to just.

**Problem:** Answers an objection or rejects an option that appears nowhere else. Cut the defense; if it contains a real claim, state it directly. Keep objections the text actually attributes or options a reader would genuinely weigh.

- **Before:** Session tokens are rotated every 24 hours. A tempting approach would be to rotate them by restarting the auth service on a cron job, but that would drop every active session. Rotation happens in place, and clients refresh transparently.
- **After:** Session tokens rotate in place every 24 hours, and clients refresh transparently.
