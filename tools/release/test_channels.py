"""Offline tests using a temporary bare origin. No GitHub or DCS access."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile

import channels as c


class Workflow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        self.root = Path(temp.name)
        os.chdir(self.root)
        c.git("init", "-q", "--bare", "origin.git")
        c.git("init", "-q", "-b", "main", "work")
        os.chdir("work")
        c.git("config", "user.name", "Offline")
        c.git("config", "user.email", "offline@example.invalid")
        c.git("config", "commit.gpgsign", "false")
        c.git("config", "core.autocrlf", "false")
        c.git("remote", "add", "origin", str(self.root / "origin.git"))
        self.script = "EWsigint script 1.2.3.lua"
        for name in ("index.html", "README.md", self.script):
            Path(name).write_bytes(b"example")
        c.git("add", ".")
        c.git("commit", "-qm", "base")
        self.base = c.git("rev-parse", "HEAD")
        refs = ["HEAD:refs/heads/" + b for b in sorted({"main", c.BASE, "live", "RC"})]
        c.git("push", "-q", "origin", *refs)
        self.prs = []
        for number in ("1", "2"):
            c.git("checkout", "-q", "--detach", self.base)
            Path(number).write_text(number)
            c.git("add", number)
            c.git("commit", "-qm", "change " + number)
            c.git("push", "-q", "origin", "HEAD:refs/pull/" + number + "/head")
            self.prs.append(number + "@" + c.git("rev-parse", "HEAD"))

    def integrate(self, selected, push=True):
        c.integrate(argparse.Namespace(pr=selected, empty=not selected, push=push))
        return c.remote("refs/heads/live")["refs/heads/live"]

    def test_channels(self):
        self.assertEqual(self.integrate(self.prs, False), self.base)
        with self.assertRaises(ValueError):
            self.integrate(["1@" + self.base])
        first = self.integrate(self.prs)
        rc = argparse.Namespace(sha=first, version="v1.0.0-rc1", push=True)
        c.promote(rc)
        with self.assertRaises(ValueError):
            c.promote(rc)
        second = self.integrate(self.prs[:1])
        self.assertNotEqual(first, second)
        self.assertEqual(c.git("diff", "--name-only", first, second), "2")
        self.assertEqual(c.remote("refs/heads/RC")["refs/heads/RC"], first)
        self.assertEqual(c.remote("refs/heads/main")["refs/heads/main"], self.base)
        self.assertEqual(c.remote(c.TAGS + rc.version)[c.TAGS + rc.version], first)
        c.git("checkout", "-q", "--detach", first)
        candidate = self.exercise_pack(first, "RC", rc.version)
        rc.version = "v1.0.0-rc2"
        with self.assertRaises(ValueError):
            c.promote(rc)
        rc.sha = second
        c.promote(rc)
        self.assertEqual(c.remote(c.TAGS + "v1.0.0-rc1")[c.TAGS + "v1.0.0-rc1"], first)
        c.git("checkout", "-q", "--detach", second)
        self.exercise_pack(second, "live", "v1.0.0-live1")
        c.git("checkout", "-q", "--detach", self.base)
        stable = self.exercise_pack(self.base, "main", "v1.0.0")
        check = argparse.Namespace(candidate=candidate, stable=stable)
        if c.PROFILE in ("html", "metadata", "lua"):
            c.compare(check)
        else:
            with self.assertRaisesRegex(ValueError, "Review changed files"):
                c.compare(check)
        reset = self.integrate([])
        self.assertEqual(c.git("diff", "--name-only", self.base, reset), "")

    def exercise_pack(self, sha, channel, version):
        notes = self.root / "notes"
        notes.write_text("Fixture changes")
        args = argparse.Namespace(channel=channel, version=version, notes=notes,
                                  output=self.root, stage=None, receipt=None,
                                  script=self.script, installed=None, sha=sha)
        if c.PROFILE not in ("html", "lua", "metadata"):
            args.stage = self.root / ("stage-" + channel)
            args.receipt = self.root / (channel + ".json")
            roots = {"dual": ["P180", "P1HH"], "standalone": ["Su-30SA"]}
            for root in roots.get(c.PROFILE, ["Module"]):
                folder = args.stage / root
                folder.mkdir(parents=True)
                entry = folder / "entry.lua"
                entry.write_text('version = "' + version[1:] + '"')
            c.inventory(args)
            before = entry.read_bytes()
            entry.write_bytes(b"unexpected")
            with self.assertRaises(ValueError):
                c.pack(args)
            entry.write_bytes(before)
        Path("dirty").touch()
        with self.assertRaises(ValueError):
            c.pack(args)
        Path("dirty").unlink()
        c.pack(args)
        result = self.root / (c.PROJECT + "-" + version)
        report = json.loads((result / "manifest.json").read_text())
        self.assertEqual(sha, report["source"])
        with ZipFile(next(result.glob("*.zip"))) as archive:
            self.assertEqual(sorted(report["files"]), sorted(archive.namelist()))
        with self.assertRaises(FileExistsError):
            c.pack(args)
        return result / "manifest.json"

    def test_exclusions(self):
        for path in ("../bad", "a/b.log", "a/.git/config", "a/Hooks/b", "C:/bad"):
            with self.assertRaises(ValueError):
                c.safe(path)


if __name__ == "__main__":
    unittest.main()
