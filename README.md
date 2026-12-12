# Creative Workflow Orchestration: a human-in-the-loop AI pipeline

A prototype that chains the stages of a creative job (research, concept, prompt drafting, image and video creation, review and revision) into one workflow. AI agents handle the repeatable steps. A person approves the work before anything is published.

This repo is a write-up of the design. It contains no client data.

**Stack:** n8n, Python, multimodal LLMs, Runway (plus image tools such as Midjourney, Stable Diffusion/ComfyUI, Adobe Firefly and Leonardo AI for comparison)

## The pipeline

```mermaid
flowchart LR
    A[Brief / topic] --> B[Research agent: topic and visual references]
    B --> C[Concept agent: ideas and prompt drafts]
    C --> D[Generation: images and video]
    D --> E{Human review}
    E -- approve --> F[Publish-ready assets]
    E -- revise --> C
```

1. **Brief.** A short topic or request starts the run.
2. **Research.** An agent collects topic notes and visual references and writes them into a shared context.
3. **Concept and prompts.** A second agent turns the research into concepts and drafts the generation prompts.
4. **Generation.** The prompts go to image and video tools. Which tool is used depends on the kind of asset.
5. **Human review.** A person sees the assets next to the prompt that made them and either approves or sends notes back.
6. **Revision loop.** Notes go back to the concept step, and the prompts are rewritten before anything is regenerated.

## Why a human approval gate

Generated visuals can be off-brief, inconsistent from one run to the next, or simply wrong in ways a checker won't catch. The agents do the research and first drafts. A person makes the call on whether the work goes out.

## Orchestration questions I looked at

- **Task planning:** how to split one creative request into steps an agent can finish on its own.
- **Tool selection:** which tool suits which asset, and how the workflow decides.
- **Context management:** what each step needs to carry forward (brief, references, approved prompts) and what it should leave out.
- **Revision handling:** how reviewer notes change the next prompt instead of starting over.

## How I check reliability

The same approach I use on chat and voice bots at work:

- Run the same brief several times and compare the results for consistency.
- Keep a list of failure cases (off-brief output, drifting style, ignored instructions) and test fixes against that list.
- Test prompts against injection and unexpected input.
- Record where the pipeline needs a person and where it can run alone.

## Limits and open questions

- Style consistency across a series of images is hard to keep without tight prompts and references.
- Image and video tools change quickly, so tool choice needs reviewing often.
- Automatic checks catch format and rule problems, but a person still judges taste and brief fit.

## About

Built by Hamzah Shaikh, AI engineer working on agentic AI, automation and multilingual voice and chat systems.
GitHub: github.com/hamzaai170 | LinkedIn: linkedin.com/in/hamzah-shaikh-8b9a37357
