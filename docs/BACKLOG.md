# Backlog

Known gaps to fix later. Notes only.

## Voice languages (beta: ta, ml, te, kn, mr, gu, pa, od)

None of these languages has been reviewed by a native speaker. Their strings are in `docs/lang_review/`.

- **English month names in dates are not read by code.** In codemix mode Sarvam writes a spoken date as "25 December".
  The code's month lookup (`voice/bn_words.month`, which the packs extend) knows only native-script names, so it reads
  the 25 and not the month, and the model has to supply the date. Seen in the round-trip check for all eight languages
  (`scripts/check_lang_roundtrip.py`: 5 of 6, the date failing).
- **Marathi words the code does not read:** 6, 7, 12 and "day after tomorrow". The Marathi words are also ordinary Hindi
  words, so adding them to the shared word lists would change how Hindi is read. Speech-to-text usually returns digits
  for numbers. A fix needs per-language word lists (`lang_packs.alias` does this today only for short yes / no answers).
- **Malayalam and Odia use a Hindi voice** (`aayan_hi_conversational`): Sarvam's docs list no Malayalam or Odia voice.
  A native speaker should judge the accent; switch if Sarvam adds one.
