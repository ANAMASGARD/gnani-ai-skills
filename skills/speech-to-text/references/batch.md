# Finish a batch job and retrieve the transcript

Use the Model API base `https://api.vachana.ai` and `X-API-Key-ID` on Gnani job requests. The REST clip limit does not apply. The documented file-duration limit is four hours.

## Runnable Python lifecycle

For one local `sample.wav`, the following uses `gnani-vachana`. Keep the job ID if your process times out. Waiting locally does not stop a remote job.

```python
from gnani.stt import GnaniSTTBatchClient

client = GnaniSTTBatchClient(timeout=30, upload_timeout=60)
job = client.create_job(["sample.wav"], language_code="en-IN", model="prisma-v3.0",
                        diarization=True, start=False)
print(job.id)
job.start()
job.wait(timeout=180, poll_interval=10)
for item in job.files():
    if item.ok:
        print(item.text)
    else:
        print(item.status)
```

## Raw protocol

1. **Create** via `POST /stt/v3/batch/jobs`. For multipart requests use repeated `files` fields plus JSON `config`, e.g. `{"model":"prisma-v3.0","language_code":"en-IN","with_diarization":true}`. Capture `job_id` from `CREATED`. Direct uploads are limited to 10 MB per file. ZIP input and public URLs/cloud paths have different source schemas.
2. For externally hosted files use JSON `source.type="cloud_storage"`, `source.auth.mode="public"` and `source.paths` containing the authorized URLs or storage paths. Do not put bucket credentials in the payload. For large local files the docs describe `POST /stt/v3/batch/v2/jobs`, `source.type="direct_upload_url"` and `source.files`. Upload each file with a raw **PUT** to its returned `uploads[].url` **without the Gnani key**. Check availability for the account before relying on this route. Do not start until every upload succeeds.
3. **Start** once with `POST /stt/v3/batch/jobs/{job_id}/start`. Poll `GET /stt/v3/batch/jobs/{job_id}` no faster than every 10 seconds (30 seconds for jobs of 100+ files). Bound the total wait. `STARTING`, `QUEUED`, `IN_PROGRESS` and `CANCELLING` are nonterminal.
4. **Finish** on `COMPLETED` or inspect per-file outcomes on `PARTIAL_FAILURE`. Stop on `START_FAILED`, `FAILED` or `CANCELLED`. `GET .../{job_id}/files` returns `data[]`, with a temporary `transcript_url` for completed files. Fetch each result **without** an API header and read `full_transcript` or `segments`. Refresh the listing if a URL expires.
5. Both job and file listings use cursor pagination. Send `limit`, then `cursor=pagination.next_cursor` while `has_more`. A user-authorized cancellation uses `POST .../{job_id}/cancel`. A receiver configured through `callback_url` can receive completion, partial failure, failure or cancellation. Deduplicate notifications by job before applying downstream effects.

V3 accepts `keyterms` with `topic` (30–1,600 characters) or `speaker_names` alone. Leave out `previous_text`, substitution and `transliterate`. V2.5 batch supports word boosting and up to three language candidates per file. V2.5 REST/realtime number formatting does not carry over. Use `with_denoise` for noisy input and `num_speakers` as an upper bound for diarization.

See [job creation and inputs](https://docs.gnani.ai/api/STTBatch/Create_Job.md), [states and webhooks](https://docs.gnani.ai/api/STTBatch/Introduction.md), [file results](https://docs.gnani.ai/api/STTBatch/Get_Job_Files.md) and the [SDK lifecycle](https://docs.gnani.ai/python-sdk/speech-to-text-batch.md).
