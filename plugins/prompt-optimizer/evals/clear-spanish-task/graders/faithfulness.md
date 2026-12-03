---
type: llm
weight: 1
---

The prompt inside the code block is written in English and preserves every one of these facts: the file
`src/payments/retry.ts`; retries are currently infinite when the provider returns 503; this took production down on
Tuesday; at most 5 attempts; exponential backoff starting at 200ms; the public interface `PaymentClient` must not
change because other teams use it; no new libraries; tests run with `pnpm test payments`.

It does not present as a requirement anything the input does not support, such as a maximum delay, jitter, handling of
other status codes, or specific error classes.
Done criteria that restate these facts and a request to report results are standard structure and are allowed.
