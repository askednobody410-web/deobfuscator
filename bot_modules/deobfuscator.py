import asyncio
import sys
from pathlib import Path

from .config import get_timeout


# main/modules/deobfuscator.py
# Repository layout expected:
#
# main/
#   startbot.py
#   pol.py
#   modules/
#
# If you put the Prometheus-Deobfuscator repository somewhere else,
# change this path.

BASE_DIR = Path(__file__).resolve().parent.parent
POL_FILE = BASE_DIR / "pol.py"


async def deobfuscate(input_file: Path) -> Path:
    if not POL_FILE.exists():
        raise FileNotFoundError(
            f"Could not find pol.py at: {POL_FILE}"
        )

    output_file = input_file.with_name(
        f"{input_file.stem}_deobf.lua"
    )

    process = await asyncio.create_subprocess_exec(
        sys.executable,
        str(POL_FILE),
        str(input_file),
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        cwd=str(BASE_DIR),
    )

    try:
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=get_timeout(),
        )
    except asyncio.TimeoutError:
        process.kill()
        await process.communicate()

        raise TimeoutError(
            f"Deobfuscation exceeded the {get_timeout()} second timeout."
        )

    if process.returncode != 0:
        error = stderr.decode(errors="replace").strip()

        if not error:
            error = stdout.decode(errors="replace").strip()

        raise RuntimeError(
            f"Deobfuscator exited with code {process.returncode}.\n"
            f"{error[-3000:]}"
        )

    if not output_file.exists():
        raise RuntimeError(
            "The deobfuscator completed but did not create an output file."
        )

    return output_file