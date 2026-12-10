# Multipart transcription in Node.js

Run as a backend ES module with `sample.wav` in the working directory. Content type is inferred from the multipart boundary. Always set the file's real name and MIME type.

```javascript
import { readFile } from "node:fs/promises";
const form = new FormData();
form.set("audio_file", new Blob([await readFile("sample.wav")], { type: "audio/wav" }), "sample.wav");
form.set("model", "prisma-v3.0");
form.set("language_code", "hi-IN,en-IN");
form.set("format", "codemix");
const r = await fetch("https://api.vachana.ai/stt/v3", {
  method: "POST", body: form, headers: { "X-API-Key-ID": process.env.GNANI_API_KEY },
  signal: AbortSignal.timeout(45000),
});
if (!r.ok) throw new Error("Prisma HTTP " + r.status);
const { transcript, detected_language_code, truncated } = await r.json();
console.log({ transcript, detected_language_code, truncated });
```

For v2.5 omit `model`, use one locale and remove `codemix`. The [model page](https://docs.gnani.ai/api/STT/models/prisma-v2-5.md) allows an explicit value, while the [naming map](https://docs.gnani.ai/resources/naming-map.md) recommends omission on REST. Explicit selection of v3.0 is essential.

| Requirement | How to express it |
| --- | --- |
| Spell names on v3.0 | Form `keyterms` as a JSON-encoded array of up to 200 words or short phrases. Optional `topic`, prior clip's `previous_text`, or one to four `speaker_names`. In the SDK use `keywords=`. |
| Boost names on v2.5 | Form `bias_list` and `bias_score`. Use single words and a documented nonzero score. Use direct HTTP when the installed SDK has no parameter. |
| Correct a recurring phrase | Send `enable_substitution=true` and a JSON-encoded `substitution_map`, e.g. `[{"patterns":["AC me"],"replacement":"Acme"}]`. Validate the result on a short known utterance. |
| Write numbers or mixed speech | Choose `format` deliberately. V3 supports `verbatim`, `transcribe`, `codemix` and `transliterate` on REST. V2.5 supports `verbatim` and Hindi/English `transcribe`. |

Check [v3.0 context](https://docs.gnani.ai/api/STT/models/prisma-v3.md), [find-and-replace](https://docs.gnani.ai/api/STT/find-and-replace.md) and [number formatting](https://docs.gnani.ai/api/STT/format-numbers.md) before combining options.
