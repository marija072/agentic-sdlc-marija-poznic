import json
import os
import shutil
import socket
import subprocess  # Fixture-only launcher execution.  # nosec B404
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

import pytest

LAUNCHER = Path(__file__).resolve().parents[1] / "scripts/run-kata-app.sh"
HOST = "fixture-host"
SOCKET_GID = 4567
CONTAINER_AUTH = "/run/kata-display.xauth"
HOST_AUTH_CONTENT = "synthetic host authority\n"


def record(display, *, host=HOST, cookie="ab" * 16):
    return " ".join(
        [
            "0100",
            f"{len(host):04x}",
            host.encode().hex(),
            f"{len(display):04x}",
            *([display.encode().hex()] if display else []),
            "0012",
            b"MIT-MAGIC-COOKIE-1".hex(),
            "0010",
            cookie,
        ]
    )


MOCK_COMMAND = """\
import json
import os
import sys
import tempfile
from pathlib import Path

root = Path(os.environ["LAUNCHER_TEST_ROOT"])
config = json.loads((root / "config.json").read_text())
name = Path(sys.argv[0]).name
args = sys.argv[1:]
event = {"name": name, "args": args}

if name == "docker":
    # Observe the credential before the launcher's EXIT trap can remove it.
    auth = next((arg for arg in args if ",target=" + config["container_auth"] in arg),
                None)
    if auth:
        path = Path(auth.split("source=", 1)[1].split(",", 1)[0])
        event["credential"] = path.read_text() if path.is_file() else None
        event["mode"] = (path.stat().st_mode & 0o777) if path.is_file() else None

with (root / "commands.jsonl").open("a") as log:
    print(json.dumps(event), file=log)

if name == "id":
    values = {
        "-u": config["uid"],
        "-g": config["gid"],
        "-G": " ".join(map(str, [config["gid"], *config["supplementary_groups"]])),
    }
    print(values[args[0]])
elif name == "stat":
    assert args[-1] == config["socket_path"]
    assert args[-2] == "--" and "%g" in args
    print(config["socket_gid"])
elif name == "hostname":
    print(config["hostname"])
elif name == "mktemp":
    assert "-d" in args
    print(tempfile.mkdtemp(dir=root / "credentials"))
elif name == "xauth":
    path = Path(args[args.index("-f") + 1])
    if args[-1] == "nlist":
        assert path == Path(config["host_auth"])
        print(config["records"])
    elif args[-2:] == ["nmerge", "-"]:
        assert path.resolve().is_relative_to(root / "credentials")
        path.write_text(sys.stdin.read())
        if config["fail_stage"] == "merge":
            sys.exit(42)
    else:
        sys.exit("Unexpected xauth invocation")
elif name == "docker":
    assert args[0] == "run"
    stage = "handoff" if "--entrypoint" in args else "app"
    sys.exit(42 if config["fail_stage"] == stage else 0)
else:
    sys.exit(f"Forbidden command: {name}")
"""


@pytest.fixture
def launch(tmp_path):
    if not LAUNCHER.is_file():
        pytest.fail(f"Required GUI launcher not found: {LAUNCHER}")

    bash = shutil.which("bash")
    assert bash is not None
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    # Do not fall through to the host's Docker, account, or display utilities.
    for command in ("awk", "chmod", "od", "rm", "tr"):
        executable = shutil.which(command)
        assert executable is not None, f"Required shell utility missing: {command}"
        (bin_dir / command).symlink_to(executable)
    mock = bin_dir / "mock-command"
    mock.write_text(f"#!{sys.executable}\n" + MOCK_COMMAND)
    mock.chmod(0o700)
    for command in (
        "docker",
        "hostname",
        "id",
        "mktemp",
        "stat",
        "xauth",
        "xhost",
        "sudo",
        "chown",
        "useradd",
        "groupadd",
        "usermod",
        "groupmod",
    ):
        (bin_dir / command).symlink_to(mock)

    # Match the hard-coded socket root as text only; the fixture uses tmp_path.
    socket_root = "/tmp/.X11-unix"  # nosec B108
    script = tmp_path / LAUNCHER.name
    script.write_text(
        LAUNCHER.read_text().replace(socket_root, "${LAUNCHER_TEST_SOCKET_DIR}")
    )

    def run(
        *,
        uid=1000,
        gid=1000,
        supplementary_groups=(),
        display=":0",
        records=None,
        missing=None,
        fail_stage=None,
    ):
        root = Path(tempfile.mkdtemp(prefix="run-", dir=tmp_path))
        socket_dir = root / "x11"
        socket_dir.mkdir()
        number = display.rsplit(":", 1)[-1].split(".", 1)[0]
        socket_path = socket_dir / f"X{number}"
        host_auth = root / ".Xauthority"
        if missing != "authority":
            host_auth.write_text(HOST_AUTH_CONTENT)
        credentials = root / "credentials"
        credentials.mkdir()
        config = {
            "uid": uid,
            "gid": gid,
            "supplementary_groups": supplementary_groups,
            "hostname": HOST,
            "socket_gid": SOCKET_GID,
            "socket_path": str(socket_path),
            "host_auth": str(host_auth),
            "container_auth": CONTAINER_AUTH,
            "records": record(number) if records is None else records,
            "fail_stage": fail_stage,
        }
        (root / "config.json").write_text(json.dumps(config))
        env = {
            "PATH": str(bin_dir),
            "HOME": str(root),
            "DISPLAY": display,
            "XAUTHORITY": str(host_auth),
            "LC_ALL": "C",
            "LAUNCHER_TEST_ROOT": str(root),
            "LAUNCHER_TEST_SOCKET_DIR": str(socket_dir),
        }
        with socket.socket(socket.AF_UNIX) as x11:
            if missing != "socket":
                # Bash's -S check needs an actual socket inode, not an X server.
                # Bind relatively so pytest's temp path cannot exceed sun_path.
                saved_cwd = Path.cwd()
                try:
                    os.chdir(socket_dir)
                    x11.bind(socket_path.name)
                finally:
                    os.chdir(saved_cwd)
            # Fixed argv and isolated test PATH; no shell interpolation.
            result = subprocess.run(  # nosec B603
                [bash, str(script)],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )
        log = root / "commands.jsonl"
        events = (
            [json.loads(line) for line in log.read_text().splitlines()]
            if log.exists()
            else []
        )
        return SimpleNamespace(
            result=result,
            events=events,
            docker=[event for event in events if event["name"] == "docker"],
            socket_path=socket_path,
            host_auth=host_auth,
            credentials=credentials,
        )

    return run


def option(args, name):
    return args[args.index(name) + 1]


def options(args, name):
    return [value for flag, value in zip(args, args[1:], strict=False) if flag == name]


@pytest.mark.parametrize(
    ("display", "record_display"), [(":0", "0"), (":17.2", "17"), (":42", "")]
)
def test_board_infra_001_4_s2_local_displays_preserve_docker_security(
    launch, display, record_display
):
    # GIVEN
    selected = record(record_display)
    other_records = [
        record("99", cookie="cd" * 16),
        record(record_display, host="other-host", cookie="ef" * 16),
    ]

    # WHEN
    run = launch(display=display, records="\n".join([*other_records, selected]))

    # THEN
    assert run.result.returncode == 0, run.result.stderr
    handoff, app = run.docker
    for call in (handoff, app):
        args = call["args"]
        assert "--rm" in args
        assert option(args, "--network") == "none"
        assert option(args, "--ipc") == "private"
        assert options(args, "--cap-drop") == ["ALL"]
        assert "no-new-privileges" in options(args, "--security-opt")
        assert not {
            "--privileged",
            "-p",
            "-P",
            "--publish",
            "--publish-all",
        }.intersection(args)
        assert str(run.host_auth) not in " ".join(args)
        assert call["mode"] == 0o600
        number = display.removeprefix(":").split(".", 1)[0]
        assert call["credential"] == record(number) + "\n"
    assert not {"xhost", "sudo", "chown"}.intersection(
        event["name"] for event in run.events
    )
    assert "ab" * 16 not in run.result.stdout + run.result.stderr
    assert "ab" * 16 not in json.dumps(run.docker[0]["args"] + run.docker[1]["args"])

    setup_args, app_args = handoff["args"], app["args"]
    (setup_mount,) = options(setup_args, "--mount")
    assert setup_mount.startswith(f"type=bind,source={run.credentials}/")
    assert setup_mount.endswith(f",target={CONTAINER_AUTH}")
    assert option(setup_args, "--entrypoint") == "/usr/bin/chown"
    assert option(setup_args, "--user") == "0:0"
    assert "--read-only" in setup_args
    assert options(setup_args, "--cap-add") == ["CHOWN"]
    assert setup_args[-2:] == [option(app_args, "--user"), CONTAINER_AUTH]
    assert int(option(app_args, "--user").split(":")[0]) != 0
    assert options(app_args, "--cap-add") == []
    assert options(app_args, "--group-add") == [str(SOCKET_GID)]
    assert option(app_args, "--hostname") == HOST
    assert {f"DISPLAY={display}", f"XAUTHORITY={CONTAINER_AUTH}"} <= set(
        options(app_args, "-e")
    )
    assert set(options(app_args, "--mount")) == {
        f"type=bind,source={run.socket_path},target={run.socket_path},readonly",
        f"{setup_mount},readonly",
    }
    assert run.host_auth.read_text() == HOST_AUTH_CONTENT


@pytest.mark.parametrize("missing", ["socket", "authority"])
def test_board_infra_001_4_s4_missing_display_prerequisite_prevents_launch(
    launch, missing
):
    # GIVEN
    display = ":23"

    # WHEN
    run = launch(display=display, missing=missing)

    # THEN
    assert run.result.returncode != 0
    assert "local X11 socket" in run.result.stderr
    assert "Xauthority" in run.result.stderr
    assert not run.docker
    assert not {event["name"] for event in run.events} & {"xauth", "xhost", "sudo"}
    assert list(run.credentials.iterdir()) == []
    if missing == "authority":
        assert not run.host_auth.exists()
    else:
        assert run.host_auth.read_text() == HOST_AUTH_CONTENT


@pytest.mark.parametrize(
    "records",
    [
        pytest.param("", id="missing"),
        pytest.param(record("23", host="other-host"), id="wrong-host"),
        pytest.param(record("24"), id="wrong-display"),
        pytest.param(record("23", cookie="zz" * 16), id="malformed-cookie"),
        pytest.param(
            record("23").replace("0010", "000f"), id="malformed-cookie-length"
        ),
        pytest.param(
            "\n".join([record("23"), record("23", cookie="cd" * 16)]),
            id="multiple-matching-cookies",
        ),
        pytest.param(
            "\n".join([record("23"), record("", cookie="cd" * 16)]),
            id="exact-and-displayless-match",
        ),
    ],
)
def test_board_infra_001_4_s4_invalid_authorization_fails_without_docker(
    launch, records
):
    # GIVEN
    display = ":23"

    # WHEN
    run = launch(display=display, records=records)

    # THEN
    assert run.result.returncode != 0
    assert "authorization record" in run.result.stderr
    assert not run.docker
    auth_commands = [event["args"] for event in run.events if event["name"] == "xauth"]
    assert [args[-1] for args in auth_commands] == ["nlist"]
    assert not {event["name"] for event in run.events} & {"xhost", "sudo"}
    assert run.host_auth.read_text() == HOST_AUTH_CONTENT
    assert list(run.credentials.iterdir()) == []


@pytest.mark.parametrize(
    ("fail_stage", "status", "docker_calls"),
    [
        pytest.param(None, 0, 2, id="success"),
        pytest.param("merge", 1, 0, id="authorization-write-failure"),
        pytest.param("handoff", 1, 1, id="ownership-handoff-failure"),
        pytest.param("app", 42, 2, id="application-failure"),
    ],
)
def test_board_infra_001_4_s3_temporary_authority_is_removed_on_exit(
    launch, fail_stage, status, docker_calls
):
    # GIVEN
    display = ":23.1"

    # WHEN
    run = launch(display=display, fail_stage=fail_stage)

    # THEN
    assert run.result.returncode == status, run.result.stderr
    assert len(run.docker) == docker_calls
    (merge,) = [
        event["args"]
        for event in run.events
        if event["name"] == "xauth" and event["args"][-2:] == ["nmerge", "-"]
    ]
    auth_file = Path(option(merge, "-f"))
    assert auth_file.is_relative_to(run.credentials)
    assert not auth_file.exists()
    assert list(run.credentials.iterdir()) == []
    assert run.host_auth.read_text() == HOST_AUTH_CONTENT


def test_board_infra_001_4_s2_launches_with_noncolliding_uid_and_gid(launch):
    # GIVEN
    # 10001:10001 is the current runtime identity, independent of the image user.
    host_identities = {
        "baseline": (1000, 1000),
        "different UID": (1234, 1000),
        "different GID": (1000, 2345),
        "different UID and GID": (2001, 3002),
        "runtime UID collision": (10001, 2345),
        "runtime GID collision": (1234, 10001),
        "runtime UID and GID collision": (10001, 10001),
    }

    # WHEN
    launches = {
        label: launch(uid=uid, gid=gid) for label, (uid, gid) in host_identities.items()
    }

    # THEN
    rejected = []
    for label, run in launches.items():
        uid, gid = host_identities[label]
        if run.result.returncode != 0:
            rejected.append(
                f"{label} ({uid}:{gid}): exit {run.result.returncode}: "
                f"{run.result.stderr.strip()}"
            )
            continue
        handoff, app = run.docker
        app_identity = option(app["args"], "--user")
        app_uid, app_gid = map(int, app_identity.split(":"))
        assert app_uid not in {0, uid}, label
        assert app_gid not in {0, gid}, label
        assert handoff["args"][-2:] == [app_identity, CONTAINER_AUTH], label
    assert not rejected, "Valid local launches were rejected:\n" + "\n".join(rejected)


def test_board_infra_001_4_s2_primary_gid_avoids_host_supplementary_groups(launch):
    # GIVEN
    host_uid, host_gid = 1000, 1000
    host_groups = (10001, 10002, SOCKET_GID)

    # WHEN
    run = launch(uid=host_uid, gid=host_gid, supplementary_groups=host_groups)

    # THEN
    assert run.result.returncode == 0, run.result.stderr
    handoff, app = run.docker
    app_identity = option(app["args"], "--user")
    app_uid, app_gid = map(int, app_identity.split(":"))
    assert app_uid not in {0, host_uid}
    assert app_gid not in {0, host_gid, *host_groups}
    assert handoff["args"][-2:] == [app_identity, CONTAINER_AUTH]
    assert options(app["args"], "--group-add") == [str(SOCKET_GID)]


def test_board_infra_001_4_s2_unix_displays_are_normalized_without_accepting_remote(
    launch,
):
    # GIVEN
    local = {"unix:19": ":19", "unix:19.2": ":19.2"}
    invalid = ("remote:19", "localhost:19.2", "tcp/localhost:19", "unix:", "unix:19.")

    # WHEN
    runs = {
        display: launch(display=display, records=record("19"))
        for display in (*local, *invalid)
    }

    # THEN
    for display in invalid:
        run = runs[display]
        assert run.result.returncode != 0, display
        assert "Set DISPLAY to a local" in run.result.stderr, display
        assert not run.events, display

    failures = {
        display: runs[display].result.stderr.strip()
        for display in local
        if runs[display].result.returncode != 0
    }
    assert not failures, failures
    for display, normalized in local.items():
        run = runs[display]
        _, app = run.docker
        assert f"DISPLAY={normalized}" in options(app["args"], "-e")
        assert app["credential"] == record("19") + "\n"
        socket_mount = f"type=bind,source={run.socket_path},target={run.socket_path}"
        assert f"{socket_mount},readonly" in options(app["args"], "--mount")
