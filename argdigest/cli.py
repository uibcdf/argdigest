import argparse
import importlib
import inspect

from .core.health import run_health_check
from .core.registry import Registry
from .diagnostics import configure_diagnostics


def audit_module(module_name: str) -> int:
    """Inspect loaded plans and their named rules without running client code paths."""
    try:
        module = importlib.import_module(module_name)
    except ImportError as e:
        print(f"Error: Could not import module '{module_name}': {e}")
        return 1

    print(f"\nAudit Report for module: {module_name}")
    print("=" * (22 + len(module_name)))

    found = False
    status = 0
    registered = {}
    for name, obj in inspect.getmembers(module):
        if hasattr(obj, "digestion_plan"):
            found = True
            plan = obj.digestion_plan
            print(f"\nFunction: {name}")
            print(f"  Strictness: {plan.strictness}")
            print(f"  Skip Param: {plan.skip_param}")
            print(f"  Profiling:  {plan.profiling}")
            print(f"  Argument Digestion Selection: {plan.argument_digestion}")
            print(f"  Argument Digestion Enabled: {plan.enable_argument_digestion}")
            print(f"  Contract Owner: {plan.contract_owner}")
            print(f"  Declared Contract Caller: {plan.contract_caller}")

            if plan.digesters:
                print(f"  Argument Digesters: {list(plan.digesters.keys())}")

            if plan.pipeline_targets:
                print("  Pipeline Targets:")
                for arg, cfg in plan.pipeline_targets.items():
                    kind = cfg.get("kind")
                    rules = cfg.get("rules") or []
                    print(f"    - {arg}: kind='{kind}', rules={rules}")
                    for rule in rules:
                        if not isinstance(rule, str):
                            continue
                        if kind not in registered:
                            registered[kind] = Registry.get_pipelines(kind)
                        if rule not in registered[kind]:
                            print(
                                f"      Unregistered rule {rule!r} for {name}.{arg} "
                                f"(kind={kind!r})"
                            )
                            status = 1

    if not found:
        print("\nNo functions with @arg_digest found in this module.")
    return status


def main() -> int:
    parser = argparse.ArgumentParser(prog="argdigest", description="ArgDigest CLI Tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Audit command
    audit_parser = subparsers.add_parser(
        "audit", help="Audit validation rules in a module"
    )
    audit_parser.add_argument(
        "module", help="Module or package name to audit (e.g. mylib.api)"
    )

    # Health check command
    subparsers.add_parser("health-check", help="Run ecosystem health checks")

    # Agent command
    agent_parser = subparsers.add_parser(
        "agent", help="AI Agent documentation management"
    )
    agent_subparsers = agent_parser.add_subparsers(
        dest="agent_command", help="Agent sub-commands", required=True
    )

    agent_init = agent_subparsers.add_parser(
        "init", help="Initialize ARG_DIGEST_AGENTS.md"
    )
    agent_init.add_argument(
        "--module",
        required=True,
        help="Module/package name to detect configuration from",
    )

    agent_update = agent_subparsers.add_parser(
        "update", help="Update existing ARG_DIGEST_AGENTS.md"
    )
    agent_update.add_argument(
        "--module",
        required=True,
        help="Module/package name to detect configuration from",
    )

    args = parser.parse_args()
    configure_diagnostics()

    if args.command == "audit":
        return audit_module(args.module)
    elif args.command == "health-check":
        report = run_health_check()
        print("ArgDigest ecosystem health check")
        print("=============================")
        for name, info in report.items():
            mark = "PASS" if info.get("ok") else "FAIL"
            print(f"- {name}: {mark} ({info.get('detail', '')})")
        return 0 if all(info.get("ok") for info in report.values()) else 1
    elif args.command == "agent":
        from .core.agent_docs import generate_agent_docs

        try:
            path = generate_agent_docs(args.module)
            action = "Initialized" if args.agent_command == "init" else "Updated"
            print(f"✅ {action} agent instructions at: {path}")
        except Exception as e:
            print(f"❌ Error: {e}")
            return 1
    else:
        parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
