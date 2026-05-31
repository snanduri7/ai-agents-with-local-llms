# Decision 001

Use Qwen tokenizer instead of chunk counting.

Reason:
Chunk count is not a token count.

Impact:
Accurate prompt and output token metrics.

# Decision 002

Allow prompts larger than configured context.

Reason:
Learning lab should demonstrate effects of oversized prompts.

Impact:
Users can observe latency and context pressure.
