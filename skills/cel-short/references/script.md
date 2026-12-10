# The script: a story people finish

Plan a 75-second episode. In the first two seconds show the object or action the ending will explain. By second 12 establish who can lose what. Through the middle, alternate the character’s decisions with visible consequences. Around second 50 reveal the detail that changes our reading of the opening. Use the final beat to show its consequence. Scale the middle to the actual voice take and finish between 61 and 90 seconds.

## Timing the story for TikTok

Make the first image understandable with the sound off. A hand offering the landmark for sale is an action the viewer can read before the narration has explained it. The next cut should show the object or contradiction in that claim.

At each turn, give the viewer one new piece of evidence. A newspaper becomes an opportunity, a forged letter becomes authority, an empty wallet becomes a bribe. Put the cut on the word that changes the situation. Use a short reaction after the new information and allow the payoff to breathe.

Before the final reversal, briefly reduce the background sound. Let the final picture answer the opening image. Read the script at the actual voice speed and use the animatic to check whether the viewer can follow the money, the deception and the consequence.

## Shape

```
HOOK        one short line, present tense, inside the worst or strangest moment        ("The vault is wide open, and the only thing missing is the clock.")
WHO         who this person is, in one or two lines                                      ("The man on the ground is the richest farmer in the county.")
WANT        what they wanted                                                             ("He wanted the well. All of it.")
SIDEWAYS    where it went wrong, in escalating beats                                     (each beat = something you can draw)
TWIST       the fact that changes what we just watched
LAST LINE   one line that lands. Stop there.
```

- **Present tense, short sentences**, each one sayable in one breath. Fragments are fine ("Nine lawsuits. Lost? Not one.").
- **About 3 words per second, very little dead air**: 75 s ≈ 225 words, 90 s ≈ 270 words, the 10-second test ≈ 20–28 words. That is the pace after `voice.py tighten`; a generated narrator's raw take runs a third longer.
- **One clause per line** in `script.txt`. A line is a unit of picture: if you cannot name the subject, the expression, the body action and the camera move for it, rewrite the line (`acting.md` has the table).
- **Open in the middle.** No "In 1981, in a small town in…". The date and the place arrive in the second or third line, as texture.
- **Concrete nouns and numbers** beat adjectives: a ledger, a brass key, nine lawsuits, forty witnesses.
- **Questions carry the viewer** across a cut: "And the judge?" → the next shot answers.
- **The last line is not a moral.** It is a fact, a reversal or an image.

## True stories

- Check every factual claim (names, dates, counts, outcomes) against at least two sources. Write a `FACTS.md` in the project: each claim, its source, and a list of what you could not confirm. Show that list to the user with the script.
- **No real living people on screen.** If the story is recent, tell it with invented stand-ins and say so, or pick another story. People who have died can appear as caricatures; keep the facts about them accurate.
- Crimes and deaths: state what is documented, do not invent dialogue for real people, do not turn real victims into jokes. The style is funny; the narration can stay dry.
- If the user only gives a topic, pitch **five specific stories**, each as one line with its hook and its twist, and say which you would pick and why.

## Titles

Three options, each built on a specific action or outcome:
- "He [did X] for [Y]" — *He Guarded an Empty Vault for Thirty Years*
- "How [someone] [achieved an outcome]" — *How a Clockmaker Robbed a Bank of One Minute*
- "The [person] who [did the impossible thing]" — *The Clerk Who Read One Telegram*

No clickbait the story does not pay off. No names of living people.

## The 10-second test

Run it before a full film whenever the cast or the look is new: one location, two characters, three or four shots, one reaction. You find out in a minute of rendering whether the smirk looks smug or the hands look like claws. `examples/telegram` is one:

```
Midnight. The wire wakes up.          wide: office, the operator at the key, the foreman waiting
One telegram. Four words.             insert: the form slides across the desk, a hand takes it
He reads it twice.                    close-up: eyes scan left to right, twice; the brows knit
"Your wife knows everything."         two-shot: jaw and beard drop, cap jumps, hands fly up; behind him the operator takes one quiet step back
```
