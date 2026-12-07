# Semantic Compiler V2

This is a Python experiment in turning a rough request into a brief someone can review and hand to an agent. I keep the compiler rules in [plain English](semantic_source/). The Python code builds the prompt, checks the model's structured response, and writes the results to disk.

A valid run writes a manifest, structured JSON, a human-readable brief, and an agent handoff. It also saves the prompt and validation result so I can see what happened when a run fails.

## Try it

Requires Python 3.11 or later and [uv](https://docs.astral.sh/uv/). This example uses a test fixture as the model response, so it runs without a model server or API key.

```sh
uv sync --locked --extra dev
uv run semantic-compiler compile examples/seed_intent.md \
  --cpu command \
  --model-command "python tests/fixtures/mock_model_cpu.py" \
  --out builds/example
```

Start with `builds/example/manifest.json` and `builds/example/human/brief.md`. Run `uv run pytest` to test the harness.

See [the architecture](docs/ARCHITECTURE.md) for the compile steps and [the bootstrap guide](docs/BOOTSTRAP.md) for local model setup and the optional Linux service.

## License

Source-available, all rights reserved. See [LICENSE](LICENSE), [NOTICE](NOTICE), and [PROVENANCE](PROVENANCE.md) for the terms and attribution.
