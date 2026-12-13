from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
from conftest import DeployModule

from scripts import hooks


@pytest.fixture(autouse=True)
def clear_module_cache() -> None:
    """hooks caches imported modules per path for the life of a deploy run.
    Tests reuse tmp paths, so a stale entry would leak between them."""
    hooks._MODULES.clear()


@pytest.fixture
def appdata(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "appdata"
    root.mkdir()
    monkeypatch.setenv("APPDATA_DIR", str(root))
    monkeypatch.delenv("MNT_APPDATA", raising=False)
    return root


def write_hook(service_dir: Path, body: str) -> Path:
    service_dir.mkdir(parents=True, exist_ok=True)
    (service_dir / "hooks.py").write_text(body)
    return service_dir


def fire(service_dir: Path, phase: str = "pre_deploy") -> bool:
    return hooks.fire(phase, service_dir, proxy_subnet="10.9.0.0/24", run=lambda *a: "")


class TestAppdataRoot:
    def test_prefers_appdata_dir(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("APPDATA_DIR", "/appdata")
        monkeypatch.setenv("MNT_APPDATA", "/mnt/host")

        assert hooks.appdata_root() == Path("/appdata")

    def test_falls_back_to_mnt_appdata_when_run_on_the_host(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("APPDATA_DIR", raising=False)
        monkeypatch.setenv("MNT_APPDATA", "/mnt/host")

        assert hooks.appdata_root() == Path("/mnt/host")

    def test_raises_when_neither_is_set(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("APPDATA_DIR", raising=False)
        monkeypatch.delenv("MNT_APPDATA", raising=False)

        with pytest.raises(hooks.HookError, match="APPDATA_DIR"):
            hooks.appdata_root()


class TestFire:
    def test_service_without_hooks_file_is_a_no_op(self, tmp_path: Path) -> None:
        (tmp_path / "svc").mkdir()

        assert fire(tmp_path / "svc") is False

    def test_hooks_file_without_that_phase_is_a_no_op(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(tmp_path / "svc", "def post_deploy(ctx):\n    return True\n")

        assert fire(svc, "pre_deploy") is False

    def test_returns_whether_the_hook_reported_a_change(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        changed = write_hook(tmp_path / "a", "def pre_deploy(ctx):\n    return True\n")
        unchanged = write_hook(tmp_path / "b", "def pre_deploy(ctx):\n    return False\n")

        assert fire(changed) is True
        assert fire(unchanged) is False

    def test_a_hook_returning_none_counts_as_unchanged(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(tmp_path / "svc", "def pre_deploy(ctx):\n    pass\n")

        assert fire(svc) is False

    def test_hook_exception_becomes_a_hook_error_naming_service_and_phase(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(tmp_path / "svc", "def pre_deploy(ctx):\n    raise ValueError('nope')\n")

        with pytest.raises(hooks.HookError, match=r"svc: pre_deploy raised ValueError: nope"):
            fire(svc)

    def test_import_error_becomes_a_hook_error(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(tmp_path / "svc", "import nonexistent_module_xyz\n")

        with pytest.raises(hooks.HookError, match="failed to import"):
            fire(svc)

    def test_context_scopes_appdata_to_the_service(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(
            tmp_path / "svc",
            "def pre_deploy(ctx):\n"
            "    (ctx.appdata / 'marker').parent.mkdir(parents=True, exist_ok=True)\n"
            "    (ctx.appdata / 'marker').write_text(ctx.name + ' ' + ctx.proxy_subnet)\n"
            "    return True\n",
        )

        fire(svc)

        assert (appdata / "svc" / "marker").read_text() == "svc 10.9.0.0/24"

    def test_module_is_imported_once_across_phases(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = write_hook(
            tmp_path / "svc",
            "COUNTER = []\n"
            "COUNTER.append(1)\n"
            "def pre_deploy(ctx):\n    return False\n"
            "def post_deploy(ctx):\n    return False\n",
        )

        fire(svc, "pre_deploy")
        fire(svc, "post_deploy")

        assert len(hooks.load(svc).COUNTER) == 1


class TestContextHelpers:
    def context(self, tmp_path: Path, appdata: Path) -> hooks.Context:
        service_dir = tmp_path / "svc"
        service_dir.mkdir(exist_ok=True)
        return hooks.Context(
            name="svc",
            service_dir=service_dir,
            appdata=appdata / "svc",
            proxy_subnet="10.9.0.0/24",
            run=lambda *a: "",
        )

    def test_write_if_changed_creates_missing_parents(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        ctx = self.context(tmp_path, appdata)

        assert ctx.write_if_changed(ctx.appdata / "deep/nested/file", "hi") is True
        assert (ctx.appdata / "deep/nested/file").read_text() == "hi"

    def test_write_if_changed_is_false_for_identical_content(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        ctx = self.context(tmp_path, appdata)
        ctx.write_if_changed(ctx.appdata / "f", "hi")

        assert ctx.write_if_changed(ctx.appdata / "f", "hi") is False
        assert ctx.write_if_changed(ctx.appdata / "f", "bye") is True

    def test_sync_overwrites_drift(self, tmp_path: Path, appdata: Path) -> None:
        ctx = self.context(tmp_path, appdata)
        (ctx.service_dir / "acquis.yaml").write_text("from repo\n")
        ctx.appdata.mkdir(parents=True)
        (ctx.appdata / "acquis.yaml").write_text("edited by hand\n")

        assert ctx.sync("acquis.yaml") is True
        assert (ctx.appdata / "acquis.yaml").read_text() == "from repo\n"
        assert ctx.sync("acquis.yaml") is False

    def test_sync_can_rename(self, tmp_path: Path, appdata: Path) -> None:
        ctx = self.context(tmp_path, appdata)
        (ctx.service_dir / "src.yaml").write_text("x\n")

        assert ctx.sync("src.yaml", "nested/dst.yaml") is True
        assert (ctx.appdata / "nested/dst.yaml").read_text() == "x\n"

    def test_seed_writes_only_when_target_is_absent(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        ctx = self.context(tmp_path, appdata)
        (ctx.service_dir / "data").mkdir()
        (ctx.service_dir / "data/config.yaml").write_text("starter\n")

        assert ctx.seed("data/config.yaml", "config/config.yaml") is True
        (ctx.appdata / "config/config.yaml").write_text("user edited\n")

        assert ctx.seed("data/config.yaml", "config/config.yaml") is False
        assert (ctx.appdata / "config/config.yaml").read_text() == "user edited\n"


class TestHomepageHook:
    """The real hook. The overlay path is the interesting one: it is the only
    mechanism keeping machine-local config out of the repo, and nothing else
    would catch it silently appending to the wrong file."""

    def hook(self, tmp_path: Path, public: dict[str, str]):
        service_dir = tmp_path / "homepage"
        (service_dir / "config").mkdir(parents=True)
        real = Path(__file__).resolve().parent.parent / "services/homepage/hooks.py"
        (service_dir / "hooks.py").write_text(real.read_text())
        for name, text in public.items():
            (service_dir / "config" / name).write_text(text)
        return service_dir

    def test_copies_public_config_verbatim_when_no_overlay_exists(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path, {"services.yaml": "---\n- Media:\n"})

        assert fire(svc) is True
        assert (appdata / "homepage/config/services.yaml").read_text() == "---\n- Media:\n"

    def test_appends_the_local_overlay(self, tmp_path: Path, appdata: Path) -> None:
        svc = self.hook(tmp_path, {"services.yaml": "---\n- Media:\n"})
        overlay = appdata / "homepage/local/services.yaml"
        overlay.parent.mkdir(parents=True)
        overlay.write_text("- Surveillance:\n      - Living room:\n")

        fire(svc)

        result = (appdata / "homepage/config/services.yaml").read_text()
        assert result == "---\n- Media:\n\n- Surveillance:\n      - Living room:\n"
        # One YAML document, so Homepage sees both groups.
        assert result.count("---") == 1

    def test_overlay_is_per_file(self, tmp_path: Path, appdata: Path) -> None:
        svc = self.hook(
            tmp_path, {"services.yaml": "---\n- Media:\n", "custom.css": "a {}\n"}
        )
        overlay = appdata / "homepage/local/custom.css"
        overlay.parent.mkdir(parents=True)
        overlay.write_text("b {}\n")

        fire(svc)

        assert (appdata / "homepage/config/custom.css").read_text() == "a {}\n\nb {}\n"
        assert (appdata / "homepage/config/services.yaml").read_text() == "---\n- Media:\n"

    def test_copies_images_byte_exact(self, tmp_path: Path, appdata: Path) -> None:
        svc = self.hook(tmp_path, {"settings.yaml": "---\n"})
        jpeg = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01" + bytes(range(256))
        (svc / "images").mkdir()
        (svc / "images/bg.jpg").write_bytes(jpeg)

        assert fire(svc) is True
        assert (appdata / "homepage/images/bg.jpg").read_bytes() == jpeg
        # No overlay is appended to a binary — that would corrupt it.
        assert fire(svc) is False

    def test_images_are_optional(self, tmp_path: Path, appdata: Path) -> None:
        svc = self.hook(tmp_path, {"settings.yaml": "---\n"})

        assert fire(svc) is True
        assert not (appdata / "homepage/images").exists()

    def test_leaves_nas_only_images_alone(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path, {"settings.yaml": "---\n"})
        (svc / "images").mkdir()
        (svc / "images/bg.jpg").write_bytes(b"\xff\xd8public")
        private = appdata / "homepage/images/private.jpg"
        private.parent.mkdir(parents=True)
        private.write_bytes(b"\xff\xd8private")

        fire(svc)

        assert private.read_bytes() == b"\xff\xd8private"

    def test_is_a_no_op_once_everything_matches(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path, {"services.yaml": "---\n", "custom.css": "a {}\n"})
        fire(svc)

        assert fire(svc) is False

    def test_reports_a_change_even_when_an_earlier_file_already_matched(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        # `or` instead of `|=` would short-circuit here and leave custom.css
        # unwritten, because services.yaml already matches.
        svc = self.hook(tmp_path, {"aaa.yaml": "one\n", "zzz.css": "two\n"})
        fire(svc)
        (svc / "config/zzz.css").write_text("changed\n")

        assert fire(svc) is True
        assert (appdata / "homepage/config/zzz.css").read_text() == "changed\n"


GLUETUN_ID = "a" * 64
STALE_ID = "b" * 64
SHARERS = ("prowlarr", "qbittorrent", "suwayomi-server")


class TestArrStackHook:
    """The real hook. It repairs a failure that is invisible from outside —
    containers that are up and healthy with a dead network namespace — so
    neither firing when it should nor firing when it shouldn't would be
    noticed by anything else."""

    def hook(self, tmp_path: Path) -> Path:
        service_dir = tmp_path / "arr-stack"
        service_dir.mkdir()
        real = Path(__file__).resolve().parent.parent / "services/arr-stack/hooks.py"
        (service_dir / "hooks.py").write_text(real.read_text())
        return service_dir

    def fire(
        self, svc: Path, modes: dict[str, str], gluetun_id: str = GLUETUN_ID
    ) -> tuple[bool, list[tuple[str, ...]]]:
        """Run post_deploy against a stand-in docker.

        `modes` maps a container name to its HostConfig.NetworkMode. A name
        missing from it is a container that doesn't exist on the host.
        """
        commands: list[tuple[str, ...]] = []

        def fake_run(*args: str) -> str:
            commands.append(args)
            if args[1] == "ps":
                name = args[-1].removeprefix("name=^").removesuffix("$")
                if name == "gluetun":
                    return gluetun_id
                return "c" * 64 if name in modes else ""
            if args[1] == "inspect":
                return modes[args[-1]]
            return ""

        changed = hooks.fire(
            "post_deploy", svc, proxy_subnet="10.9.0.0/24", run=fake_run
        )
        return changed, commands

    def test_recreates_only_what_is_left_on_a_replaced_gluetun(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path)

        changed, commands = self.fire(
            svc,
            {
                "prowlarr": f"container:{STALE_ID}",
                "qbittorrent": f"container:{GLUETUN_ID}",
                "suwayomi-server": f"container:{STALE_ID}",
            },
        )

        assert changed is True
        assert commands[-1][:2] == ("docker", "compose")
        assert commands[-1][-2:] == ("prowlarr", "suwayomi-server")

    def test_recreate_leaves_gluetun_itself_alone(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        # Without --no-deps, `up prowlarr` brings depends_on along and
        # force-recreating gluetun hands it a third id, invalidating the
        # namespace this call just repaired.
        svc = self.hook(tmp_path)

        _, commands = self.fire(svc, {"prowlarr": f"container:{STALE_ID}"})

        assert "--no-deps" in commands[-1]
        assert "--force-recreate" in commands[-1]
        assert "gluetun" not in commands[-1]

    def test_is_a_no_op_when_every_container_is_current(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path)

        changed, commands = self.fire(
            svc, {name: f"container:{GLUETUN_ID}" for name in SHARERS}
        )

        assert changed is False
        assert all(cmd[1] != "compose" for cmd in commands)

    def test_a_short_id_counts_as_current(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path)

        changed, _ = self.fire(
            svc, {name: f"container:{GLUETUN_ID[:12]}" for name in SHARERS}
        )

        assert changed is False

    def test_the_name_form_counts_as_current(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        # If compose ever resolves to `container:gluetun` rather than an id,
        # docker re-resolves on start and nothing needs repairing. Reading
        # that as drift would bounce three containers on every deploy.
        svc = self.hook(tmp_path)

        changed, _ = self.fire(svc, {name: "container:gluetun" for name in SHARERS})

        assert changed is False

    def test_a_container_that_does_not_exist_is_skipped_not_inspected(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path)

        changed, commands = self.fire(svc, {"prowlarr": f"container:{STALE_ID}"})

        assert changed is True
        assert commands[-1][-1] == "prowlarr"
        assert not any(
            cmd[1] == "inspect" and cmd[-1] == "qbittorrent" for cmd in commands
        )

    def test_does_nothing_at_all_when_gluetun_is_missing(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        svc = self.hook(tmp_path)

        changed, commands = self.fire(
            svc, {name: f"container:{STALE_ID}" for name in SHARERS}, gluetun_id=""
        )

        assert changed is False
        assert len(commands) == 1


class TestFirefoxHook:
    """Same repair as arr-stack's, against its own gluetun. Pointing it at
    arr-stack's would compare against the wrong id and bounce firefox on
    every deploy, or never repair it."""

    def test_rejoins_firefox_to_its_own_gluetun(
        self, tmp_path: Path, appdata: Path
    ) -> None:
        service_dir = tmp_path / "firefox"
        service_dir.mkdir()
        real = Path(__file__).resolve().parent.parent / "services/firefox/hooks.py"
        (service_dir / "hooks.py").write_text(real.read_text())
        commands: list[tuple[str, ...]] = []

        def fake_run(*args: str) -> str:
            commands.append(args)
            if args[1] == "ps":
                name = args[-1].removeprefix("name=^").removesuffix("$")
                return {"firefox-gluetun": GLUETUN_ID, "firefox": "c" * 64}.get(name, "")
            if args[1] == "inspect":
                return f"container:{STALE_ID}"
            return ""

        changed = hooks.fire(
            "post_deploy", service_dir, proxy_subnet="10.9.0.0/24", run=fake_run
        )

        assert changed is True
        assert commands[0][-1] == "name=^firefox-gluetun$"
        assert commands[-1][-1] == "firefox"


class TestHermesAgentHook:
    """The real hook. gbrain runs as 568 and dies with EACCES on a root-owned
    /data, which is what Docker would create on a fresh host; Hermes and
    Syncthing (568) need to write the vault."""

    @pytest.fixture
    def service_dir(self, tmp_path: Path) -> Path:
        service_dir = tmp_path / "hermes-agent"
        real = Path(__file__).resolve().parent.parent / "services/hermes-agent"
        (service_dir / "vault").mkdir(parents=True)
        (service_dir / "hooks.py").write_text((real / "hooks.py").read_text())
        for name in ("AGENTS.md", "index.md", "log.md"):
            (service_dir / "vault" / name).write_text((real / "vault" / name).read_text())
        shutil.copytree(real / "skills", service_dir / "skills")
        return service_dir

    @pytest.fixture
    def chowned(self, monkeypatch: pytest.MonkeyPatch) -> list[str]:
        chowned: list[str] = []
        monkeypatch.setattr(
            "os.chown",
            lambda path, uid, gid: chowned.append(Path(path).name) if (uid, gid) == (568, 568) else None,
        )
        return chowned

    def test_creates_gbrain_data_and_seeds_the_vault(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        assert fire(service_dir) is False

        vault = appdata / "hermes-agent/vault"
        assert (appdata / "hermes-agent/gbrain").is_dir()
        assert (vault / "AGENTS.md").read_text().startswith("# Wiki schema")
        assert (vault / "wiki/concepts").is_dir()
        assert (vault / "raw").is_dir()
        assert {"gbrain", "vault", "AGENTS.md", "raw", "concepts"} <= set(chowned)

    def test_never_overwrites_a_vault_file_after_seeding(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        index = appdata / "hermes-agent/vault/index.md"
        index.parent.mkdir(parents=True)
        index.write_text("edited by the agent\n")

        fire(service_dir)

        assert index.read_text() == "edited by the agent\n"

    def test_syncs_repo_skills_into_hermes_data(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        skill = appdata / "hermes-agent/hermes/skills/web/flaresolverr-fetch"
        script = skill / "scripts/fetch.py"
        script.parent.mkdir(parents=True)
        script.write_text("stale copy\n")

        # Skills are read live, so syncing one doesn't ask for a recreate.
        assert fire(service_dir) is False

        assert (skill / "SKILL.md").read_text().startswith("---\nname: flaresolverr-fetch\n")
        assert script.read_text() == (service_dir / "skills/web/flaresolverr-fetch/scripts/fetch.py").read_text()
        assert {"skills", "web", "flaresolverr-fetch", "scripts", "SKILL.md", "fetch.py"} <= set(chowned)
        assert "hermes" not in chowned


class TestSearxngHook:
    """The real hook. Without the repo's settings.yml, the image writes its own
    template, which has no json format, and every API client gets 403. The
    paid search API keys can only reach SearXNG inside that file."""

    @pytest.fixture
    def service_dir(self, tmp_path: Path) -> Path:
        service_dir = tmp_path / "searxng"
        real = Path(__file__).resolve().parent.parent / "services/searxng"
        service_dir.mkdir()
        for name in ("hooks.py", "settings.yml"):
            (service_dir / name).write_text((real / name).read_text())
        return service_dir

    @pytest.fixture
    def chowned(self, monkeypatch: pytest.MonkeyPatch) -> list[str]:
        chowned: list[str] = []
        monkeypatch.setattr(
            "os.chown",
            lambda path, uid, gid: chowned.append(Path(path).name) if (uid, gid) == (977, 977) else None,
        )
        return chowned

    def test_places_settings_and_recreates_only_on_change(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        assert fire(service_dir) is True

        settings = appdata / "searxng/config/settings.yml"
        assert "- json" in settings.read_text()
        assert "braveapi" not in settings.read_text()  # no key, no engine
        assert "kagi" not in settings.read_text()
        assert (appdata / "searxng/cache").is_dir()
        assert settings.stat().st_mode & 0o777 == 0o600
        assert {"config", "cache", "settings.yml"} <= set(chowned)
        assert fire(service_dir) is False

    def test_appends_the_brave_engine_with_the_key(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        (service_dir / ".env").write_text("DOMAIN_LOCAL=example.lan\nBRAVE_SEARCH_API_KEY=abc\"123\n")

        assert fire(service_dir) is True

        text = (appdata / "searxng/config/settings.yml").read_text()
        assert text.endswith('  - name: braveapi\n    api_key: "abc\\"123"\n    inactive: false\n')
        # Appended entries land in `engines:` only while it's the last section.
        last_top_level = [line for line in text.splitlines() if line[:1].isalpha()][-1]
        assert last_top_level == "engines:"

    def test_appends_the_kagi_engine_after_brave(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        (service_dir / ".env").write_text("BRAVE_SEARCH_API_KEY=abc\nKAGI_API_KEY=k\"9\n")

        assert fire(service_dir) is True

        text = (appdata / "searxng/config/settings.yml").read_text()
        assert text.index("name: braveapi") < text.index("name: kagi")
        assert text.endswith(
            "  - name: kagi\n    engine: kagi\n    categories: [general, web]\n"
            '    shortcut: kg\n    kagi_categ: search\n    api_key: "k\\"9"\n    inactive: false\n'
        )

    def test_kagi_alone_needs_no_brave_key(
        self, service_dir: Path, appdata: Path, chowned: list[str]
    ) -> None:
        (service_dir / ".env").write_text("KAGI_API_KEY=k\n")

        fire(service_dir)

        text = (appdata / "searxng/config/settings.yml").read_text()
        assert "name: kagi" in text
        assert "braveapi" not in text


class TestCrowdsecHook:
    """The real hook. The web UI runs as 568 and can't create its SQLite
    databases in a root-owned /app/data, which is what Docker would create."""

    @pytest.fixture
    def service_dir(self, tmp_path: Path) -> Path:
        service_dir = tmp_path / "crowdsec"
        real = Path(__file__).resolve().parent.parent / "services/crowdsec"
        service_dir.mkdir()
        for name in ("hooks.py", "acquis.yaml"):
            (service_dir / name).write_text((real / name).read_text())
        return service_dir

    def test_creates_web_ui_data_owned_by_568(
        self, service_dir: Path, appdata: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        chowned: list[tuple[str, int, int]] = []
        monkeypatch.setattr("os.chown", lambda path, uid, gid: chowned.append((Path(path).name, uid, gid)))

        assert fire(service_dir) is True  # first sync of acquis.yaml

        assert (appdata / "crowdsec/web-ui").is_dir()
        assert ("web-ui", 568, 568) in chowned

    def test_directory_alone_does_not_ask_for_a_recreate(
        self, service_dir: Path, appdata: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("os.chown", lambda *a: None)
        fire(service_dir)
        (appdata / "crowdsec/web-ui").rmdir()

        assert fire(service_dir) is False


class TestDeployIntegration:
    def run_apply(
        self,
        deploy_paths: DeployModule,
        monkeypatch: pytest.MonkeyPatch,
        hook_body: str | None,
    ) -> list[list[str]]:
        calls: list[list[str]] = []
        monkeypatch.setattr(
            deploy_paths.subprocess, "run", lambda args, **kw: calls.append(args)
        )

        service_dir = deploy_paths.SERVICES_DIR / "svc"
        service_dir.mkdir(parents=True)
        (service_dir / "compose.yaml").write_text("services:\n  svc:\n    image: foo\n")
        if hook_body is not None:
            (service_dir / "hooks.py").write_text(hook_body)

        deploy_paths.apply_service(service_dir)
        return calls

    def test_changed_pre_deploy_forces_recreate_of_an_image_service(
        self, deploy_paths: DeployModule, monkeypatch: pytest.MonkeyPatch, appdata: Path
    ) -> None:
        calls = self.run_apply(
            deploy_paths, monkeypatch, "def pre_deploy(ctx):\n    return True\n"
        )

        assert "--force-recreate" in calls[-1]

    def test_unchanged_pre_deploy_leaves_the_container_alone(
        self, deploy_paths: DeployModule, monkeypatch: pytest.MonkeyPatch, appdata: Path
    ) -> None:
        calls = self.run_apply(
            deploy_paths, monkeypatch, "def pre_deploy(ctx):\n    return False\n"
        )

        assert "--force-recreate" not in calls[-1]

    def test_pre_deploy_runs_before_compose_and_post_deploy_after(
        self, deploy_paths: DeployModule, monkeypatch: pytest.MonkeyPatch, appdata: Path
    ) -> None:
        order: list[str] = []
        monkeypatch.setattr(
            deploy_paths.subprocess,
            "run",
            lambda args, **kw: order.append(" ".join(args[4:6])),
        )
        service_dir = deploy_paths.SERVICES_DIR / "svc"
        service_dir.mkdir(parents=True)
        (service_dir / "compose.yaml").write_text("services:\n  svc:\n    image: foo\n")
        (service_dir / "hooks.py").write_text(
            f"import pathlib\n"
            f"LOG = pathlib.Path({str(deploy_paths.REPO_ROOT / 'order')!r})\n"
            "def pre_deploy(ctx):\n"
            "    LOG.write_text('pre\\n')\n"
            "    return False\n"
            "def post_deploy(ctx):\n"
            "    LOG.write_text(LOG.read_text() + 'post\\n')\n"
            "    return False\n"
        )

        # Record hook ordering relative to the compose calls by appending to
        # the same list the subprocess stub writes to.
        original = deploy_paths.hooks.fire

        def traced(phase: str, *args: object, **kwargs: object) -> bool:
            order.append(phase)
            return original(phase, *args, **kwargs)

        monkeypatch.setattr(deploy_paths.hooks, "fire", traced)
        deploy_paths.apply_service(service_dir)

        assert order == ["pre_deploy", "pull --quiet", "up -d", "post_deploy"]

    def test_failing_hook_skips_compose_entirely(
        self, deploy_paths: DeployModule, monkeypatch: pytest.MonkeyPatch, appdata: Path
    ) -> None:
        calls: list[list[str]] = []
        monkeypatch.setattr(
            deploy_paths.subprocess, "run", lambda args, **kw: calls.append(args)
        )
        service_dir = deploy_paths.SERVICES_DIR / "svc"
        service_dir.mkdir(parents=True)
        (service_dir / "compose.yaml").write_text("services:\n  svc:\n    image: foo\n")
        (service_dir / "hooks.py").write_text(
            "def pre_deploy(ctx):\n    raise RuntimeError('bad config')\n"
        )

        with pytest.raises(hooks.HookError):
            deploy_paths.apply_service(service_dir)

        assert calls == []


class TestAuthentikHook:
    """The real hook. Its ownership fix only matters on a host whose ACL hides
    root-written files, which nothing else here would notice."""

    def hook(self, tmp_path: Path) -> Path:
        service_dir = tmp_path / "authentik"
        (service_dir / "blueprints").mkdir(parents=True)
        real = Path(__file__).resolve().parent.parent / "services/authentik/hooks.py"
        (service_dir / "hooks.py").write_text(real.read_text())
        (service_dir / "blueprints/groups.yaml").write_text("version: 1\n")
        return service_dir

    def test_hands_blueprints_to_the_authentik_user(
        self, tmp_path: Path, appdata: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        chowned: list[tuple[str, int, int]] = []
        monkeypatch.setattr(
            "os.chown", lambda path, uid, gid: chowned.append((Path(path).name, uid, gid))
        )
        svc = self.hook(tmp_path)
        # Anyone but the test runner, so the files read as wrongly owned
        # whatever UID runs the suite.
        target = os.getuid() + 1
        monkeypatch.setattr(hooks.load(svc), "AUTHENTIK_UID", target)

        changed = hooks.fire("pre_deploy", svc, proxy_subnet="", run=lambda *a: "")

        assert changed is False
        assert (appdata / "authentik/blueprints/groups.yaml").read_text() == "version: 1\n"
        assert sorted(chowned) == [("blueprints", target, target), ("groups.yaml", target, target)]

    def test_removes_blueprints_deleted_from_the_repo(
        self, tmp_path: Path, appdata: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr("os.chown", lambda *a: None)
        stale = appdata / "authentik/blueprints/old.yaml"
        stale.parent.mkdir(parents=True)
        stale.write_text("version: 1\n")

        hooks.fire("pre_deploy", self.hook(tmp_path), proxy_subnet="", run=lambda *a: "")

        assert not stale.exists()
