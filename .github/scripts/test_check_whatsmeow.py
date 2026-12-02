import io
import unittest

from check_whatsmeow import check, write_candidate


class WhatsmeowCheckTests(unittest.TestCase):
    pinned = "v0.0.0-20260718134955-fac667d55293"
    latest = "v0.0.0-20261130232652-189ca997a8a8"

    def test_reports_newer_pseudo_version(self):
        self.assertEqual(check(self.pinned, self.latest), "update available")

    def test_reports_matching_version(self):
        self.assertEqual(check(self.pinned, self.pinned), "up to date")

    def test_does_not_recommend_downgrade(self):
        self.assertEqual(check(self.latest, self.pinned), "pinned version is newer")

    def test_stable_release_supersedes_prerelease(self):
        self.assertEqual(check("v1.2.3-rc.2", "v1.2.3"), "update available")

    def test_prerelease_numbers_are_compared_numerically(self):
        self.assertEqual(check("v1.2.3-rc.2", "v1.2.3-rc.10"), "update available")

    def test_rejects_invalid_candidate(self):
        with self.assertRaises(ValueError):
            check(self.pinned, "latest")

    def test_exports_only_a_newer_candidate(self):
        output = io.StringIO()
        write_candidate(self.latest, self.pinned, output)
        write_candidate(self.pinned, self.pinned, output)
        self.assertEqual(output.getvalue(), "")
        write_candidate(self.pinned, self.latest, output)
        self.assertEqual(output.getvalue(), f"candidate={self.latest}\n")
