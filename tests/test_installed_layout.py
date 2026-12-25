"""Run hued from the layout Homebrew installs, with the checkout nowhere on the PATH.

The formula lists every file by hand, so one that hued needs and the formula leaves out works from
the source tree and breaks for everyone else. These tests build a keg from the install lines and use
hued out of it.

INSTALL is a copy of the lines in Formula/hued.rb in orochi235/homebrew-tap. HUED_FORMULA=<path to
hued.rb> reads the formula itself instead, which the test workflow does for a release tag.
"""

import os
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

INSTALL = """
  def install
    bin.install "bin/hued"
    bin.install "bin/hued-py"
    share.install "hued.sh"
    share.install "hued-names.sh"
    share.install "hued.fish"
    bash_completion.install "completions/hued.bash"
    zsh_completion.install "completions/_hued"
    fish_completion.install "completions/hued.fish"
    (libexec/"hued").install "src/huedmap"
  end
"""

# Where each of the formula's install receivers puts things, under the keg.
RECEIVERS = {
    "bin": "bin",
    "share": "share",
    "bash_completion": "etc/bash_completion.d",
    "zsh_completion": "share/zsh/site-functions",
    "fish_completion": "share/fish/vendor_completions.d",
    '(libexec/"hued")': "libexec/hued",
}

# Everything in the tree that hued needs once it is installed.
RUNTIME = ["bin/*", "completions/*", "src/*", "*.sh", "*.fish"]

SHELLS = {
    "bash": ["bash", "--norc", "--noprofile", "-c"],
    "zsh": ["zsh", "-f", "-c"],
    "fish": ["fish", "--no-config", "-c"],
}

NAVY = "#000080"
NAVY_ESCAPE = "\x1b]11;rgb:00/00/80\x07"


def install_list() -> list[tuple[str, str]]:
    """(directory under the keg, file in the tree) for each line of the formula's install block."""
    formula = os.environ.get("HUED_FORMULA")
    text = Path(formula).read_text() if formula else INSTALL
    block = re.search(r"^  def install\n(.*?)^  end$", text, re.M | re.S)
    assert block, f"no install block in {formula or 'INSTALL'}"
    lines = []
    for line in filter(None, map(str.strip, block[1].splitlines())):
        match = re.fullmatch(r'(\S+)\.install "([^"]+)"', line)
        assert match and match[1] in RECEIVERS, f"cannot lay out this install line: {line}"
        lines.append((RECEIVERS[match[1]], match[2]))
    return lines


@pytest.fixture(scope="module")
def prefix(tmp_path_factory) -> Path:
    """A Homebrew prefix with hued linked into it. As in a real one, libexec stays in the keg."""
    prefix = tmp_path_factory.mktemp("homebrew")
    keg = prefix / "Cellar" / "hued" / "0"
    for directory, name in install_list():
        source, target = ROOT / name, keg / directory / Path(name).name
        target.parent.mkdir(parents=True, exist_ok=True)
        if source.is_dir():
            shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copy(source, target)
    for file in [f for d in ("bin", "etc", "share") for f in (keg / d).rglob("*") if f.is_file()]:
        link = prefix / file.relative_to(keg)
        link.parent.mkdir(parents=True, exist_ok=True)
        link.symlink_to(file)
    return prefix


@pytest.fixture
def env(prefix, tmp_path) -> dict[str, str]:
    """An environment that finds hued in the prefix and nothing in the checkout."""
    # Linked one by one, because the directories they come from may hold a real hued.
    tools = tmp_path / "tools"
    tools.mkdir()
    for name, found in [("python3", sys.executable), *((s, shutil.which(s)) for s in SHELLS)]:
        if found:
            (tools / name).symlink_to(found)
    return {
        "HOME": str(tmp_path),
        "HOMEBREW_PREFIX": str(prefix),
        "HUED_TTY": "/dev/null",
        "PATH": f"{prefix / 'bin'}:{tools}:/usr/bin:/bin",
        "XDG_CACHE_HOME": str(tmp_path / ".cache"),
    }


@pytest.fixture
def painted(tmp_path) -> Path:
    """A directory whose .hued names its background, so showing it takes hued-names.sh."""
    directory = tmp_path / "painted"
    directory.mkdir()
    (directory / ".hued").write_text("background=navy\n")
    return directory


def run(command, env, cwd) -> str:
    result = subprocess.run(command, env=env, cwd=cwd, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    return result.stdout


def test_every_runtime_file_is_installed():
    installed = {name for _, name in install_list()}
    needed = {
        str(path.relative_to(ROOT))
        for pattern in RUNTIME
        for path in ROOT.glob(pattern)
        if not path.name.startswith((".", "__")) and path.suffix != ".egg-info"
    }
    assert needed - installed == set(), (
        "the formula installs none of these: add them to INSTALL, and to Formula/hued.rb "
        "in the release that ships them"
    )


def test_a_named_color_resolves(env, tmp_path):
    run(["hued", "set", "bg=navy"], env, tmp_path)
    assert run(["hued", "get", "bg"], env, tmp_path).strip() == NAVY


def test_pack_reaches_the_python_package(env, painted, tmp_path):
    assert "navy" in run(["hued", "pack", str(tmp_path)], env, tmp_path)


@pytest.mark.parametrize("module", sorted(p.stem for p in (ROOT / "src/huedmap").glob("[!_]*.py")))
def test_every_module_imports_through_hued_py(module, env, tmp_path):
    # A module with no __main__ block does nothing when run, so its imports are all this tests. Those
    # with one print their usage and fail, but not with a traceback.
    result = subprocess.run(
        ["hued-py", f"huedmap.{module}"], env=env, cwd=tmp_path, capture_output=True, text=True, timeout=30
    )
    assert "Traceback" not in result.stderr and "cannot find" not in result.stderr
    assert "No module named" not in result.stderr


def test_map_serves_its_page(env, painted):
    server = subprocess.Popen(
        ["hued", "map", "--no-open"], env=env, cwd=painted, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True
    )
    try:
        url = next((line.strip() for line in server.stdout if line.startswith("http://")), None)
        assert url, "hued map exited without printing its address"
        with urllib.request.urlopen(url, timeout=10) as response:
            assert response.status == 200
            assert b"<html" in response.read()
    finally:
        server.kill()
        server.wait()
        server.stdout.close()


@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize("with_cli", [True, False], ids=["with the CLI", "hook alone"])
def test_the_shell_hook_paints(shell, with_cli, env, painted, prefix, tmp_path):
    if not shutil.which(shell, path=env["PATH"]):
        pytest.skip(f"{shell} not installed")
    terminal = tmp_path / "terminal"
    env["HUED_TTY"] = str(terminal)
    if not with_cli:
        env["PATH"] = env["PATH"].removeprefix(f"{prefix / 'bin'}:")
    hook = prefix / "share" / ("hued.fish" if shell == "fish" else "hued.sh")
    printed = run([*SHELLS[shell], f"source '{hook}'; _hued_apply"], env, painted)
    # The CLI writes to the terminal itself; the hooks' own code prints.
    shown = printed + (terminal.read_text() if terminal.exists() else "")
    assert NAVY_ESCAPE in shown


def test_bash_completes_a_color_name(env, prefix, tmp_path):
    if "mapfile" not in run([*SHELLS["bash"], "compgen -b"], env, tmp_path).split():
        pytest.skip("the completions need bash 4")
    script = (
        f"source '{prefix}/etc/bash_completion.d/hued.bash'; complete -p hued >/dev/null || exit 1;"
        'COMP_WORDS=(hued resolve nav); COMP_CWORD=2; _hued_completion; printf "%s\\n" "${COMPREPLY[@]}"'
    )
    assert "navy" in run([*SHELLS["bash"], script], env, tmp_path).split()
