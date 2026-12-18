import os
import datetime
from core.printutility import *

log_filename = f"logs/{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.log"


def run_step(cmd, label, log='on', test=False):
    if test:
        print_test(cmd)
        return

    print_info(label)
    if log == 'on':
        with open(log_filename, "a") as log_file:
            log_file.write(f"{label}\n")
            log_file.flush()
            run_command_with_logging(cmd, log_file)
    else:
        run_command_with_logging(cmd, None)


def execute_script(scripts_dict, log='on', mode_script=0, test=False):
    key = {0: "pre_script", 1: "mid_script", 2: "post_script"}.get(mode_script, "mid_script")
    for cmd in scripts_dict.get(key, []):
        run_step(cmd, f"Executing script: {key}", log, test)


def execute_update(system_info, log='on', test=False):
    for key, value in system_info.items():
        if isinstance(value, dict) and value.get("update"):
            run_step(value["update"], f"Updating {key}...", log, test)


def execute_install(system_info, package_map, log='on', test=False):
    for key, pkgs in package_map.items():
        if not pkgs or key == "ignore":
            continue

        manager = system_info.get(f"{key}_manager")
        if isinstance(manager, dict) and manager.get("install"):
            cmd = f"{manager['install']} {' '.join(pkgs)}"
            run_step(cmd, f"Installing {key} packages...", log, test)
        elif test:
            print_test(f"No install command defined for '{key}' packages. (skipped)")


def start_execution(data, log='on', test=False):
    if not test:
        print_info("Starting execution...")
        if log == 'on':
            os.makedirs("logs", exist_ok=True)
            with open(log_filename, "a") as f:
                f.write(f"Execution started at {log_filename}\n")

    system_info = data.get("system_info", {})
    packages = data.get("packages", {})
    scripts = data.get("scripts", {})

    execute_script(scripts, log, 0, test)
    execute_update(system_info, log, test)
    execute_script(scripts, log, 1, test)
    execute_install(system_info, packages, log, test)
    execute_script(scripts, log, 2, test)