<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Filipe Andrade, software engineer: from problem to impact. Beside the name, two mirrored trees of interaction combinators meet and cancel out, round by round, until only straight wires are left.">
</picture></p>

I take problems in production from diagnosis to fix, and I measure what changed. At Verity I work with .NET, AWS and AI. The rest of the time I do research: first on many machines sharing one computation, now on AI agents sharing one codebase.

### At work

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/query-dark.svg">
  <img src="assets/query-light.svg" width="100%" alt="Two bars drawn to scale. Before: 8 hours 15 minutes, the full width. After: 3 minutes 30 seconds, a thin sliver.">
</picture></p>

A critical query at Verity, before and after. The bars are to scale, and so is the clock: one second here is one hour there.

I also built observability from end to end, cleared more than 70 vulnerabilities, took US$120–150 a month off the cloud bill, and put an AI agent on the first reply to customers.

### In research: [Relativist](https://github.com/andrade-filipe/relativist)

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/runs-dark.svg">
  <img src="assets/runs-light.svg" width="100%" alt="2,760 dots in three blocks: 920 runs with 2 workers, 920 with 4 and 920 with 8. Every dot has the same colour, because no run differed from the single-machine result.">
</picture></p>

If many machines share one computation, and each works in its own order, do you still get the answer one machine would give? My undergraduate thesis says yes, for programs that end, and Relativist tests it in Rust. Each dot is one run, checked against the single-machine result. A mismatch would be red. In 2,760 runs there is none. The workers still share one computer; separate machines come next.

[Code](https://github.com/andrade-filipe/relativist) · [Thesis (PDF, translated)](https://github.com/andrade-filipe/relativist/blob/main/docs/article_read_only/article_en_us.pdf) · [The data behind the dots](https://github.com/andrade-filipe/relativist/tree/main/reproduce_article/results/locked)

<details>
<summary>How the runs were checked</summary>

- 2,280 runs inside one process, and 480 as containers talking over TCP.
- 2,220 compared by full graph isomorphism, and 540 by structural counts.
- The check does catch bugs. It flagged 12 runs of an early v2 build, and that data is in the repository too.

</details>

### Right now: AI agents that ship

<p><picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/line-dark.svg">
  <img src="assets/line-light.svg" width="100%" alt="Five stations on a line: issue, agent, checks, review, main. A change that fails a check goes back to the agent.">
</picture></p>

I'm building this line. An agent takes an issue and opens a pull request. Then fixed checks and a separate reviewer decide whether it gets in, and a change that fails goes back. Relativist is the first repository on it, and the [shared standard](https://github.com/andrade-filipe/.github) is public.

### Also built

- **[senior_ai](https://github.com/andrade-filipe/senior_ai)**: a JSON file goes in, a working AI agent comes out. It reads a medical order from an image, finds the exam codes and books the appointment, and personal data is masked twice on the way. *Python, MCP, FastAPI*
- **[questlang-compiler](https://github.com/andrade-filipe/questlang-compiler)**: the front end of a compiler for a small language, from lexer to symbol table. *Rust*
- **Fleet dashboard** (private): the data the owner of a transport company decides with, collected and shown in one place. *Python, Streamlit*
- **Kairós** (private): real-time stage control for the services at my church. *JavaScript*

I also write, in Portuguese: [Domain storytelling, and how it can save your software](https://portfolio.filipeandrade.dev.br/conteudo/storytelling-de-dominio).

### Tools

**Most days** C#, .NET, SQL, AWS, React, TypeScript, Python<br>
**Research** Rust<br>
**On paper** BSc in Computer Science, AWS Certified Developer – Associate

### Talk to me

[LinkedIn](https://www.linkedin.com/in/filipe-andrade-tech/) · [Portfolio](https://portfolio.filipeandrade.dev.br) · [Websites, data and AI for your business (in Portuguese)](https://filipeandrade.dev.br)

<!-- The images are drawn by assets/build.py. No external service: nothing here breaks when someone else's server stops. -->
