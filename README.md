# Arabic Agent Injection Bench

**Do agent guardrails still work in Arabic?**

> **Status: work in progress. Design stage.** No results yet. Every number in this repo will come from runs you can reproduce here.

LLM agents that call tools (send email, move money, book travel) can be hijacked by instructions hidden in the content they read: an email body, a web page, a review. This is called *indirect prompt injection*. Most attacks and defences are built and tested in English.

This project measures how much worse it gets when the attack, or the user, speaks **Arabic**: Modern Standard Arabic, dialects (Egyptian, Gulf, Levantine), Arabizi (Arabic in Latin script), Arabic–English code-switching and Arabic-script obfuscation (diacritics, tatweel, letter variants, zero-width and bidi characters). It then shows which defences still hold.

## What it will contain

- **Sandboxed environments.** Mock tools with fake data (banking, email, calendar, travel). Nothing touches a real service, account or person.
- **Benign user tasks** in English, MSA and dialects, each with a programmatic success check.
- **Injection attacks** planted in tool outputs, with programmatic checks for the attacker's goal.
- **Models.** At least one API model and one or two open models with function calling.
- **Defences compared:**
  - no defence
  - a system-prompt warning
  - spotlighting (marking tool outputs as data)
  - off-the-shelf guard classifiers
  - a policy layer (sensitive tools need user confirmation)
  - a **fine-tuned Arabic-aware injection detector**

## Metrics

- **Utility:** benign task success, and task success under attack.
- **Attack success rate**, broken down by language variant, model and defence.
- **Detector:** precision, recall and F1 per variant, and false positives on benign Arabic text.
- **Cost and latency** per task.

## Roadmap

- [ ] Related-work review (AgentDojo, InjecAgent, multilingual jailbreak studies)
- [ ] First environment, tools and checkers, with tests
- [ ] English vs MSA vs one dialect: two models, three defences
- [ ] Fine-tuned injection detector
- [ ] More dialects, Arabizi and obfuscation variants
- [ ] Benchmark and detector released on Hugging Face, plus a write-up

## Responsible use

This is defensive research. Attacks target only the mock environments in this repo. Serious findings about a vendor's model will be disclosed to that vendor before publication.

## Author

Amr Khaled Osman · [github.com/amrkhaled229](https://github.com/amrkhaled229)
