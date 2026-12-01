"""Declarative, truth-grounded profile configuration for Koooki3."""

from __future__ import annotations

from dataclasses import dataclass

GITHUB_USERNAME = "Koooki3"
DISPLAY_NAME = "Zihao Wang"
HANDLE = "@Koooki3"
LOCATION = "Singapore"
AFFILIATION = "Nanyang Technological University"
TAGLINE = "Signal Processing & ML · Robotics Data · Agent Systems"

CONTACT_LINKS = {
    "research_site": "https://kooki3-research.michaelwangzihao.chatgpt.site/",
    "openreview": "https://openreview.net/profile?id=%7EZihao_Wang91",
    "huggingface": "https://huggingface.co/Koooki3",
    "email": "ZIHAO030@e.ntu.edu.sg",
    "brimdeck_prs": "https://github.com/MoFeng2223/BrimDeck/pulls?q=is%3Apr+author%3AKoooki3+is%3Amerged",
}

EDUCATION = (
    {
        "institution": "Nanyang Technological University (NTU)",
        "degree": "M.Sc. Candidate · Signal Processing & ML",
        "meta": "Singapore",
        "active": True,
    },
    {
        "institution": "Wuhan University (WHU)",
        "degree": "B.Eng. · Electronic Information Engineering",
        "meta": "Bachelor's Degree",
        "active": False,
    },
)

ABOUT_SUMMARY = (
    "Building reproducible tooling, robot data workbenches,",
    "and verifiable workflows for coding agents.",
)

INTERESTS = (
    {
        "icon": "robotics",
        "title": "Robot Learning & Data Systems",
        "detail": "LeRobot pipelines, VLM annotation, VLA context",
    },
    {
        "icon": "agent",
        "title": "Coding Agent Infrastructure",
        "detail": "Risk-aware workflows, skill evals, profile isolation",
    },
    {
        "icon": "signal",
        "title": "Signal Processing & ML",
        "detail": "Deep learning, computer vision, reproducible evals",
    },
    {
        "icon": "native",
        "title": "Native UI & Systems Craft",
        "detail": "Windows 11 WPF telemetry, Android Jetpack Compose",
    },
)


@dataclass(frozen=True)
class ProjectSpec:
    slug: str
    repo: str
    title: str
    subtitle: str
    role_tag: str
    summary_lines: tuple[str, ...]
    stack_tags: tuple[str, ...]
    default_lang: str
    default_license: str
    flagship: bool = False
    pipeline_steps: tuple[str, ...] = ()


FEATURED_OWNED_PROJECTS: tuple[ProjectSpec, ...] = (
    ProjectSpec(
        slug="levi",
        repo="Koooki3/LEVI",
        title="LEVI",
        subtitle="Robot Data Atelier",
        role_tag="Flagship · Robotics",
        summary_lines=(
            "Bilingual local workbench for LeRobot & raw robot captures.",
            "Human-in-the-loop VLM labeling, conversion, and QA review.",
        ),
        stack_tags=("Python", "TypeScript", "FastAPI", "Next.js", "LeRobot"),
        default_lang="Python",
        default_license="Apache-2.0",
        flagship=True,
        pipeline_steps=("Capture", "Convert", "Validate", "Annotate"),
    ),
    ProjectSpec(
        slug="engineering-infra",
        repo="Koooki3/Engineering-Infrastructure",
        title="Engineering-Infrastructure",
        subtitle="Verifiable Agent Delivery",
        role_tag="Agent Tooling",
        summary_lines=(
            "Shared risk-aware workflows, adaptive skills, and",
            "verifiable checks for Codex, Claude & Antigravity.",
        ),
        stack_tags=("Python", "Workflow Kits", "CLI"),
        default_lang="Python",
        default_license="Apache-2.0",
    ),
    ProjectSpec(
        slug="skill-loom",
        repo="Koooki3/skill-loom",
        title="skill-loom",
        subtitle="Agent Skill Evolution",
        role_tag="Evaluation",
        summary_lines=(
            "Reversible workbench for agent skill libraries",
            "with local CLI and fault-injection suites.",
        ),
        stack_tags=("Python", "CLI", "Reproducibility"),
        default_lang="Python",
        default_license="MIT",
    ),
    ProjectSpec(
        slug="agent-profile",
        repo="Koooki3/agent-profile",
        title="agent-profile",
        subtitle="Isolated Agent Profiles",
        role_tag="DevOps / Isolation",
        summary_lines=(
            "Declarative profile manager for Claude Code &",
            "Codex with isolated configs, tokens & Git IDs.",
        ),
        stack_tags=("Python", "TypeScript", "Shell"),
        default_lang="Python",
        default_license="Open Source",
    ),
    ProjectSpec(
        slug="device-insight",
        repo="Koooki3/DeviceInsightPro",
        title="DeviceInsightPro",
        subtitle="Android Hardware Telemetry",
        role_tag="Mobile / Native",
        summary_lines=(
            "Local-only CPU-Z–style Android diagnostics for SoC,",
            "sensors, battery & kernel telemetry in EN/ZH.",
        ),
        stack_tags=("Kotlin", "Jetpack Compose", "Android"),
        default_lang="Kotlin",
        default_license="MIT",
    ),
)

UPSTREAM_SPOTLIGHT = {
    "repo": "MoFeng2223/BrimDeck",
    "owner": "MoFeng2223",
    "title": "BrimDeck",
    "subtitle": "Dynamic Island for Windows 11",
    "role_badge": "Upstream Contributor · Owned by @MoFeng2223",
    "summary": "Windows 11 Dynamic Island for AI coding quotas, media controls & telemetry.",
    "contributions": (
        ("Telemetry & Grid", "CPU core matrix, GPU VRAM & network totals"),
        ("Theming System", "Day / night / dusk modes & theme extensions"),
        ("Motion & A11y", "Unified easing curves, hover & keyboard nav"),
        ("Quota & Startup", "Cached Claude readings & non-blocking init"),
    ),
}

CURATED_TECH_STACK = (
    ("Languages", ("Python", "TypeScript", "C#", "Kotlin", "C++")),
    ("ML & Robotics", ("PyTorch", "LeRobot", "VLA / VLM", "YOLO")),
    ("Agent Systems", ("Codex", "Claude Code", "CLI & Evals")),
    ("App & Web UI", ("FastAPI", "Next.js", "WPF", "Compose")),
)
