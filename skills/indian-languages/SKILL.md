---
name: indian-languages
description: >-
  Design multilingual Gnani speech flows across recognition and synthesis. Use for Indian locale codes, Hinglish, code-mixed speech, transliteration, native digits and language switching.
license: Apache-2.0
metadata:
  author: ANAMASGARD
  version: "0.1.0"
---

# Choose the language, script and voice separately

Use the documented locale strings for speech requests. English is Indian English.

| Language | Code | Language | Code |
| --- | --- | --- | --- |
| Bengali | `bn-IN` | Kannada | `kn-IN` |
| English | `en-IN` | Malayalam | `ml-IN` |
| Gujarati | `gu-IN` | Marathi | `mr-IN` |
| Hindi | `hi-IN` | Punjabi | `pa-IN` |
| Tamil | `ta-IN` | Telugu | `te-IN` |

## Work through a mixed-language turn

Suppose a caller says “मेरा account balance कितना है?” Decide whether the transcript should preserve Latin business terms, spell everything in Latin, or normalize numbers for downstream processing.

- For Prisma v3.0, use REST form field or realtime header `language_code=hi-IN,en-IN` when these are known candidates. Use `indic-auto` when unknown. With `format=codemix`, English terms can stay in Latin while Hindi stays in Devanagari. Use `transliterate` for whole-utterance Latin script on REST/realtime. Batch has no transliterate style.
- Read `detected_language_code` when present. It can be absent on empty or transliterated output. Short Hindi/Marathi turns share a script and can be ambiguous. Avoid switching a caller's configured language on the evidence of one short greeting.
- On v2.5 specify one locale for REST/realtime. Batch accepts up to three candidates for per-file identification. Hindi/English number formatting uses `format=transcribe`, optionally `itn_native_numerals=true` on REST/realtime. V3 writes numbers itself and ignores the native-numeral setting.
- For a name such as “Vachana”, try a v3 `keyterms` hint or v2.5 word boosting. Compare the same audio with and without the hint. For phone and account numbers, check the actual digits against the fixture.
- For Timbre, use **`language`**, e.g. `hi-IN` or `auto`. The explicit `hi-en` Hinglish option is documented for v2.5. On v3.0 use a supported locale or `auto`. Pick a voice from the selected model's catalog. Keep the desired pronunciation and script of user-facing text separate from the language tag.
- In a hosted agent, configure [language switching](https://docs.gnani.ai/C02_Language_Switch.md) and its supported languages. In a direct Prisma socket commit the current utterance before a language update. Re-evaluate the TTS language for the next reply.

Use the [multilingual guide](https://docs.gnani.ai/resources/indian-languages.md), [output styles](https://docs.gnani.ai/api/STT/output-styles.md) and [official language samples](https://docs.gnani.ai/api/introduction/sample-audio.md) to test transcript text, script, meaningful digits and spoken output separately.
