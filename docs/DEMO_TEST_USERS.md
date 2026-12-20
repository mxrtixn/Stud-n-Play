# FluentQuest test students — V3

The **Hamza EL MANOUZI** display-only profile has been **removed**. Your real user account is **not** seeded, reserved, changed or deleted. The separate administrator account retains the username **Hamza** and its own strong password.

## Verified institution and program abbreviations

| Demo student | Country | School | Major | Class | Relationship |
|---|---|---|---|---|---|
| Hassan LOULID | Morocco | **ESTBM** | **IDIA** | **IDIA-2** | Same school, major and class as Chadi |
| Chadi BLAL | Morocco | **ESTBM** | **IDIA** | **IDIA-2** | Same school, major and class as Hassan |
| Abdelbasset BOUZITI | Morocco | **ESTBM** | **IDIA** | **IDIA-1** | Same school and major, different class |
| Zainab KHETTER | Morocco | **ENSIAS** | **GL** | **GL-1** | Different school and major |
| Inas SKOUTY | Morocco | **EMI** | **GI** | **GI-1** | Different school and major |

These names and affiliations are **fictional demonstration assignments**, not claims about real individuals or their enrollment.

The abbreviations refer to real programs:

- **ESTBM** — École Supérieure de Technologie de Béni Mellal; **IDIA** — Ingénierie des Données et Intelligence Artificielle. Official school program listings: https://estbm.ac.ma/formation-initilae.php
- **ENSIAS** — École Nationale Supérieure d'Informatique et d'Analyse des Systèmes; **GL** — Génie Logiciel. Official program: https://ensias.um5.ac.ma/page/g%C3%A9nie-logiciel-gl
- **EMI** — École Mohammadia d'Ingénieurs; **GI** here denotes Génie Informatique (note that **GI** can denote different majors at other schools). Official program: https://www.emi.ac.ma/genie-informatique

## How to sign in to each demo account

On your first start, run `START_WINDOWS.bat` and open **`data/DEMO_LOGINS.txt`**. It contains *every demo student's exact email address and its own freshly generated 24-character random password*. This file is saved ONLY on your local PC and is **not bundled in the ZIP** or served to browsers.

If you need to reset the five demo passwords, run **`RESET_DEMO_WINDOWS.bat`** (or `RESET_DEMO_LINUX_MAC.sh` on Linux/macOS). It invalidates existing demo logins but preserves points.

Fixed demo email addresses:

- `hassan.loulid@demo.fluentquest.test`
- `chadi.blal@demo.fluentquest.test`
- `abdelbasset.bouziti@demo.fluentquest.test`
- `zainab.khetter@demo.fluentquest.test`
- `inas.skouty@demo.fluentquest.test`

The `.test` email domain is reserved for testing, so these are **login identifiers, not real email inboxes**.

## How to test the three leaderboards

1. Log in as **Hassan**. Class (`ESTBM` + `IDIA` + `IDIA-2`) should show Hassan and Chadi; it should NOT show Abdelbasset, Zainab, or Inas.
2. Switch to **School** (`ESTBM`): Hassan, Chadi, and Abdelbasset should appear, but Zainab and Inas should not.
3. Switch to **National** (`Morocco`): all five demo students should be eligible, together with any other Moroccan real students who earned XP.
4. Log in as **Zainab** (`ENSIAS`, `GL-1`) and **Inas** (`EMI`, `GI-1`). Their school and class boards should be different from Hassan's.
5. Compare **This week** and **All time**: the test data includes recent and older room completions, so totals should differ.
6. Register your own account with your preferred name (such as Hamza EL MANOUZI), and choose **ESTBM**, major **IDIA**, class **IDIA-2** to join Hassan and Chadi in a class leaderboard after earning XP. Or use your own genuine school/class details.

All demo rankings and XP show **DEMO** labels. The points were simulated to test ranking logic; they weren't earned by real learners.

## Security/production notes

- `Hamza` administrator credentials remain independent and admin-only. The demo accounts have the `student` role and cannot access admin endpoints.
- The test accounts are created **idempotently**: starting the app again does not delete or duplicate them or reset their passwords.
- Because school and class names are still self-reported, this is NOT yet a verified competition system.
- For public production, set `DEMO_USERS_ENABLED=0` and `DEMO_LEADERBOARD=0` in `.env`; this disables demo sign-in and hides demo scores. Remove the private credentials file and consider a fresh production database.
- Preserve your existing `data` folder when upgrading. New migrations add only the `is_demo` user column and do not delete real profiles.
