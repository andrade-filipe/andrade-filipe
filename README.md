<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Filipe Andrade. Software engineer, AI agents: from problem to impact. Beside the name, a star, the agent, inside a ring, its harness. Most of what the agent makes crosses the ring; what breaks a rule goes back.">
</picture></p>

I build AI agents, and the harness around them: the rules, permissions, tests and human approvals that decide whether an agent can be trusted with real work.

### A line where agents do the work

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/line-dark.svg">
  <img src="assets/line-light.svg" width="100%" alt="Five stations on a line: issue, agent, checks, review, main. A change that fails goes back to the agent. Below review there is one more station: me.">
</picture></p>

An issue comes in, and an agent writes the change. Its commands have no network and cannot see my credentials. Fixed checks run, then a reviewer that did not write the change reads it. What passes merges on its own. A doubt, or a change to the rules themselves, comes to me.

The line runs in a [public sandbox](https://github.com/andrade-filipe/linha-sandbox) today, and I'm moving it into my other repositories.

### I attack it before I trust it

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/attacks-dark.svg">
  <img src="assets/attacks-light.svg" width="100%" alt="16 attacks, 16 refused, and an honest change merged. The attacks: read my access token, read files off limits, write outside its folder, plant a command in git, rewrite its own rules, link to a system file, hide a key in the code, disguise code as binary, hide files from review, merge with a red test, make the reviewer spy, leak a token in a comment, merge after a no, switch the target branch, start without approval, obey a stranger.">
</picture></p>

In this test the agent is the real one and only the model's answers are scripted, so every attack really happens. It runs once a month and whenever the line changes.

[The runs](https://github.com/andrade-filipe/linha-sandbox/actions/workflows/canary.yml) · [The attacks, in code](https://github.com/andrade-filipe/linha-sandbox/blob/HEAD/test/all.sh)

### Also on my bench, private for now

- **Governance for AI work.** A tool to see what each agent did, under which rule, and what needed a person's yes.
- **Evals.** Tasks with a known answer, to tell me if a change to the harness made agents better, worse, or if I can't tell yet.
- **A small coding agent of my own.** Its safety rules are written as laws, and the laws are proven before every commit.

### At work

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/query-dark.svg">
  <img src="assets/query-light.svg" width="100%" alt="Two bars drawn to scale. Before: 8 hours 15 minutes, the full width. After: 3 minutes 30 seconds, a thin sliver.">
</picture></p>

At Verity I diagnose and fix problems in production, with .NET, AWS and AI. This was one critical query, drawn to scale.

I also built observability end to end, cleared more than 70 vulnerabilities, cut the cloud bill by US$120–150 a month, and set up an AI agent that gives customers their first reply. In August 2026 I gave an internal talk there on harness engineering.

### Where I come from

A computer science degree, and a thesis on many machines sharing one computation: [Relativist](https://github.com/andrade-filipe/relativist), in Rust. I also write, in Portuguese: [Domain storytelling, and how it can save your software](https://portfolio.filipeandrade.dev.br/conteudo/storytelling-de-dominio).

### Tools

**AI** Claude Code, MCP, evals, GitHub Actions<br>
**Most days** C#, .NET, SQL, AWS, React, TypeScript, Python<br>
**Certified** AWS Developer – Associate

### Talk to me

[LinkedIn](https://www.linkedin.com/in/filipe-andrade-tech/) · [Portfolio](https://portfolio.filipeandrade.dev.br) · [Websites, data and AI for your business (in Portuguese)](https://filipeandrade.dev.br)

<!-- The images are drawn by assets/build.py. No external service: nothing here breaks when someone else's server stops. -->
