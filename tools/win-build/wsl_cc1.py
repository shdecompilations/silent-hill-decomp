#!/usr/bin/env python3
"""Invoke the Linux gcc-psx cc1/cc272 through WSL so Windows builds get
bit-identical codegen to the real mips-sony-psx / cdk gcc binaries.

The Windows cc1psx.exe in tools/win-build is a different gcc build (SN32)
and schedules instructions differently, which breaks byte-perfect matching.

Usage: wsl_cc1.py <linux-cc-binary> [cc1 args...]
File arguments (input file and the -o output) are translated from Windows
paths to /mnt/<drive>/... for WSL.
"""
import os
import re
import subprocess
import sys


def to_wsl_path(path):
    """Translate an absolute Windows path; relative paths are passed through
    unchanged because the WSL cwd is set to the current directory."""
    if not os.path.isabs(path):
        return path
    m = re.match(r'^([A-Za-z]):[\\/]', path)
    if m:
        rest = path[2:].replace('\\', '/')
        return '/mnt/' + m.group(1).lower() + '/' + rest
    return path


def wsl_cwd():
    cwd = os.getcwd()
    m = re.match(r'^([A-Za-z]):[\\/]', cwd)
    if m:
        return '/mnt/' + m.group(1).lower() + '/' + cwd[2:].replace('\\', '/')
    return cwd


def main():
    if len(sys.argv) < 2:
        sys.stderr.write('usage: wsl_cc1.py <linux-cc-binary> [args]\n')
        return 2
    binary = sys.argv[1]
    args = []
    it = iter(sys.argv[2:])
    for arg in it:
        if arg == '-o':
            args.append(arg)
            try:
                out = next(it)
            except StopIteration:
                sys.stderr.write('wsl_cc1: -o without value\n')
                return 2
            args.append(to_wsl_path(out))
        elif not arg.startswith('-') and (arg.endswith('.i') or arg.endswith('.c') or arg.endswith('.s')):
            args.append(to_wsl_path(arg))
        else:
            args.append(arg)
    cmd = ['wsl.exe', '-d', 'Ubuntu', '--cd', wsl_cwd(), '--exec', to_wsl_path(binary)] + args
    env = dict(os.environ, MSYS_NO_PATHCONV='1')
    r = subprocess.run(cmd, env=env)
    return r.returncode


if __name__ == '__main__':
    sys.exit(main())
