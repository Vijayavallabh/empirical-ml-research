#!/usr/bin/env python3
"""Secret-safe hardware, disk-space, and AI-agent API capability profiler.

Produces a structured resource_profile.json used to adapt NeurIPS/ICLR/ICML
Spotlight/Oral (or explicit Workshop Oral) hypothesis generation and Stage A/B
experiment plans to real compute, storage, and API constraints.

Privacy guarantee:
- Checks ONLY boolean presence (`bool(os.environ.get(var))`) on an explicit
  allowlist of standard public ML/agent provider variable names.
- Never reads `.env` files, never inspects arbitrary environment variables, and
  never prints or writes any secret value, prefix, or length.
"""

import argparse
import ctypes
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

LLM_AGENT_API_VARS = [
    "OPENAI_API_KEY",
    "ANTHROPIC_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "OPENROUTER_API_KEY",
    "TOGETHER_API_KEY",
    "GROQ_API_KEY",
    "DEEPSEEK_API_KEY",
    "MISTRAL_API_KEY",
    "XAI_API_KEY",
]

RESEARCH_TOOL_API_VARS = [
    "HF_TOKEN",
    "HUGGING_FACE_HUB_TOKEN",
    "SEMANTIC_SCHOLAR_API_KEY",
    "WANDB_API_KEY",
    "TAVILY_API_KEY",
    "SERPER_API_KEY",
    "BRAVE_API_KEY",
    "E2B_API_KEY",
]

LOCAL_BINARIES = ["python", "python3", "uv", "git", "ollama", "vllm", "docker", "pdflatex"]


def _detect_ram_gb() -> Optional[float]:
    system = platform.system()
    try:
        if system == "Windows":
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
                return round(stat.ullTotalPhys / (1024 ** 3), 2)
        elif system == "Linux":
            with open("/proc/meminfo", "r", encoding="utf-8") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        kb = int(line.split()[1])
                        return round(kb / (1024 ** 2), 2)
        elif system == "Darwin":
            out = subprocess.check_output(["sysctl", "-n", "hw.memsize"], text=True, timeout=3).strip()
            return round(int(out) / (1024 ** 3), 2)
    except Exception:
        return None
    return None


def _detect_nvidia_gpus() -> Tuple[int, List[Dict[str, Any]]]:
    if not shutil.which("nvidia-smi"):
        return 0, []
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        gpus: List[Dict[str, Any]] = []
        for line in out.splitlines():
            parts = [p.strip() for p in line.split(",")]
            if len(parts) >= 2:
                try:
                    vram_gb = round(float(parts[1]) / 1024.0, 2)
                except ValueError:
                    vram_gb = 0.0
                gpus.append({"name": parts[0], "vram_gb": vram_gb})
        return len(gpus), gpus
    except Exception:
        return 0, []


def _detect_disk(path: Path) -> Dict[str, Any]:
    target = path if path.exists() else Path.cwd()
    usage = shutil.disk_usage(target)
    total_gb = round(usage.total / (1024 ** 3), 2)
    free_gb = round(usage.free / (1024 ** 3), 2)
    return {
        "path": str(target.resolve()),
        "total_gb": total_gb,
        "free_gb": free_gb,
        "safe_budget_gb": round(free_gb * 0.75, 2),
    }


def _classify_tiers(
    gpu_count: int,
    max_vram_gb: float,
    safe_disk_gb: float,
    has_llm_api: bool,
    api_budget_usd: Optional[float],
) -> Tuple[str, str, str]:
    if gpu_count <= 0:
        compute_tier = "T0_CPU_OR_API_ONLY"
    elif gpu_count == 1 and max_vram_gb <= 8.5:
        compute_tier = "T1A_ENTRY_GPU_LE_8GB"
    elif gpu_count == 1 and max_vram_gb <= 24.5:
        compute_tier = "T1B_CONSUMER_GPU_12_24GB"
    elif gpu_count == 1:
        compute_tier = "T2_SINGLE_DATACENTER_GPU"
    elif gpu_count <= 8:
        compute_tier = "T3_MULTI_GPU_NODE"
    else:
        compute_tier = "T4_MULTI_NODE_CLUSTER"

    if safe_disk_gb < 50:
        storage_tier = "S0_TIGHT_LT_50GB"
    elif safe_disk_gb < 250:
        storage_tier = "S1_MODERATE_50_250GB"
    elif safe_disk_gb < 1000:
        storage_tier = "S2_ROOMY_250_1000GB"
    else:
        storage_tier = "S3_LARGE_GE_1TB"

    if not has_llm_api and (api_budget_usd is None or api_budget_usd <= 0):
        api_tier = "A0_NO_PAID_API"
    elif api_budget_usd is None:
        api_tier = "A1_API_KEY_UNSPECIFIED_CAP"
    elif api_budget_usd <= 0:
        api_tier = "A0_NO_PAID_API"
    elif api_budget_usd <= 50:
        api_tier = "A1_LOW_API_BUDGET"
    elif api_budget_usd <= 500:
        api_tier = "A2_MEDIUM_API_BUDGET"
    else:
        api_tier = "A3_HIGH_API_BUDGET"

    return compute_tier, storage_tier, api_tier


def _recommend_archetypes(
    compute_tier: str,
    storage_tier: str,
    api_tier: str,
    has_llm_api: bool,
    local_serving: bool,
) -> Tuple[List[str], List[str], List[str]]:
    recommended: List[str] = []
    blocked: List[str] = []
    hard_constraints: List[str] = []

    if compute_tier == "T0_CPU_OR_API_ONLY":
        if has_llm_api or local_serving:
            recommended.extend([
                "evaluation_expose",
                "consensus_refutation",
                "agentic_systems_principle",
                "scaling_or_structural_law",
            ])
        else:
            recommended.extend([
                "evaluation_expose",
                "consensus_refutation",
                "scaling_or_structural_law",
            ])
        blocked.extend([
            "from_scratch_llm_pretraining",
            "full_parameter_finetuning",
            "white_box_gradient_or_activation_interventions_on_large_models",
        ])
        hard_constraints.append(
            "No local GPU detected (T0): scope methods to black-box API/agent inference, evaluation audits, classical/tabular/small-CPU models, or external GPU overrides."
        )
    elif compute_tier == "T1A_ENTRY_GPU_LE_8GB":
        recommended.extend([
            "evaluation_expose",
            "consensus_refutation",
            "scaling_or_structural_law",
            "minimal_mechanism",
        ])
        if has_llm_api or local_serving:
            recommended.append("agentic_systems_principle")
        blocked.extend([
            "local_llm_inference_gt_3b_unquantized",
            "local_finetuning_gt_1b",
            "multi_billion_from_scratch_pretraining",
        ])
        hard_constraints.append(
            "Entry-level GPU (T1A, <=8GB VRAM): scope local training to small neural/vision/tabular/synthetic models (<=100M-350M) or pair local tooling with API-based agent/evaluation studies."
        )
    elif compute_tier == "T1B_CONSUMER_GPU_12_24GB":
        recommended.extend([
            "consensus_refutation",
            "minimal_mechanism",
            "evaluation_expose",
            "scaling_or_structural_law",
            "cross_paradigm_unification",
        ])
        if has_llm_api or local_serving:
            recommended.append("agentic_systems_principle")
        blocked.extend([
            "multi_billion_from_scratch_pretraining",
            "full_fp32_finetuning_gt_7b",
        ])
        hard_constraints.append(
            "Single consumer GPU (T1B, 12-24GB VRAM): keep trainable models to small/medium scales (<=1B full or <=7B QLoRA/LoRA) and emphasize clean mechanistic/diagnostic leverage over brute-force scale."
        )
    else:
        recommended.extend([
            "minimal_mechanism",
            "consensus_refutation",
            "scaling_or_structural_law",
            "cross_paradigm_unification",
            "evaluation_expose",
        ])
        if has_llm_api or local_serving:
            recommended.append("agentic_systems_principle")

    if storage_tier == "S0_TIGHT_LT_50GB":
        blocked.extend([
            "multi_checkpoint_retention_gt_3b",
            "unsharded_large_dataset_downloads",
        ])
        hard_constraints.append(
            "Tight disk space (S0, <50GB safe budget): stream datasets, save weights-only best checkpoint (rotate/delete intermediates), avoid dumping raw hidden-state tensors to disk."
        )
    elif storage_tier == "S1_MODERATE_50_250GB":
        hard_constraints.append(
            "Moderate disk space (S1, 50-250GB safe budget): cap total weights + dataset cache + multi-seed checkpoints below 75% of free disk and prune discarded-run checkpoints immediately."
        )

    if api_tier == "A0_NO_PAID_API":
        blocked.append("frontier_paid_api_agent_sweeps")
        hard_constraints.append(
            "No paid LLM API key/budget detected (A0): rely on local/open-weights models or explicitly declare remote API keys and dollar cap before designing API-agent experiments."
        )
    elif api_tier == "A1_API_KEY_UNSPECIFIED_CAP":
        hard_constraints.append(
            "LLM API key detected without explicit --api-budget-usd cap: declare a hard dollar ceiling and enable deterministic prompt caching before running agent sweeps."
        )
    elif api_tier == "A1_LOW_API_BUDGET":
        hard_constraints.append(
            "Tight API budget (A1, <=$50): cache all prompt/response pairs deterministically on disk, cap Stage A kill test to <=$5-10, and match total API spend between baseline and treatment."
        )

    # Deduplicate preserving order
    return list(dict.fromkeys(recommended)), list(dict.fromkeys(blocked)), hard_constraints


def build_profile(
    workdir: Path,
    target_track: str = "main_spotlight_oral",
    gpus_override: Optional[int] = None,
    vram_override_gb: Optional[float] = None,
    disk_budget_override_gb: Optional[float] = None,
    gpu_hours_budget: Optional[float] = None,
    api_budget_usd: Optional[float] = None,
    timeline_days: Optional[int] = None,
    available_apis_override: Optional[List[str]] = None,
) -> Dict[str, Any]:
    detected_gpu_count, detected_gpus = _detect_nvidia_gpus()
    if gpus_override is not None:
        gpu_count = max(0, gpus_override)
        max_vram_gb = float(vram_override_gb) if vram_override_gb is not None else (
            max((g["vram_gb"] for g in detected_gpus), default=0.0)
        )
        gpus_info = [
            {"name": "override-gpu", "vram_gb": round(max_vram_gb, 2)} for _ in range(gpu_count)
        ] if gpu_count > 0 else []
        compute_source = "user_override"
    else:
        gpu_count = detected_gpu_count
        gpus_info = detected_gpus
        max_vram_gb = max((g["vram_gb"] for g in detected_gpus), default=0.0)
        compute_source = "local_detected"

    total_vram_gb = round(sum(g["vram_gb"] for g in gpus_info), 2)

    disk_info = _detect_disk(workdir)
    if disk_budget_override_gb is not None:
        safe_disk_gb = round(max(0.0, disk_budget_override_gb), 2)
        disk_info["safe_budget_gb"] = safe_disk_gb
        disk_info["source"] = "user_override"
    else:
        safe_disk_gb = disk_info["safe_budget_gb"]
        disk_info["source"] = "local_detected"

    # Boolean-only presence checks (strictly zero secret values read/printed)
    override_set = {a.strip().upper() for a in (available_apis_override or []) if a.strip()}
    llm_apis = {
        var: (bool(os.environ.get(var)) or var in override_set)
        for var in LLM_AGENT_API_VARS
    }
    research_apis = {
        var: (bool(os.environ.get(var)) or var in override_set)
        for var in RESEARCH_TOOL_API_VARS
    }
    # Preserve any extra explicitly declared API names from --available-apis
    extra_apis = {
        var: True
        for var in sorted(override_set)
        if var not in llm_apis and var not in research_apis
    }

    binaries = {b: bool(shutil.which(b)) for b in LOCAL_BINARIES}
    has_llm_api = any(llm_apis.values())
    local_serving = binaries.get("ollama", False) or binaries.get("vllm", False)

    compute_tier, storage_tier, api_tier = _classify_tiers(
        gpu_count=gpu_count,
        max_vram_gb=max_vram_gb,
        safe_disk_gb=safe_disk_gb,
        has_llm_api=has_llm_api,
        api_budget_usd=api_budget_usd,
    )
    recommended_archetypes, blocked_patterns, hard_constraints = _recommend_archetypes(
        compute_tier=compute_tier,
        storage_tier=storage_tier,
        api_tier=api_tier,
        has_llm_api=has_llm_api,
        local_serving=local_serving,
    )

    if target_track == "workshop_oral":
        track_scope = (
            "Workshop Oral (EXPLICIT WORKSHOP-ONLY TRACK): crisp 4-page provocation, sharp diagnostic finding, "
            "or clean high-leverage pilot with rigorous controls."
        )
    else:
        track_scope = (
            "NeurIPS / ICLR / ICML Main-Track Spotlight or Oral (top ~1-5%): high-significance 1-sentence SAC pitch, "
            "strong compute/cost-matched baselines, Stage A kill test + Stage B multi-regime generalization and failure boundaries."
        )

    return {
        "schema_version": "2.0.0",
        "target_track": target_track,
        "track_scope": track_scope,
        "host": {
            "os": platform.system(),
            "cpu_count": os.cpu_count() or 1,
            "ram_gb": _detect_ram_gb(),
        },
        "compute": {
            "source": compute_source,
            "gpu_count": gpu_count,
            "max_vram_gb": round(max_vram_gb, 2),
            "total_vram_gb": total_vram_gb,
            "gpus": gpus_info,
            "gpu_hours_budget": gpu_hours_budget,
            "compute_tier": compute_tier,
        },
        "storage": {
            **disk_info,
            "storage_tier": storage_tier,
        },
        "apis_and_agents": {
            "llm_apis_present": llm_apis,
            "research_tool_apis_present": research_apis,
            "extra_declared_apis": extra_apis,
            "has_any_llm_api": has_llm_api,
            "api_budget_usd": round(max(0.0, api_budget_usd), 2) if api_budget_usd is not None else (None if has_llm_api else 0.0),
            "api_tier": api_tier,
            "local_serving_available": local_serving,
        },
        "timeline_days": timeline_days,
        "local_binaries": binaries,
        "recommended_archetypes": recommended_archetypes,
        "blocked_patterns": blocked_patterns,
        "hard_constraints": hard_constraints,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Secret-safe compute, disk-space, and AI-agent API profiler for empirical ML research."
    )
    parser.add_argument("--workdir", default=".", help="Directory whose filesystem free space to profile.")
    parser.add_argument(
        "--target-track",
        choices=["main_spotlight_oral", "workshop_oral"],
        default="main_spotlight_oral",
        help="Target publication bar (default: main_spotlight_oral; workshop_oral strictly for workshop submissions).",
    )
    parser.add_argument("--gpus", type=int, default=None, help="Override GPU count (e.g., for remote cluster planning).")
    parser.add_argument("--vram-gb-per-gpu", type=float, default=None, help="Override VRAM GB per GPU (used with --gpus).")
    parser.add_argument("--disk-budget-gb", type=float, default=None, help="Override safe disk space budget in GB.")
    parser.add_argument("--gpu-hours", type=float, default=None, help="Total GPU-hours budget available for the project.")
    parser.add_argument("--api-budget-usd", type=float, default=None, help="Total API dollar cap for LLM/agent experiments (omit if unspecified).")
    parser.add_argument("--timeline-days", type=int, default=None, help="Available calendar days until submission.")
    parser.add_argument(
        "--available-apis",
        default="",
        help="Comma-separated list of API env-var names available in execution environment (e.g., OPENAI_API_KEY,HF_TOKEN).",
    )
    parser.add_argument("--output", default=None, help="Optional path to write resource_profile.json.")
    parser.add_argument("--json", action="store_true", help="Print profile JSON to stdout.")
    args = parser.parse_args()

    extra_list = [x.strip() for x in args.available_apis.split(",") if x.strip()]
    profile = build_profile(
        workdir=Path(args.workdir),
        target_track=args.target_track,
        gpus_override=args.gpus,
        vram_override_gb=args.vram_gb_per_gpu,
        disk_budget_override_gb=args.disk_budget_gb,
        gpu_hours_budget=args.gpu_hours,
        api_budget_usd=args.api_budget_usd,
        timeline_days=args.timeline_days,
        available_apis_override=extra_list,
    )

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(profile, indent=2) + "\n", encoding="utf-8")

    if args.json:
        print(json.dumps(profile, indent=2))
    else:
        c = profile["compute"]
        s = profile["storage"]
        a = profile["apis_and_agents"]
        present_llm = [k for k, v in a["llm_apis_present"].items() if v]
        present_res = [k for k, v in a["research_tool_apis_present"].items() if v] + list(a["extra_declared_apis"].keys())
        print(f"Target Track: {profile['target_track']}")
        print(
            f"Compute: {c['compute_tier']} | GPUs={c['gpu_count']} (max {c['max_vram_gb']} GB VRAM, total {c['total_vram_gb']} GB)"
            + (f" | GPU-hrs budget={c['gpu_hours_budget']}" if c["gpu_hours_budget"] is not None else "")
        )
        print(f"Storage: {s['storage_tier']} | Free={s['free_gb']} GB | Safe Budget (75%)={s['safe_budget_gb']} GB")
        budget_str = f"${a['api_budget_usd']}" if a["api_budget_usd"] is not None else "unspecified (set --api-budget-usd)"
        print(f"APIs/Agents: {a['api_tier']} | Budget={budget_str} | LLM APIs={present_llm or ['none']} | Tool APIs={present_res or ['none']}")
        print(f"Recommended Spotlight/Oral Archetypes: {', '.join(profile['recommended_archetypes'])}")
        if profile["blocked_patterns"]:
            print(f"Blocked Patterns: {', '.join(profile['blocked_patterns'])}")
        if args.output:
            print(f"Saved profile to: {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
