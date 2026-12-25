#!/usr/bin/env python
from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import time


FOLDERS = {
    "DP-1": Path.home() / "Pictures/Wallpapers/portrait",
    "DP-3": Path.home() / "Pictures/Wallpapers/center",
    "DP-2": Path.home() / "Pictures/Wallpapers/gaming",
}
EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".svg", ".gif"}
SUBFOLDER_STATE = (
    Path(os.environ.get("XDG_STATE_HOME", Path.home() / ".local/state"))
    / "hypr/wallpaper-subfolders"
)
REJECTED_IMAGES = {}


def report_error(detail):
    print(f"Wallpaper action failed: {detail}", file=sys.stderr, flush=True)
    try:
        subprocess.run(
            ["notify-send", "-u", "critical", "Wallpaper action failed", str(detail)],
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Could not send wallpaper notification: {error}",
              file=sys.stderr, flush=True)


def use_subfolders():
    if not SUBFOLDER_STATE.exists():
        return False
    return SUBFOLDER_STATE.read_text().strip() != "top-level"


def toggle_subfolders():
    SUBFOLDER_STATE.parent.mkdir(parents=True, exist_ok=True)
    with SUBFOLDER_STATE.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        enabled = not use_subfolders()
        temporary = SUBFOLDER_STATE.with_suffix(".tmp")
        temporary.write_text("recursive\n" if enabled else "top-level\n")
        temporary.replace(SUBFOLDER_STATE)
    print(
        f"{time.strftime('%Y-%m-%d %H:%M:%S')} subfolders: "
        f"{'enabled' if enabled else 'disabled'}",
        file=sys.stderr, flush=True,
    )
    command(
        "notify-send", "Wallpaper subfolders",
        "Enabled" if enabled else "Disabled (top-level images only)",
    )
    cycle(all_monitors=True, recursive=enabled)


def command(*args):
    timeout = (
        60 if args[:2] == ("awww", "img") and Path(args[-1]).suffix.lower() == ".gif"
        else 10
    )
    try:
        result = subprocess.run(
            args, capture_output=True, text=True, timeout=timeout, check=True
        )
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or str(error)).strip()
        raise RuntimeError(detail) from error
    if result.stdout.strip().lower().startswith(("error", "failed")):
        raise RuntimeError(result.stdout.strip())
    return result.stdout


def current_wallpapers():
    active = {}
    for line in command("awww", "query").splitlines():
        _, separator, path = line.partition("currently displaying: image: ")
        if separator:
            for name in FOLDERS:
                if f"{name}: " in line:
                    active[name] = path
    return active


def open_current():
    monitors = json.loads(command("hyprctl", "-j", "monitors"))
    focused = next((m["name"] for m in monitors if m["focused"]), None)
    image = current_wallpapers().get(focused)
    if not image:
        raise RuntimeError(f"No active wallpaper found for {focused}")
    if not Path(image).is_file():
        raise RuntimeError(f"Wallpaper file not found: {image}")
    subprocess.run(["xdg-open", image], check=True)


def configure_folders(monitors):
    path = Path.home() / ".config/hypr/wallpaper-monitors.json"
    try:
        mapping = json.loads(path.read_text())
    except FileNotFoundError:
        mapping = {}
    if not isinstance(mapping, dict):
        raise ValueError("wallpaper-monitors.json must map output names to folder roles")
    if not mapping:
        if not monitors:
            return
        for monitor in sorted(monitors, key=lambda m: not m.get("focused", False)):
            if monitor.get("transform") in (1, 3, 5, 7):
                role = "portrait"
            elif "gaming" not in mapping.values():
                role = "gaming"
            else:
                role = "center"
            mapping[monitor["name"]] = role
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(mapping, indent=2) + "\n")
        temporary.replace(path)
    if any(role not in {"portrait", "center", "gaming"} for role in mapping.values()):
        raise ValueError("Wallpaper roles must be portrait, center, or gaming")
    FOLDERS.clear()
    FOLDERS.update({
        name: Path.home() / "Pictures/Wallpapers" / role
        for name, role in mapping.items()
    })


def cycle(all_monitors=False, recursive=None):
    monitors = json.loads(command("hyprctl", "-j", "monitors"))
    configure_folders(monitors)
    selected = [
        monitor for monitor in monitors
        if monitor["name"] in FOLDERS and (all_monitors or monitor["focused"])
    ]
    if recursive is None:
        recursive = use_subfolders()
    requested_at = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time()))
    with ThreadPoolExecutor(max_workers=max(1, len(selected))) as executor:
        futures = []
        for monitor in selected:
            print(
                f"{requested_at} {monitor['name']}: "
                f"{'automatic/all-monitor' if all_monitors else 'manual skip'} requested",
                file=sys.stderr, flush=True,
            )
            futures.append(executor.submit(cycle_monitor, monitor, recursive))
        for future in futures:
            future.result()


def cycle_monitor(monitor, recursive=None):
    name = monitor["name"]
    state_path = SUBFOLDER_STATE.with_name(f"wallpaper-shuffle-{name}.json")
    state_path.parent.mkdir(parents=True, exist_ok=True)
    with state_path.with_suffix(".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            source = state_path if state_path.exists() else SUBFOLDER_STATE.with_name("wallpaper-shuffle.json")
            state = json.loads(source.read_text())
            if not isinstance(state, dict):
                state = {}
        except (FileNotFoundError, ValueError):
            state = {}
        try:
            cycle_queued(state, all_monitors=True, monitors=[monitor], recursive=recursive)
        finally:
            temporary = state_path.with_suffix(".tmp")
            temporary.write_text(json.dumps(state))
            temporary.replace(state_path)


def shuffle_queue(state, key, images, current):
    pool = {str(p) for p in images}
    entry = state.get(key, {})
    known = set(entry.get("known", []))
    remaining = [p for p in entry.get("remaining", []) if p in pool]
    added = sorted(pool - known)
    random.shuffle(added)
    remaining.extend(added)
    remaining = list(dict.fromkeys(p for p in remaining if p != current))
    if not remaining:
        remaining = sorted(pool)
        random.shuffle(remaining)
        if current in remaining and len(remaining) > 1:
            remaining.remove(current)
            remaining.append(current)
    entry = {"known": sorted(pool), "remaining": remaining}
    state[key] = entry
    return remaining


def cycle_queued(state, all_monitors=False, monitors=None, recursive=None):
    if monitors is None:
        monitors = json.loads(command("hyprctl", "-j", "monitors"))
    active = current_wallpapers()
    if recursive is None:
        recursive = use_subfolders()

    for monitor in monitors:
        name = monitor["name"]
        if not all_monitors and not monitor["focused"]:
            continue
        if name not in FOLDERS:
            if not all_monitors:
                raise RuntimeError(f"No wallpaper folder configured for {name}")
            continue
        folder = FOLDERS[name]
        candidates = (
            folder.rglob("*", recurse_symlinks=True)
            if recursive else folder.glob("*")
        )
        images = sorted({
            p.resolve() for p in candidates
            if p.is_file() and p.suffix.lower() in EXTENSIONS
        })
        if not images:
            raise RuntimeError(f"No supported wallpaper images in {folder}")
        alternatives = [p for p in images if str(p) != active.get(name)]
        if not alternatives and name in active:
            continue
        key = json.dumps([name, str(folder), recursive])
        remaining = shuffle_queue(state, key, images, active.get(name))
        failures = []
        while remaining:
            image = Path(remaining.pop(0))
            try:
                stat = image.stat()
                version = (stat.st_mtime_ns, stat.st_size)
                if REJECTED_IMAGES.get(image) == version:
                    failures.append(f"{image}: previously rejected by decoder")
                    continue
                command(
                    "awww", "img", "--outputs", name,
                    "--transition-type", "random", str(image),
                )
                print(
                    f"{time.strftime('%Y-%m-%d %H:%M:%S')} {name}: wallpaper changed",
                    file=sys.stderr, flush=True,
                )
                break
            except (OSError, RuntimeError, subprocess.SubprocessError) as error:
                detail = str(error)
                if "failed to decode image" in detail.lower():
                    REJECTED_IMAGES[image] = version
                failures.append(f"{image}: {detail}")
                print(f"Skipping wallpaper: {failures[-1]}", file=sys.stderr, flush=True)
                report_error(f"{name}: {image.name}\n{detail}\nTrying another wallpaper when possible.")
                if isinstance(error, subprocess.TimeoutExpired):
                    continue
                if isinstance(error, (RuntimeError, subprocess.SubprocessError)) and "failed to decode image" not in detail.lower():
                    remaining.insert(0, str(image))
                    break
        else:
            print(
                f"Keeping current wallpaper on {name}; no usable replacement: "
                + "; ".join(failures),
                file=sys.stderr, flush=True,
            )


def watch_cycle():
    try:
        cycle(all_monitors=True)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(f"Wallpaper cycle failed; retrying next minute: {error}",
              file=sys.stderr, flush=True)
        report_error(error)


def wait_for_outputs():
    for attempt in range(20):
        try:
            monitors = json.loads(command("hyprctl", "-j", "monitors"))
            configure_folders(monitors)
            expected = {m["name"] for m in monitors if m["name"] in FOLDERS}
            outputs = command("awww", "query")
            if expected and all(f"{name}: " in outputs for name in expected):
                return
            raise RuntimeError("Waiting for wallpaper outputs to initialize")
        except (RuntimeError, ValueError, subprocess.SubprocessError):
            if attempt == 19:
                raise
            time.sleep(0.5)


def wait_for_next_minute():
    now = time.time()
    deadline = (now // 60 + 1) * 60
    while now < deadline:
        time.sleep(deadline - now)
        now = time.time()


def main():
    if sys.argv[1:] == ["--watch"]:
        lock_path = (
            Path(os.environ["XDG_RUNTIME_DIR"]) / "hypr"
            / os.environ["HYPRLAND_INSTANCE_SIGNATURE"] / "wallpaper-cycle.lock"
        )
        with lock_path.open("w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return
            SUBFOLDER_STATE.parent.mkdir(parents=True, exist_ok=True)
            SUBFOLDER_STATE.write_text("top-level\n")
            wait_for_outputs()
            watch_cycle()
            while True:
                wait_for_next_minute()
                watch_cycle()
    elif sys.argv[1:] == ["--open"]:
        open_current()
    elif sys.argv[1:] == ["--toggle-subfolders"]:
        toggle_subfolders()
    elif not sys.argv[1:]:
        cycle()
    else:
        raise ValueError("Usage: wallpaper-cycle.py [--watch|--open|--toggle-subfolders]")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        report_error(error)
        sys.exit(1)
