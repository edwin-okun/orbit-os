# Orbit OS working instructions

- Prefer existing hardware and free tooling. Follow SOLID, KISS and DRY.
- Primary languages: Python (FastAPI, Pydantic, Tortoise ORM, Django), TypeScript (NestJS, React/Vite), and Java (Spring).
- Design reference: https://developer.apple.com/design/human-interface-guidelines/design-principles
- Inspect hardware before assuming compatibility. Verify board revision, pin labels, logic voltage and supply requirements before wiring.
- Obtain explicit approval for the specific device and firmware before uploading, including bridge firmware. Never flash router firmware or format storage without approval.
- Pause for physical actions or unresolved hardware identity. USB enumeration alone does not prove a Sense Rev2.
- Keep credentials out of Git. Use ignored local configuration and provide only placeholder examples.
- Maintain README.md, ROADMAP.md, docs/hardware.md, docs/wiring.md and docs/progress.md.
- Record compilation separately from upload, serial, sensor and TV validation. Never claim unobserved hardware behavior.
- Use project-local Arduino tooling under .tools; build artifacts belong in build. Do not run an upload as part of setup or compilation.
