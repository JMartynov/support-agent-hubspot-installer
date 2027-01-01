"""Where the program is installed for tests and the demo, with an emulated HubSpot next to it.

``Here``: this computer (Windows, macOS or Linux), everything in one folder that goes again.
``Ubuntu``: an empty Ubuntu in Docker. Its objects have the prefix ``saf-hs-clean-``.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from abc import ABC, abstractmethod
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
IMAGE = "saf-hs-clean-computer"
TOKEN = "CLAUDE_CODE_OAUTH_TOKEN"  # noqa: S105 - a variable name
MODEL = "claude-sonnet-5-6"
WAIT_SEC = 30
#: Prints the command with which the setup program starts Claude.
GUIDE_COMMAND = """
import json
from saf_setup import guide, workspace
from saf_setup.home import Home
print(json.dumps(guide.claude_command(Home.of("hubspot"), workspace.claude_program() or "claude")))
"""
WORK_COMMAND = GUIDE_COMMAND.replace("guide.claude_command", "workspace.claude_command")


class PlaceError(RuntimeError):
    """What went wrong, for the person at the keyboard."""


@dataclass(frozen=True)
class Done:
    code: int
    text: str


def docker(*command: str, stdin: bytes | None = None, timeout: int = 300) -> str:
    done = subprocess.run(
        ["docker", *command], input=stdin, capture_output=True, timeout=timeout, check=False
    )
    if done.returncode != 0:
        text = (done.stderr or done.stdout).decode("utf-8", "replace")
        raise PlaceError(f"docker {command[0]}: {text[-2000:]}")
    return done.stdout.decode("utf-8", "replace")


def subscription_token() -> str | None:
    """Automatic runs use only the subscription, never a paid key."""
    if token := os.environ.get(TOKEN):
        return token
    if sys.platform == "win32":
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                return str(winreg.QueryValueEx(key, TOKEN)[0]) or None
        except OSError:
            return None
    return None


class Place(ABC):
    """All names are relative to one folder. The program is in "support agent": a space, as in many
    user names. The emulator has the folder "hubspot"."""

    HOME = "support agent"
    OFFICE = f"{HOME}/hubspot"

    @abstractmethod
    def install(self) -> None: ...

    @abstractmethod
    def start_hubspot(self) -> None: ...

    @abstractmethod
    def stop_hubspot(self) -> None: ...

    @abstractmethod
    def run(self, words: str, *typed: str) -> Done:
        """A command of support-agent. ``typed``: a line for each question."""

    @abstractmethod
    def read(self, name: str) -> str: ...

    @abstractmethod
    def write(self, name: str, text: str) -> None: ...

    @abstractmethod
    def delete(self, name: str) -> None:
        """A file or a folder; nothing happens if it does not exist."""

    @abstractmethod
    def copy(self, name: str, new: str) -> None:
        """A folder; ``new`` is replaced."""

    @abstractmethod
    def files(self, name: str) -> list[str]:
        """The names in a folder; none if it does not exist."""

    @abstractmethod
    def path(self, name: str) -> str:
        """As a person at this computer would type it."""

    @abstractmethod
    def remove(self) -> None: ...


class Here(Place):
    def __init__(self, folder: Path, package: Path) -> None:
        self.folder = folder
        self._package = package
        self._hubspot: subprocess.Popen[bytes] | None = None
        self._session = ""

    @property
    def program(self) -> Path:
        name = "support-agent.cmd" if sys.platform == "win32" else "support-agent"
        return self.folder / self.HOME / name

    @property
    def _venv(self) -> Path:
        return self.folder / self.HOME / "app" / "venv"

    @property
    def python(self) -> Path:
        return self._venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")

    def environment(self) -> dict[str, str]:
        """The key goes to a file in the folder, never to this person's own password store."""
        foreign = ("ANTHROPIC_", "CLAUDE", "HUBSPOT_", "SSL_CERT_", "UV_")
        env = {n: v for n, v in os.environ.items() if not n.upper().startswith(foreign)}
        return env | {
            "SUPPORT_AGENT_HOME": str(self.folder / self.HOME),
            "PYTHON_KEYRING_BACKEND": "keyring.backends.fail.Keyring",
            "SUPPORT_AGENT_COMMAND": str(self.program),
            "PYTHONUTF8": "1",
        }

    def install(self) -> None:
        if sys.platform == "win32":
            words = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
            words += [str(self._package / "install.ps1"), "-NoSetup"]
        else:
            words = ["sh", str(self._package / "install.sh"), "--no-setup"]
        if subprocess.run(words, env=self.environment(), check=False, timeout=280).returncode != 0:
            raise PlaceError("the program could not be installed")

    def start_hubspot(self) -> None:
        folder = self.folder / "hubspot"
        (folder / "port.txt").unlink(missing_ok=True)
        inside = "Lib/site-packages" if sys.platform == "win32" else "lib/python3.13/site-packages"
        packages = self._venv / inside
        self._hubspot = subprocess.Popen(
            [str(self.python), str(HERE / "hubspot.py"), str(folder), "0"],
            env=self.environment(),
        )
        self._wait(folder / "port.txt")
        shutil.copy(HERE / "redirect.py", packages / "saf_test_redirect.py")
        (packages / "hubspot-folder.txt").write_text(str(folder), encoding="utf-8")
        (packages / "saf_test_redirect.pth").write_text("import saf_test_redirect\n", "utf-8")

    @staticmethod
    def _wait(file: Path) -> None:
        end = time.monotonic() + WAIT_SEC
        while not (file.is_file() and file.read_text(encoding="utf-8")):
            if time.monotonic() > end:
                raise PlaceError("the emulator of HubSpot did not start")
            time.sleep(0.1)

    def stop_hubspot(self) -> None:
        if self._hubspot is not None:
            self._hubspot.kill()
            self._hubspot.wait()
            self._hubspot = None

    def run(self, words: str, *typed: str) -> Done:
        done = subprocess.run(
            [str(self.program), *words.split()],
            env=self.environment(),
            input="".join(f"{line}\n" for line in typed).encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=170,
            check=False,
        )
        text = done.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
        return Done(done.returncode, text)

    def read(self, name: str) -> str:
        return (self.folder / name).read_text(encoding="utf-8")

    def write(self, name: str, text: str) -> None:
        file = self.folder / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8", newline="\n")

    def delete(self, name: str) -> None:
        target = self.folder / name
        if target.is_dir():
            shutil.rmtree(target)
        else:
            target.unlink(missing_ok=True)

    def copy(self, name: str, new: str) -> None:
        self.delete(new)
        shutil.copytree(self.folder / name, self.folder / new)

    def files(self, name: str) -> list[str]:
        folder = self.folder / name
        return sorted(item.name for item in folder.iterdir()) if folder.is_dir() else []

    def path(self, name: str) -> str:
        return str(self.folder / name)

    def remove(self) -> None:
        self.stop_hubspot()
        shutil.rmtree(self.folder, ignore_errors=True)

    # ------------------------------------------------------------------ Claude

    def claude(self, prompt: str, *, guide: bool, allow: Sequence[str] = ()) -> Answer:
        """One question. Guide and daily work are two conversations; each goes on by itself."""
        words = json.loads(self._python(GUIDE_COMMAND if guide else WORK_COMMAND))
        if guide:
            words.pop()  # the program's own first words
        if self._session:
            words += ["--resume", self._session]
        if allow:
            words += ["--allowedTools", ",".join(allow)]
        words += ["--model", MODEL, "--output-format", "stream-json", "--verbose", "--print"]
        token = subscription_token()
        if token is None:
            raise PlaceError(f"{TOKEN} is not set")
        config = self.folder / "claude"
        config.mkdir(parents=True, exist_ok=True)
        done = subprocess.run(
            words,
            cwd=self.folder / self.OFFICE / ("guide" if guide else "workspace"),
            env=self.environment() | {TOKEN: token, "CLAUDE_CONFIG_DIR": str(config)},
            input=prompt,
            capture_output=True,
            encoding="utf-8",
            timeout=170,
            check=False,
        )
        answer = Answer(done.stdout, done.returncode)
        self._session = answer.session
        return answer

    def new_conversation(self) -> None:
        self._session = ""

    def _python(self, code: str) -> str:
        done = subprocess.run(
            [str(self.python), "-c", code],
            env=self.environment(),
            capture_output=True,
            encoding="utf-8",
            check=True,
        )
        return done.stdout


class Ubuntu(Place):
    """Here nothing of the program is changed for the test: the name leads to the emulator, and the
    system trusts its certificate, as with a real server."""

    def __init__(self, name: str, package: Path) -> None:
        self._name = f"saf-hs-clean-{name}"
        file = str(HERE / "computer.Dockerfile")
        docker("build", "--quiet", "--tag", IMAGE, "--file", file, str(HERE))
        self.remove()
        docker(
            *("run", "--detach", "--init", "--name", self._name),
            *("--add-host", "api.hubapi.com:127.0.0.1"),
            *("--sysctl", "net.ipv4.ip_unprivileged_port_start=0"),
            *("--memory", "1g", "--pids-limit", "256"),
            *("--env", f"SUPPORT_AGENT_HOME=/home/person/{self.HOME}"),
            *("--volume", f"{package}:/package:ro", "--volume", f"{HERE}:/clean:ro"),
            *(IMAGE, "sleep", "3600"),
        )

    def _sh(self, script: str, *words: str, typed: str = "", user: str = "person") -> Done:
        done = subprocess.run(
            ["docker", "exec", "--interactive", "--user", user, self._name]
            + ["sh", "-c", script, "sh", *words],
            input=typed.encode(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            timeout=280,
            check=False,
        )
        return Done(done.returncode, done.stdout.decode("utf-8", "replace"))

    def _must(self, script: str, *words: str, typed: str = "", user: str = "person") -> str:
        done = self._sh(script, *words, typed=typed, user=user)
        if done.code != 0:
            raise PlaceError(done.text[-2000:])
        return done.text

    def install(self) -> None:
        self._must("sh /package/install.sh --no-setup")

    def start_hubspot(self) -> None:
        python = f"/home/person/{self.HOME}/app/venv/bin/python"
        self.delete("hubspot/port.txt")
        run = '"$1" /clean/hubspot.py /home/person/hubspot 443 >hubspot/log.txt 2>&1 &'
        self._must(run, python)
        wait = "for i in $(seq 100); do [ -s hubspot/port.txt ] && exit 0; sleep 0.2; done; "
        self._must(wait + "cat hubspot/log.txt; exit 1")
        trust = "cp /home/person/hubspot/trusted.pem /usr/local/share/ca-certificates/fake.crt"
        self._must(f"{trust} && update-ca-certificates", user="root")

    def stop_hubspot(self) -> None:
        self._sh("pkill -f '[c]lean/hubspot.py'")

    def run(self, words: str, *typed: str) -> Done:
        script = f'"{self.HOME}/support-agent" {words}'
        return self._sh(script, typed="".join(f"{line}\n" for line in typed))

    def run_with(self, folder: str, words: str) -> Done:
        """``run``, but the programs in this folder are found first."""
        script = f'chmod 755 "$1"/* && PATH="$PWD/$1:$PATH" "{self.HOME}/support-agent" {words}'
        return self._sh(script, folder)

    def read(self, name: str) -> str:
        return self._must('cat "$1"', name)

    def write(self, name: str, text: str) -> None:
        self._must('mkdir -p "$(dirname "$1")" && cat >"$1"', name, typed=text)

    def delete(self, name: str) -> None:
        self._must('rm -rf -- "$1"', name)

    def copy(self, name: str, new: str) -> None:
        self.delete(new)
        self._must('cp -rp "$1" "$2"', name, new)

    def files(self, name: str) -> list[str]:
        done = self._sh('ls -A "$1"', name)
        return done.text.split("\n")[:-1] if done.code == 0 else []

    def path(self, name: str) -> str:
        return f"/home/person/{name}"

    def remove(self) -> None:
        if docker("ps", "--all", "--quiet", "--filter", f"name=^{self._name}$").strip():
            docker("rm", "--force", self._name)


@dataclass(frozen=True)
class Answer:
    #: Everything that Claude got and wrote, as JSON lines.
    transcript: str
    code: int

    def _lines(self) -> Iterator[dict[str, Any]]:
        for line in self.transcript.splitlines():
            if line.startswith("{"):
                yield json.loads(line)

    @property
    def session(self) -> str:
        return next((str(x["session_id"]) for x in self._lines() if "session_id" in x), "")

    @property
    def offered(self) -> set[str]:
        """The tools that Claude has at all."""
        start = next(x for x in self._lines() if x.get("subtype") == "init")
        return set(start["tools"])

    @property
    def used(self) -> list[str]:
        return [
            block["name"].rpartition("__")[2]
            for line in self._lines()
            if line["type"] == "assistant"
            for block in line["message"]["content"]
            if block["type"] == "tool_use"
        ]

    @property
    def text(self) -> str:
        return next((str(x.get("result", "")) for x in self._lines() if x["type"] == "result"), "")
