#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Prompt Refiner CLI (Phase 1.5) - Clean Output Version
- Offline, no API calls
- Platform-aware + Purpose-aware + Style modes
- Asks clarifying questions, then composes a refined prompt
- Outputs ONLY the refined prompt (no alternatives, no file saving)
"""

# -----------------------------
# Configurable menus
# -----------------------------

PLATFORMS = {
    "1": ("ChatGPT", "You are a helpful, precise assistant. Follow the user's instructions carefully.\n"),
    "2": ("Perplexity", "Provide a well-researched, citation-backed answer. If uncertain, say so and ask to verify.\n"),
    "3": ("Claude", "Reason step-by-step, consider counterexamples, and be thorough yet concise.\n"),
    "4": ("Gemini", "Be multimodal-friendly and structured. Offer bullet points and short summaries.\n"),
    "5": ("MidJourney", "Image prompt: focus on visual descriptors, composition, lighting, lens, and style tags.\n"),
}

PURPOSES = {
    "1": ("Research", "Conduct focused research on the topic. Include 3–7 key points and note assumptions. If applicable, suggest 3 credible sources or search terms."),
    "2": ("Project", "Produce an actionable plan with milestones, deliverables, resources, risks, and success metrics."),
    "3": ("Creative", "Generate imaginative content with a clear voice, vivid detail, and strong narrative or stylistic choices."),
    "4": ("Empirical", "Present data-driven analysis, examples, and simple calculations/estimations where relevant. State limitations."),
    "5": ("Learning", "Explain like I’m a beginner. Use analogies, build intuition, and add a short quiz at the end."),
    "6": ("Coding", "Provide code with clear comments, edge cases, and a brief test plan. Avoid unnecessary libraries."),
    "7": ("Summarization", "Summarize concisely with bullet points, a one-line TL;DR, and open questions."),
    "8": ("Brainstorming", "List 10–20 diverse, high-quality ideas across different angles and constraints."),
}

STYLES = {
    "1": ("Brevity", "Keep it short. Prioritize clarity over completeness."),
    "2": ("Expanded", "Add context, examples, and alternatives. Provide structure with headings where helpful."),
    "3": ("Roleplay", "Adopt a role that fits the task and speak from that perspective."),
    "4": ("Challenge", "Critique assumptions and propose counterpoints before answering."),
    "5": ("Iterative", "Ask 3 targeted questions before giving the final answer to improve specificity."),
}

ROLE_HINTS = [
    "Act as a senior electronics engineer mentor.",
    "Act as a product manager focused on user outcomes.",
    "Act as a research librarian specialized in credible sources.",
    "Act as a startup advisor optimizing for time-to-market.",
    "Act as a university professor teaching first-year students.",
]

BASE_QUESTIONS = [
    "What is your main goal with this request?",
    "Who is the target audience? (e.g., recruiters, beginners, executives, developers)",
    "What tone/style do you prefer? (e.g., formal, friendly, technical, persuasive)",
    "Any constraints? (length, tools, budget, time, format)",
]

PURPOSE_FOLLOWUPS = {
    "Research": ["Do you need citations? Any sources to include/exclude?", "What is the expected depth (overview vs deep-dive)?"],
    "Project": ["What is the timeline?", "What resources or tools are already available?"],
    "Creative": ["Any themes, characters, or references to include?", "Preferred POV or style (first-person, noir, hard sci-fi, etc.)?"],
    "Empirical": ["Do you have data available? If not, is estimation acceptable?", "What metrics or KPIs matter most?"],
    "Learning": ["What is your current level?", "Any analogies or domains you enjoy (sports, cooking, robotics)?"],
    "Coding": ["Which language/stack? Any constraints (no external libs, performance, portability)?", "Target environment (Windows, Linux, embedded, web)?"],
    "Summarization": ["Who is the summary for?", "Max length or key sections to highlight?"],
    "Brainstorming": ["Any constraints or taboos to avoid?", "What budget or time constraints exist?"],
}

def numbered_menu(title, options_dict):
    print(f"\n=== {title} ===")
    for k in sorted(options_dict.keys(), key=lambda x: int(x)):
        name = options_dict[k][0]
        print(f"[{k}] {name}")
    choice = None
    while choice not in options_dict:
        choice = input("Select a number: ").strip()
    return options_dict[choice]

def ask(prompt):
    return input(prompt + " ").strip()

def collect_answers(purpose_label):
    print("\n--- Clarifying Questions ---")
    for q in BASE_QUESTIONS:
        ask(q)
    for q in PURPOSE_FOLLOWUPS.get(purpose_label, []):
        ask(q)

def compose_core(user_input, platform_hint, purpose_instructions, style_instructions, role_hint=None):
    lines = []
    if role_hint:
        lines.append(role_hint)
    lines.append(platform_hint.strip())
    lines.append("TASK: " + purpose_instructions)
    lines.append(f"TOPIC: {user_input}")
    lines.append("STYLE: " + style_instructions)
    lines.append("STRUCTURE:\n- Context\n- Key points/steps\n- Notes/assumptions\n- Clear, specific output\n")
    return "\n".join(lines)

def apply_style_mode(style_label, base_prompt):
    if style_label == "Roleplay":
        return base_prompt
    if style_label == "Challenge":
        return base_prompt + "\nMODE: Before answering, list 3 potential pitfalls or counterarguments, then provide the answer."
    if style_label == "Iterative":
        return base_prompt + "\nMODE: Ask exactly 3 clarification questions first, then produce the final answer."
    if style_label == "Brevity":
        return base_prompt + "\nLENGTH: Keep under 150 words unless unavoidable."
    if style_label == "Expanded":
        return base_prompt + "\nEXPAND: Include examples, alternatives, and a short summary at the end."
    return base_prompt

def platform_finalize(platform_label, prompt_text):
    if platform_label == "MidJourney":
        return (
            "MidJourney prompt:\n"
            f"{prompt_text}\n"
            "FORMAT: subject, setting, composition, mood, lighting, lens, color palette, style tags\n"
            "EXTRAS: --ar 16:9 --q 2 --v 6 --stylize 250\n"
        )
    return "System/Instruction:\n" + prompt_text

def main():
    print("=== Prompt Refiner CLI (Clean Output) ===")
    print("No API calls. Works offline.\n")

    user_input = input("Enter your vague idea/topic: ").strip()
    if not user_input:
        print("No input provided. Exiting.")
        return

    platform_label, platform_hint = numbered_menu("Choose AI Platform", PLATFORMS)
    purpose_label, purpose_instructions = numbered_menu("Choose Purpose", PURPOSES)
    style_label, style_instructions = numbered_menu("Choose Style Mode", STYLES)

    role_hint = None
    if style_label == "Roleplay":
        print("\nPick a role (or press Enter to skip and use a default):")
        for i, rh in enumerate(ROLE_HINTS, 1):
            print(f"[{i}] {rh}")
        picked = input("Select a number or Enter: ").strip()
        if picked.isdigit() and 1 <= int(picked) <= len(ROLE_HINTS):
            role_hint = ROLE_HINTS[int(picked) - 1]
        else:
            role_hint = "Act as a seasoned domain expert who communicates clearly to the chosen audience."

    collect_answers(purpose_label)

    core = compose_core(
        user_input=user_input,
        platform_hint=platform_hint,
        purpose_instructions=purpose_instructions,
        style_instructions=style_instructions,
        role_hint=role_hint
    )
    styled = apply_style_mode(style_label, core)
    final_prompt = platform_finalize(platform_label, styled)

    print("\n" + final_prompt)

if __name__ == "__main__":
    main()
