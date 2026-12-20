# Stud’n Play 5.1 — Conversation Quality Report

All excerpts below are **real observed transcripts** captured from Stud’n Play 5.1 during live Gemini runs (`gemini-3-flash-preview` and `gemini-3.1-flash-lite`) and deterministic offline runs (`AI_PROVIDER=demo`), compared against the backed-up 5.0 baseline.

---

## 1. The Problematic Airport Conversation — End-to-End Resolution

### 5.0 vs. 5.1 Live Comparison (`Lost at the Airport`)

| Student Turn | 5.0 Baseline Behavior | 5.1 Live Gemini (`gemini-3-flash-preview`) | 5.1 Offline Engine (`demo`) | Separate Coaching Feedback (5.1) |
| --- | --- | --- | --- | --- |
| `hey, i would love to comply about a missing suitecase` | Rigid canned question (`What color and size...`). | *"I'm sorry to hear that. Let me get that noted for you so we can start a report. Could you tell me what color and size the suitcase is?"* | *"What color and size is the missing suitcase?"* | Word choice (`comply` → `report`/`complain`) + Spelling (`suitecase` → `suitcase`). Character stays 100% in role! |
| `it was gren` | **FAILED (`good=False`)** — 4-letter typo `'gren'` unrecognized! | *"I've noted the color as green. Was it a large suitcase or a small carry-on?"* | *"I've noted green. Was it a large suitcase or a small carry-on?"* | *"That detail is saved. Add the remaining information when you can. Spelling: “gren” → “green”."* |
| `it's a small one containing some important reports` | Canned jump to reporting question. | *"Got it, a small green bag with reports inside. Would you like to open a formal report now so we can give you a reference number to track it?"* | *"Would you like to open a report or ask how to track it?"* | *"That communicates the information needed."* |
| `what's the difference?` | Fixed offline explanation only. | *"Opening a report officially logs the bag as missing and gives you a claim reference. Tracking is what you do with that reference later to check for updates. Shall we get that report started for you?"* | *"Opening a report tells us the bag is missing and gives you a claim reference. Tracking uses that reference to check if we've found it..."* | *"That’s a natural question. Now you can choose whether to open a report or track one."* (`0` mistakes) |
| `open a report please` | Canned flight-number prompt. | *"No problem, let's get that filed for you. Do you have your flight number or the baggage tag number handy?"* | *"Of course. What’s your flight number? A baggage tag number works too."* | *"Your report request is saved. Use a made-up flight or baggage number for this exercise."* |
| `AT204` | Generic exercise-finished line. | *"Perfect, I've got everything logged under reference AT204. We'll be in touch as soon as it's located, and we can arrange delivery to your address then. Safe travels."* | *"That’s enough to file the report in this exercise. Keep the claim reference for updates."* | *"You completed the reporting conversation."* (`3/3`, `0` retries, ranked XP awarded) |

### Additional Airport Variations Verified in 5.1 (All 11 Passed)

| Variation | 5.0 Result | 5.1 Result |
| --- | :---: | :---: |
| `Green.` | Pass | **Pass** (saves color, asks size only) |
| `It was gren.` | **FAIL** | **Pass** (fixes typo → `green`, asks size, gives spelling feedback) |
| `My suitecase is green.` | Pass | **Pass** (fixes typo → `suitcase`, saves green) |
| `Actually, it was blue.` / `Wait, it was blue.` | Partial (`Wait,` **FAIL**) | **Pass** (updates `facts['color']='blue'`, acknowledges update without resetting progress) |
| `What's the difference?` | Pass | **Pass** (clear explanation, no loop) |
| `What do you mean?` (while report pending) | **FAIL** (`good=False`) | **Pass** (clarifies flight/tag number requirement in character) |
| `I'd rather track it first.` | **FAIL** (`good=False`) | **Pass** (recognizes tracking preference cleanly) |
| `Open a report please.` | Pass | **Pass** (transitions to pending report, requests flight/tag reference) |
| `Could you help me find it?` | Pass | **Pass** |
| `I don't have my baggage tag.` (before OR after pending) | Early turn **FAIL** | **Pass** (offers flight number alternative, and creates draft report if student lacks both) |
| `Can you explain that again?` | **FAIL** (`good=False`) | **Pass** (rephrases cleanly with non-repeating prompt) |
| `The first one please.` / `The second option.` | **FAIL** | **Pass** (anaphoric choice resolution maps cleanly to open report / track) |

---

## 2. Multi-Room Natural Language & Persona Improvements

### `Fix the Wi-Fi` (Live Gemini `gemini-3-flash-preview`)
- **Student**: `"My laptop Wi-Fi keeps disconnecting every few minutes."`
- **Technician**: *"That's frustrating, especially when you're trying to get work done. Have you already tried restarting the laptop or toggling the Wi-Fi off and back on?"*
- **Student**: `"I turned it off and back on, still nothing."`
- **Technician**: *"Since the restart didn't help, let's try forgetting the campus network in your settings and rejoining it. Would you like me to walk you through those steps or should I just take a look at your network configuration myself?"* (Respects `facts['tried_restart']=True` — never tells the student to restart again!)
- **Student**: `"Could you check my network settings or open a ticket?"`
- **Technician**: *"Sure thing, I'll take a look at those settings right now and if we can't get it stable, I'll get a ticket logged for the senior techs to investigate. Let's see what's going on under the hood."*

### `Check In at a Hotel` (Live Browser & Benchmark Verified)
- **Student**: `"When is breakfast?"` (Out-of-order side question)
- **Receptionist**: *"Breakfast is served downstairs from 7:00 to 10:00. May I have the name on your booking to confirm your reservation?"*
- **Student**: `"Yes, I'm Sarah Martin."` (**Failed in 5.0** → **Passed in 5.1**, remembers `guest_name='Sarah Martin'` AND remembers breakfast was already covered so Objectives `[0, 1]` complete cleanly without re-asking about breakfast!)
- **Student**: `"What time do I have to check out tomorrow?"`
- **Receptionist**: *"Check-out is at 11:00, and you can simply leave your key here at the desk. I hope you have a very comfortable stay with us, Ms. Martin!"*

### Additional Natural Phrasings Fixed Across Other Rooms
- **`new-roommate`**: `"You've been playing games loudly past midnight."` → `"Could we keep quiet after 10?"` → `"Sure, sounds great!"` (All 3 turns failed in 5.0; all 3 succeed naturally in 5.1).
- **`doctor-visit`**: `"I've been sneezing with a runny nose and a backache."` (Failed in 5.0; succeeds in 5.1).
- **`job-interview`**: `"Last semester I made a mobile app in Flutter."` → `"What does a typical week look like for interns?"` (Failed in 5.0; succeeds in 5.1).
- **`phone-appointment`**: `"I need to see Dr. Smith."` → `"How about Wednesday at 3?"` → `"Actually, make it Thursday morning instead."` → `"Yes, Thursday morning works great."` (Failed in 5.0; succeeds with live time correction in 5.1).

---

## 3. Transcript Review Fixes Applied During Overhaul

Critical review of live benchmark transcripts caught and fixed two subtle issues before release:
1. **Unrequested goal volunteering**: In an early `hotel-desk` run, the LLM volunteered the 11:00 check-out time before the student asked Objective 3. Updated `build_turn_system_prompt` to instruct characters to share World facts only when relevant or asked, without spoiling remaining student objectives.
2. **Praise in `english_tip` causing micro-penalty**: When a student wrote a completely valid sentence (`"it's a small one containing some important reports"`), the LLM wrote praise (`"Your sentence is clear... Good job."`) in `english_tip`. Expanded `META_COMMENTARY` filtering in `english_coach.py` and restricted the `0.25` minor quality penalty strictly to verified `Spelling`, `Grammar`, or `Word choice` corrections.

---

## 4. Honest Assessment of Offline vs. Generative Mode

- **Live Gemini (`AI_PROVIDER=auto` or `gemini`)**: Delivers genuinely human, adaptive, persona-rich conversations capable of answering unexpected student questions, acknowledging personal details (like `"Ms. Martin"` or `"important reports"`), and adapting wording fluidly while guarded by backend anti-repetition and state-consistency checks.
- **Offline Engine (`AI_PROVIDER=demo` or during cloud outage)**: Uses deterministic morphological rules, persistent scenario memory, authored side-question knowledge across all 12 rooms, typo repair, English grammar coaching, and optional warmed MiniLM semantic similarity. It reliably prevents loops and maintains educational value with ~62 ms turnaround, though completely unanticipated out-of-domain trivia questions fall back to polite in-character redirection rather than open-world generation.
