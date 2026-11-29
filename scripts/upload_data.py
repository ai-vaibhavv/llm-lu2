"""Upload a local data file to molab in sha256-checked chunks (data only, never code).

Usage: python scripts/upload_data.py LOCAL_FILE REMOTE_PATH SANDBOX_URL TOKEN_FILE
"""

import base64
import hashlib
import os
import subprocess
import sys

CHUNK_BYTES = 90_000
RETRIES = 5
EXECUTE = os.path.expanduser("~/.claude/skills/marimo-pair/scripts/execute-code.sh")


def run_remote(url: str, token: str, code: str) -> str:
    """Run Python in the notebook kernel and return its stdout.

    Args:
        url: sandbox URL.
        token: marimo server token.
        code: Python source to execute.

    Returns:
        The call's stdout.
    """
    environment = {**os.environ, "MARIMO_TOKEN": token}
    result = subprocess.run(
        ["bash", EXECUTE, "--url", url, "-c", code],
        capture_output=True,
        text=True,
        env=environment,
    )
    return result.stdout


def remote_size(output: str) -> int | None:
    """Read the size an append call printed.

    Args:
        output: stdout of the append call.

    Returns:
        The remote file size, or None if the call failed.
    """
    lines = [line for line in output.splitlines() if line.startswith("SIZE ")]
    return int(lines[0].split()[1]) if lines else None


def append_code(remote_path: str, chunk: bytes) -> str:
    """Build the remote code that appends one chunk and prints the new size.

    Args:
        remote_path: destination path on molab.
        chunk: raw bytes to append.

    Returns:
        Python source for the kernel.
    """
    encoded = base64.b64encode(chunk).decode()
    return (
        "import base64, os\n"
        f"with open({remote_path!r}, 'ab') as target:\n"
        f"    target.write(base64.b64decode({encoded!r}))\n"
        f"print('SIZE', os.path.getsize({remote_path!r}))\n"
    )


def upload_chunks(local_file: str, remote_path: str, url: str, token: str) -> None:
    """Send the file chunk by chunk, retrying a chunk whose landing size is wrong.

    Args:
        local_file: path of the file to send.
        remote_path: destination path on molab.
        url: sandbox URL.
        token: marimo server token.
    """
    size = os.path.getsize(local_file)
    with open(local_file, "rb") as source:
        index = 0
        while chunk := source.read(CHUNK_BYTES):
            expected = min(size, (index + 1) * CHUNK_BYTES)
            for _ in range(RETRIES):
                if remote_size(run_remote(url, token, append_code(remote_path, chunk))) == expected:
                    break
                truncate = f"open({remote_path!r}, 'r+b').truncate({index * CHUNK_BYTES})"
                run_remote(url, token, truncate)
            else:
                raise SystemExit(f"chunk {index} failed {RETRIES} times")
            index += 1


def main() -> None:
    """Create the remote file, upload it, and compare sha256 on both ends."""
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    local_file, remote_path, url, token_file = sys.argv[1:]
    with open(token_file) as handle:
        token = handle.read().strip()
    create = (
        f"import os; os.makedirs(os.path.dirname({remote_path!r}), exist_ok=True); "
        f"open({remote_path!r}, 'wb').close()"
    )
    run_remote(url, token, create)
    upload_chunks(local_file, remote_path, url, token)
    digest = (
        "import hashlib\n"
        f"print('SHA', hashlib.sha256(open({remote_path!r}, 'rb').read()).hexdigest())"
    )
    remote_sha = run_remote(url, token, digest).split("SHA ")[-1].strip()
    with open(local_file, "rb") as handle:
        local_sha = hashlib.sha256(handle.read()).hexdigest()
    if remote_sha != local_sha:
        raise SystemExit(f"sha256 mismatch: local {local_sha}, remote {remote_sha}")
    print(f"uploaded {local_file} -> {remote_path} (sha256 {local_sha})")


if __name__ == "__main__":
    main()
