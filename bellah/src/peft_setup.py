"""Model set-ups for the start-over design: full fine-tuning, LoRA (with layer bands, module groups and equal-budget
ranks) and AdaLoRA.

LoRA targets are given to peft as an explicit list of module names, built here, rather than as suffixes. That is
the only reliable way to (a) restrict LoRA to a band of layers in every peft version and (b) tell the feed-forward
"output.dense" apart from the attention "attention.output.dense".
"""
import re

import torch

# Module groups inside one transformer block of XLM-R (names relative to encoder.layer.<i>.)
GROUPS = {
    "qv": ["attention.self.query", "attention.self.value"],
    "attn": ["attention.self.query", "attention.self.key", "attention.self.value", "attention.output.dense"],
    "ffn": ["intermediate.dense", "output.dense"],
}
GROUPS["all"] = GROUPS["attn"] + GROUPS["ffn"]
LAYER_RE = re.compile(r"(?:^|\.)encoder\.layer\.(\d+)\.(.+)$")


def parse_layers(spec, n_layers):
    """'all' | '1-8' | '1-8,17-24' | '3,5' (1-based, inclusive) -> sorted 0-based list."""
    if spec == "all":
        return list(range(n_layers))
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a) - 1, int(b or a)))
    if not out or min(out) < 0 or max(out) >= n_layers:
        raise ValueError(f"layers {spec!r} outside 1-{n_layers}")
    return sorted(out)


def target_names(model, group, layers):
    """Full names of the Linear modules in the group, in the chosen layers."""
    names = []
    for name, mod in model.named_modules():
        m = LAYER_RE.search(name)
        if m and isinstance(mod, torch.nn.Linear) and int(m.group(1)) in layers and m.group(2) in GROUPS[group]:
            names.append(name)
    if not names:
        raise ValueError(f"no modules for group {group!r} in layers {layers}")
    return names


def lora_size(model, names):
    """LoRA parameters per unit of rank: sum of (in + out) over the target modules."""
    mods = dict(model.named_modules())
    return sum(mods[n].in_features + mods[n].out_features for n in names)


def n_layers(model):
    return model.config.num_hidden_layers


def resolve_rank(model, args):
    """The rank to use. With --lora_budget_ref GROUP:LAYERS:R, the rank is chosen so the LoRA weights match that
    reference set-up's count as closely as an integer rank allows (equal-budget comparisons)."""
    names = target_names(model, args.lora_targets, parse_layers(args.lora_layers, n_layers(model)))
    size = lora_size(model, names)
    if not args.lora_budget_ref:
        return args.lora_r, names, size * args.lora_r, None
    g, layers, r = args.lora_budget_ref.split(":")
    ref = lora_size(model, target_names(model, g, parse_layers(layers, n_layers(model)))) * int(r)
    rank = max(1, round(ref / size))
    return rank, names, size * rank, ref


def build(model, method, args, total_steps):
    """Wrap a token-classification model for the method. Returns (model, info) where info goes into the run log."""
    if method == "full":
        return model, {}
    from peft import LoraConfig, TaskType, get_peft_model
    rank, names, lora_params, ref = resolve_rank(model, args)
    info = {"lora_r": rank, "lora_targets": args.lora_targets, "lora_layers": args.lora_layers,
            "lora_modules": len(names), "lora_params": lora_params, "lora_budget_ref": args.lora_budget_ref,
            "lora_budget_ref_params": ref}
    if method == "lora":
        cfg = LoraConfig(task_type=TaskType.TOKEN_CLS, r=rank, lora_alpha=2 * rank, lora_dropout=0.1,
                         target_modules=names)
        return get_peft_model(model, cfg), info
    # AdaLoRA: starts at 1.5x the rank and prunes to the LoRA rank, so the final budget matches LoRA's.
    # The budget schedule spans the first budget_epochs epochs (see train.py: no early stop before it ends).
    from peft import AdaLoraConfig
    tinit, tfinal = int(0.1 * total_steps), int(0.2 * total_steps)
    cfg = AdaLoraConfig(task_type=TaskType.TOKEN_CLS, init_r=max(rank + 1, round(1.5 * rank)), target_r=rank,
                        lora_alpha=2 * rank, lora_dropout=0.1, target_modules=names, total_step=total_steps,
                        tinit=tinit, tfinal=tfinal, deltaT=max(1, (total_steps - tinit - tfinal) // 10))
    info.update({"adalora_init_r": cfg.init_r, "adalora_total_step": total_steps, "adalora_tinit": tinit,
                 "adalora_tfinal": tfinal})
    return get_peft_model(model, cfg), info


def adalora_effective_params(model):
    """LoRA weights still active under AdaLoRA: pruned ranks have their singular value (lora_E) set to zero, so the
    active rank of a module is its count of non-zero lora_E entries, and each active rank costs in + out weights."""
    params = dict(model.named_parameters())
    total = 0
    for name, e in params.items():
        if ".lora_E." in name:
            a, b = params[name.replace(".lora_E.", ".lora_A.")], params[name.replace(".lora_E.", ".lora_B.")]
            total += int((e.detach() != 0).sum()) * (a.shape[1] + b.shape[0])
    return total
