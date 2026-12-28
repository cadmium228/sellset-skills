"""Publish one audited image set. Staging and backups stay on the target volume."""
from __future__ import annotations

import os
import shutil
import tempfile
from pathlib import Path

from common import Fail


def check_outputs(destinations: list[Path], inputs: set[Path]) -> None:
    """Refuse source/asset aliases, including a different spelling, symlink or hard link."""
    protected = {p.resolve() for p in inputs}
    seen = set()
    for target in destinations:
        resolved = target.resolve()
        if resolved in seen:
            raise Fail(f"duplicate output path: {target}")
        seen.add(resolved)
        if target.name.lower().endswith(".src.html") or resolved in protected:
            raise Fail(f"output would overwrite an input: {target}", hint="choose a different stem with -o")
        if target.is_symlink() or (target.exists() and not target.is_file()):
            raise Fail(f"output is not a regular file: {target}")
        if target.exists() and any(p.is_file() and target.samefile(p) for p in protected):
            raise Fail(f"output aliases an input: {target}", hint="choose a different stem with -o")


def publish(files: list[Path], out: Path, failed: bool = False, *, legacy_png: bool = False) -> Path:
    """Return the folder containing this attempt. Never replace a previous export on audit failure."""
    if failed:
        diagnostics = out / "diagnostics"
        diagnostics.mkdir(exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix="failed-", dir=diagnostics))
        for file in files:
            os.replace(file, folder / file.name)
        # Legacy clients look for a diagnostic PNG at the requested path on a first failed build.
        # Exclusive creation keeps an earlier export intact even if another process wrote it meanwhile.
        if legacy_png and not any((out / f.name).exists() for f in files):
            png = next(f.name for f in files if f.suffix == ".png")
            try:
                with (folder / png).open("rb") as src, (out / png).open("xb") as dst:
                    shutil.copyfileobj(src, dst)
            except FileExistsError:
                pass
        return folder

    # Copy old versions before replacing anything. Roll back completed replacements on I/O errors.
    backups = Path(tempfile.mkdtemp(prefix=".previous-", dir=out))
    replaced = []
    recovery_errors = []
    try:
        for file in files:
            target = out / file.name
            if target.exists():
                shutil.copy2(target, backups / file.name)
        for file in files:
            target = out / file.name
            os.replace(file, target)
            replaced.append(target)
    except OSError as exc:
        for target in reversed(replaced):
            old = backups / target.name
            try:
                if old.exists():
                    os.replace(old, target)
                else:
                    target.unlink(missing_ok=True)
            except OSError as restore_error:
                recovery_errors.append(f"{target}: {restore_error}")
        if recovery_errors:
            raise Fail("cannot restore " + ", ".join(recovery_errors), hint=f"recover remaining files from {backups}") from exc
        raise
    finally:
        # Preserve remaining backups if recovery itself failed.
        if not recovery_errors:
            shutil.rmtree(backups, ignore_errors=True)
    return out
