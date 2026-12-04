"""Step 10 guard: the old push-to-talk mic (/ws/voice) is unchanged since a base commit.

    python -m scripts.check_ws_voice_unchanged [--base <commit>]     (default: 9b01f73, the commit before step 10)

Compares the base commit with the working tree (committed, staged and unstaged changes alike) for every file of the
/ws/voice path, and also fails on new untracked files under backend/voice/. MicButton.tsx is shared by both mics
and is not covered: review its diff by hand. Exit 0 = unchanged, 1 = changed (the files are listed).
"""
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
DEFAULT_BASE = "9b01f73"
PATHS = [
    "backend/voice",                          # /ws/voice: socket, protocol, pipeline, STT, TTS, agent, tools
    "backend/main.py",                        # mounts /ws/voice (mount_voice)
    "frontend/src/voice/voiceSocket.ts",      # the page's /ws/voice client
    "frontend/src/voice/useVoiceRecorder.ts",  # the mic capture
    "frontend/src/voice/replyPlayer.ts",      # the spoken reply
    "frontend/public/pcm-worklet.js",         # 16 kHz PCM frames
]


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True)


def main() -> int:
    base = sys.argv[sys.argv.index("--base") + 1] if "--base" in sys.argv else DEFAULT_BASE
    if git("rev-parse", "--verify", f"{base}^{{commit}}").returncode != 0:
        print(f"FAIL base commit {base} not found")
        return 1
    changed = git("diff", "--name-only", base, "--", *PATHS).stdout.split()
    new = git("ls-files", "--others", "--exclude-standard", "--", *PATHS).stdout.split()
    for name in changed:
        print(f"CHANGED {name}")
    for name in new:
        print(f"NEW     {name}")
    if changed or new:
        print(f"FAIL the /ws/voice path changed since {base}")
        return 1
    print(f"OK   the /ws/voice path is unchanged since {base} ({len(PATHS)} paths)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
