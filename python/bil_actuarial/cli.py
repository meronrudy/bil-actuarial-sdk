from __future__ import annotations

import argparse
from pathlib import Path

from .applications import (
    build_application_run_artifacts,
    load_application_runs,
    reproduce_application_runs,
)
from .docs import build_docs, generate_figures, validate_docs
from .errors import BilActuarialError
from .evidence import build_bundle, build_invariant_vector
from .holonomy import load_weights, score_bundle
from .hygiene import validate_repo_hygiene
from .proof_registry import build_proof_object, read_json, repo_root, validate_registry, write_json
from .reconstructability import build_reconstructability_artifacts
from .reports import REPORT_PROFILES, load_report_policy, report_to_markdown, score_to_report
from .schemas import validate_json_file, validate_payload, validate_payload_against_path
from .sdk_manifest import build_sdk_manifest_artifacts
from .simulation import load_simulation_config, run_simulation, simulation_to_markdown


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def command_bundle(args: argparse.Namespace) -> int:
    raw = read_json(Path(args.input))
    bundle = build_bundle(raw, Path(args.input))
    if args.schema:
        validate_payload_against_path(bundle, Path(args.schema))
    else:
        validate_payload(bundle, "evidence-bundle")
    write_json(Path(args.out), bundle)
    return 0


def command_invariants(args: argparse.Namespace) -> int:
    bundle = read_json(Path(args.input))
    vector = build_invariant_vector(bundle)
    validate_payload(vector, "invariant-vector")
    write_json(Path(args.out), vector)
    return 0


def command_score(args: argparse.Namespace) -> int:
    bundle = read_json(Path(args.input))
    weights = load_weights(Path(args.weights) if args.weights else None)
    score = score_bundle(bundle, weights)
    write_json(Path(args.out), score)
    return 0


def command_report(args: argparse.Namespace) -> int:
    score = read_json(Path(args.input))
    policy = load_report_policy(Path(args.policy) if args.policy else None)
    report = score_to_report(score, policy)
    validate_payload(report, "actuarial-report")
    output_path = Path(args.out)
    if args.format == "json":
        write_json(output_path, report)
    else:
        write_text(output_path, report_to_markdown(report, profile=args.profile) + "\n")
    return 0


def command_proof_object(args: argparse.Namespace) -> int:
    bundle = read_json(Path(args.input))
    score = read_json(Path(args.result))
    output_path = Path(args.out)
    resolved_output = output_path.resolve()
    try:
        output_ref = resolved_output.relative_to(repo_root()).as_posix()
    except ValueError:
        output_ref = resolved_output.as_posix()
    proof_object = build_proof_object(
        args.claim,
        bundle,
        score,
        output_ref=output_ref,
    )
    validate_payload(proof_object, "proof-object")
    write_json(output_path, proof_object)
    return 0


def command_simulate(args: argparse.Namespace) -> int:
    config_path = Path(args.input)
    result = run_simulation(load_simulation_config(config_path), config_path)
    validate_payload(result, "simulation-result")
    output_path = Path(args.out)
    if args.format == "json":
        write_json(output_path, result)
    else:
        write_text(output_path, simulation_to_markdown(result) + "\n")
    return 0


def command_validate_registry(_: argparse.Namespace) -> int:
    errors = validate_registry()
    if errors:
        raise SystemExit("\n".join(errors))
    print("proof object registry validated")
    return 0


def command_validate_docs(_: argparse.Namespace) -> int:
    errors = validate_docs()
    if errors:
        raise SystemExit("\n".join(errors))
    print("documentation skeleton validated")
    return 0


def command_build_docs(_: argparse.Namespace) -> int:
    build_docs()
    print("documentation site built")
    return 0


def command_validate_schemas(_: argparse.Namespace) -> int:
    root = repo_root()
    validate_json_file(root / "examples" / "ai-credit-decision" / "bundle.json", "evidence-bundle")
    validate_json_file(
        root / "proof_objects" / "P002-transported-decision" / "output" / "invariant_vector.json",
        "invariant-vector",
    )
    validate_json_file(
        root / "proof_objects" / "P003-institutional-holonomy" / "output" / "run-0001.json",
        "proof-object",
    )
    validate_json_file(
        root / "proof_objects" / "P004-evidence-failure-loss" / "output" / "actuarial_report.json",
        "actuarial-report",
    )
    validate_json_file(
        root / "proof_objects" / "P005-tvar-ordering" / "output" / "simulation_result.json",
        "simulation-result",
    )
    validate_json_file(
        root
        / "proof_objects"
        / "P006-sdk-reconstructability"
        / "output"
        / "reconstructability_check.json",
        "reconstructability-check",
    )
    validate_json_file(
        root
        / "proof_objects"
        / "P007-deterministic-evidence-infrastructure"
        / "output"
        / "sdk_manifest.json",
        "sdk-manifest",
    )
    for spec in load_application_runs(root).values():
        validate_json_file(root / spec["bundle_ref"], "evidence-bundle")
        validate_json_file(root / spec["report_ref"], "actuarial-report")
        validate_json_file(root / spec["proof_ref"], "proof-object")
    print("schemas validated")
    return 0


def command_validate_examples(_: argparse.Namespace) -> int:
    root = repo_root()
    raw = read_json(root / "examples" / "ai-credit-decision" / "raw.json")
    bundle = build_bundle(raw, root / "examples" / "ai-credit-decision" / "raw.json")
    expected_bundle = read_json(root / "examples" / "ai-credit-decision" / "bundle.json")
    if bundle != expected_bundle:
        raise SystemExit("bundle example drifted from canonical raw input")

    vector = build_invariant_vector(bundle)
    expected_vector = read_json(
        root / "proof_objects" / "P002-transported-decision" / "output" / "invariant_vector.json"
    )
    if vector != expected_vector:
        raise SystemExit("invariant vector example drifted from canonical output")

    score = score_bundle(bundle, load_weights(root / "configs" / "weights" / "default.yml"))
    expected_score = read_json(
        root / "proof_objects" / "P003-institutional-holonomy" / "output" / "sample_result.json"
    )
    if score != expected_score:
        raise SystemExit("score example drifted from canonical output")

    proof = build_proof_object(
        "P003",
        bundle,
        score,
        output_ref=(
            root / "proof_objects" / "P003-institutional-holonomy" / "output" / "run-0001.json"
        )
        .relative_to(root)
        .as_posix(),
        root=root,
    )
    expected_proof = read_json(
        root / "proof_objects" / "P003-institutional-holonomy" / "output" / "run-0001.json"
    )
    if proof != expected_proof:
        raise SystemExit("proof object example drifted from canonical output")

    report = score_to_report(score, load_report_policy(root / "configs" / "risk" / "default.yml"))
    expected_report = read_json(
        root / "proof_objects" / "P004-evidence-failure-loss" / "output" / "actuarial_report.json"
    )
    if report != expected_report:
        raise SystemExit("report example drifted from canonical output")

    simulation = run_simulation(
        load_simulation_config(root / "configs" / "simulation" / "tvar.yml"),
        root / "configs" / "simulation" / "tvar.yml",
    )
    expected_simulation = read_json(
        root / "proof_objects" / "P005-tvar-ordering" / "output" / "simulation_result.json"
    )
    if simulation != expected_simulation:
        raise SystemExit("simulation example drifted from canonical output")

    for name, spec in load_application_runs(root).items():
        artifacts = build_application_run_artifacts(name, root=root)
        expected_bundle = read_json(root / spec["bundle_ref"])
        if artifacts["bundle"] != expected_bundle:
            raise SystemExit(f"{name} bundle drifted from canonical raw input")

        expected_score = read_json(root / spec["score_ref"])
        if artifacts["score"] != expected_score:
            raise SystemExit(f"{name} score drifted from canonical output")

        expected_report = read_json(root / spec["report_ref"])
        if artifacts["report"] != expected_report:
            raise SystemExit(f"{name} report drifted from canonical output")

        expected_proof = read_json(root / spec["proof_ref"])
        if artifacts["proof"] != expected_proof:
            raise SystemExit(f"{name} proof object drifted from canonical output")

        expected_markdown = (root / spec["report_md_ref"]).read_text(encoding="utf-8")
        if artifacts["report_markdown"] + "\n" != expected_markdown:
            raise SystemExit(f"{name} markdown report drifted from canonical output")

    reconstructability = build_reconstructability_artifacts(root=root)
    expected_check = read_json(
        root
        / "proof_objects"
        / "P006-sdk-reconstructability"
        / "output"
        / "reconstructability_check.json"
    )
    if reconstructability["check"] != expected_check:
        raise SystemExit("P006 reconstructability check drifted from canonical output")

    expected_markdown = (
        root / "proof_objects" / "P006-sdk-reconstructability" / "output" / "sample_report.md"
    ).read_text(encoding="utf-8")
    if reconstructability["markdown"] + "\n" != expected_markdown:
        raise SystemExit("P006 reconstructability report drifted from canonical output")

    sdk_manifest = build_sdk_manifest_artifacts(root=root)
    expected_manifest = read_json(
        root
        / "proof_objects"
        / "P007-deterministic-evidence-infrastructure"
        / "output"
        / "sdk_manifest.json"
    )
    if sdk_manifest["manifest"] != expected_manifest:
        raise SystemExit("P007 sdk manifest drifted from canonical output")

    expected_markdown = (
        root
        / "proof_objects"
        / "P007-deterministic-evidence-infrastructure"
        / "output"
        / "sample_report.md"
    ).read_text(encoding="utf-8")
    if sdk_manifest["markdown"] + "\n" != expected_markdown:
        raise SystemExit("P007 sdk manifest report drifted from canonical output")

    print("examples validated")
    return 0


def command_check_hygiene(_: argparse.Namespace) -> int:
    validate_repo_hygiene()
    print("repo hygiene validated")
    return 0


def command_reproduce(args: argparse.Namespace) -> int:
    claim = args.claim.upper()
    root = repo_root()
    raw_path = root / "examples" / "ai-credit-decision" / "raw.json"
    bundle_path = root / "examples" / "ai-credit-decision" / "bundle.json"
    weight_path = root / "configs" / "weights" / "default.yml"
    policy_path = root / "configs" / "risk" / "default.yml"

    if claim == "P002":
        bundle = build_bundle(read_json(raw_path), raw_path)
        write_json(bundle_path, bundle)
        vector_path = (
            root
            / "proof_objects"
            / "P002-transported-decision"
            / "output"
            / "invariant_vector.json"
        )
        write_json(vector_path, build_invariant_vector(bundle))
        print(f"reproduced {claim}")
        return 0

    if claim == "P003":
        bundle = read_json(bundle_path)
        score = score_bundle(bundle, load_weights(weight_path))
        score_path = (
            root / "proof_objects" / "P003-institutional-holonomy" / "output" / "sample_result.json"
        )
        proof_path = (
            root / "proof_objects" / "P003-institutional-holonomy" / "output" / "run-0001.json"
        )
        report_path = (
            root / "proof_objects" / "P003-institutional-holonomy" / "output" / "sample_report.md"
        )
        write_json(score_path, score)
        write_json(
            proof_path,
            build_proof_object(
                claim, bundle, score, output_ref=proof_path.relative_to(root).as_posix()
            ),
        )
        report = score_to_report(score, load_report_policy(policy_path))
        write_text(report_path, report_to_markdown(report) + "\n")
        print(f"reproduced {claim}")
        return 0

    if claim == "P004":
        bundle = read_json(bundle_path)
        score = score_bundle(bundle, load_weights(weight_path))
        report = score_to_report(score, load_report_policy(policy_path))
        report_json = (
            root
            / "proof_objects"
            / "P004-evidence-failure-loss"
            / "output"
            / "actuarial_report.json"
        )
        report_md = (
            root / "proof_objects" / "P004-evidence-failure-loss" / "output" / "sample_report.md"
        )
        write_json(report_json, report)
        write_text(report_md, report_to_markdown(report) + "\n")
        print(f"reproduced {claim}")
        return 0

    if claim == "P005":
        simulation = run_simulation(
            load_simulation_config(root / "configs" / "simulation" / "tvar.yml"),
            root / "configs" / "simulation" / "tvar.yml",
        )
        simulation_json = (
            root / "proof_objects" / "P005-tvar-ordering" / "output" / "simulation_result.json"
        )
        simulation_md = (
            root / "proof_objects" / "P005-tvar-ordering" / "output" / "simulation_report.md"
        )
        write_json(simulation_json, simulation)
        write_text(simulation_md, simulation_to_markdown(simulation) + "\n")
        print(f"reproduced {claim}")
        return 0

    if claim == "P006":
        artifacts = build_reconstructability_artifacts(root=root, refresh_application=True)
        output_dir = root / "proof_objects" / "P006-sdk-reconstructability" / "output"
        write_json(output_dir / "reconstructability_check.json", artifacts["check"])
        write_text(output_dir / "sample_report.md", artifacts["markdown"] + "\n")
        print(f"reproduced {claim}")
        return 0

    if claim == "P007":
        artifacts = build_sdk_manifest_artifacts(root=root)
        output_dir = (
            root / "proof_objects" / "P007-deterministic-evidence-infrastructure" / "output"
        )
        write_json(output_dir / "sdk_manifest.json", artifacts["manifest"])
        write_text(output_dir / "sample_report.md", artifacts["markdown"] + "\n")
        print(f"reproduced {claim}")
        return 0

    if claim == "P008":
        reproduce_application_runs(
            root=root,
            weights_path=weight_path,
            policy_path=policy_path,
        )
        print(f"reproduced {claim}")
        return 0

    raise SystemExit(f"{claim} is not wired for automated reproduction yet")


def command_figures(_: argparse.Namespace) -> int:
    written = generate_figures()
    print("\n".join(str(path) for path in written))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="bil-actuarial")
    subparsers = parser.add_subparsers(dest="command", required=True)

    bundle = subparsers.add_parser("bundle")
    bundle.add_argument("input")
    bundle.add_argument("--schema")
    bundle.add_argument("--out", required=True)
    bundle.set_defaults(func=command_bundle)

    invariants = subparsers.add_parser("invariants")
    invariants.add_argument("input")
    invariants.add_argument("--out", required=True)
    invariants.set_defaults(func=command_invariants)

    score = subparsers.add_parser("score")
    score.add_argument("input")
    score.add_argument("--weights")
    score.add_argument("--out", required=True)
    score.set_defaults(func=command_score)

    report = subparsers.add_parser("report")
    report.add_argument("input")
    report.add_argument("--format", choices=["json", "markdown"], default="markdown")
    report.add_argument("--policy")
    report.add_argument("--profile", choices=REPORT_PROFILES)
    report.add_argument("--out", required=True)
    report.set_defaults(func=command_report)

    proof_object = subparsers.add_parser("proof-object")
    proof_object.add_argument("--claim", required=True)
    proof_object.add_argument("--input", required=True)
    proof_object.add_argument("--result", required=True)
    proof_object.add_argument("--out", required=True)
    proof_object.set_defaults(func=command_proof_object)

    simulate = subparsers.add_parser("simulate")
    simulate.add_argument("input")
    simulate.add_argument("--format", choices=["json", "markdown"], default="json")
    simulate.add_argument("--out", required=True)
    simulate.set_defaults(func=command_simulate)

    validate_registry_parser = subparsers.add_parser("validate-registry")
    validate_registry_parser.set_defaults(func=command_validate_registry)

    validate_docs_parser = subparsers.add_parser("validate-docs")
    validate_docs_parser.set_defaults(func=command_validate_docs)

    build_docs_parser = subparsers.add_parser("build-docs")
    build_docs_parser.set_defaults(func=command_build_docs)

    validate_schemas_parser = subparsers.add_parser("validate-schemas")
    validate_schemas_parser.set_defaults(func=command_validate_schemas)

    validate_examples_parser = subparsers.add_parser("validate-examples")
    validate_examples_parser.set_defaults(func=command_validate_examples)

    check_hygiene_parser = subparsers.add_parser("check-hygiene")
    check_hygiene_parser.set_defaults(func=command_check_hygiene)

    reproduce = subparsers.add_parser("reproduce")
    reproduce.add_argument("claim")
    reproduce.set_defaults(func=command_reproduce)

    figures = subparsers.add_parser("figures")
    figures.set_defaults(func=command_figures)

    return parser


def main() -> None:
    parser = build_parser()
    try:
        args = parser.parse_args()
        raise SystemExit(args.func(args))
    except BilActuarialError as exc:
        raise SystemExit(str(exc)) from exc


if __name__ == "__main__":
    main()
