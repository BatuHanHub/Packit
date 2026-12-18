__version__ = "4.2"

import os
import shutil
import argparse
import subprocess
from core.detection import check_platform_compatibility
from core.execute import start_execution
from core.jsonutility import load_json, generate_json
from core.printutility import print_error

if (__name__ == "__main__"):
    #region Arguments
    parser = argparse.ArgumentParser(description="Packit - Cross-platform package management automation tool")
    parser.add_argument(
        '-f',
        '--file',
        type=str,
        help='JSON file path for installation'
    )
    parser.add_argument(
        '-t',
        '--test', 
        action='store_true',
        help='Show commands without executing them'
    )
    parser.add_argument(
        '-g',
        '--generate',
        nargs='?',
        const='template.json',
        metavar='FILE',
        help='Generate a JSON file (default: template.json)'
    )
    parser.add_argument(
        '-b',
        '--os-base',
        type=str,
        choices=['nt', 'posix'],
        default='unknown',
        help='Operating system base for JSON generation (nt: Windows; posix: Linux, MacOS, BSD...)'
    )
    parser.add_argument(
        '-l',
        '--log',
        type=str,
        choices=['on', 'off'],
        default= True,
        help='Generate log file'
    )
    parser.add_argument(
        '-c',
        '--clear-cache',
        action='store_true',
        help='Clear log files'
    )

    args = parser.parse_args()
    #endregion

    # executing
    if args.file:
        data = load_json(args.file)
        if data:
            is_compatible = check_platform_compatibility(data, args.test)

            if not is_compatible and not args.test:
                print_error("Execution stopped due to operating system mismatch. Use -t / --test to preview commands anyway.")

            else:                    
                try:
                    start_execution(data, log=args.log, test=args.test)

                except KeyboardInterrupt as k:
                    print("Cya!")

                except subprocess.CalledProcessError as e:
                    print_error(f"Command failed (exit {e.returncode}): {e.cmd}")

    # generate json
    elif args.generate is not None:
        generate_json(args.os_base, args.generate)

    elif args.clear_cache:
        if os.path.isdir("logs"):
            shutil.rmtree("logs")

    # nothing
    else:
        parser.print_help()
