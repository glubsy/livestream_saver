import re
from configparser import ConfigParser, ExtendedInterpolation
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock, patch

from livestream_saver.download import YoutubeLiveStream
from livestream_saver.livestream_saver import _get_hook_from_config, _get_target_params, _reject_legacy_monitor_regex


class TestMonitorRegexFilters(TestCase):
    def test_title_only_filter_ignores_description_and_combines_with_other_filters(self):
        stream = YoutubeLiveStream.__new__(YoutubeLiveStream)
        stream._initial_metadata = None
        stream._title = "Live High-Definition Views from the International Space Station"
        stream._description = "NASA live stream"
        stream.log = Mock()
        stream.allow_title_regex = re.compile(r"^Live High-Definition Views")
        stream.block_title_regex = None
        stream.allow_description_regex = re.compile("NASA")
        stream.block_description_regex = None
        self.assertTrue(stream.is_download_wanted())
        stream._title = "Live Video from the International Space Station"
        stream._description = "NASA Live High-Definition Views"
        self.assertFalse(stream.is_download_wanted())
        stream._title = "Live High-Definition Views from the International Space Station"
        stream.block_title_regex = re.compile("High-Definition")
        self.assertFalse(stream.is_download_wanted())
        stream.block_title_regex = None
        stream.allow_description_regex = re.compile("space station")
        self.assertFalse(stream.is_download_wanted())
        stream.allow_description_regex = None
        stream.block_description_regex = re.compile("NASA")
        self.assertFalse(stream.is_download_wanted())

    @patch("livestream_saver.livestream_saver.get_hooks_for_section", return_value={})
    def test_channel_title_filter_overrides_and_clears_monitor_defaults(self, _hooks):
        config = ConfigParser()
        config.read_dict({
            "monitor": {
                "scan_delay": "1", "skip_download": "false",
                "ignore_quality_change": "false", "allow_title_regex": "^default",
                "block_title_regex": "default block",
                "allow_description_regex": "default description",
            },
            "monitor NASA": {
                "URL": "https://youtube.com/@NASA",
                "allow_title_regex": "^Live High-Definition Views",
                "block_title_regex": "''",
                "allow_description_regex": "NASA",
                "block_description_regex": "excluded",
            },
        })
        params = _get_target_params(config, {}, "monitor", "NASA")
        self.assertTrue(params["filters"]["allow_title_regex"].search("live high-definition views"))
        self.assertIsNone(params["filters"]["block_title_regex"])
        self.assertTrue(params["filters"]["allow_description_regex"].search("nasa"))
        self.assertTrue(params["filters"]["block_description_regex"].search("excluded"))

    def test_legacy_monitor_filters_require_migration_but_empty_values_are_allowed(self):
        config = ConfigParser()
        config.read_dict({"monitor": {"allow_regex": "''", "block_regex": '""'},
                          "monitor NASA": {"allow_regex": "^Live"}})
        _reject_legacy_monitor_regex(config, "monitor")
        with self.assertRaisesRegex(ValueError, "allow_title_regex.*allow_description_regex"):
            _reject_legacy_monitor_regex(config, "monitor NASA")
        config.set("monitor", "block_regex", "blocked")
        with self.assertRaisesRegex(ValueError, "block_title_regex.*block_description_regex"):
            _reject_legacy_monitor_regex(config, "monitor")

    def test_example_hook_patterns_resolve_without_monitor_regex_options(self):
        config = ConfigParser(interpolation=ExtendedInterpolation())
        config.read(Path(__file__).resolve().parent.parent / "config/livestream_saver.cfg")
        self.assertEqual(config.get("monitor", "on_download_initiated_command_allow_title_regex"), "")
        self.assertEqual(config.get("monitor", "on_video_detected_command_allow_title_regex"),
                         config.get("common", "hook_allow_title_regex"))
        self.assertEqual(config.get("monitor", "on_download_started_command_allow_description_regex"),
                         config.get("common", "hook_allow_description_regex"))

    @patch("livestream_saver.hooks.Popen")
    def test_command_hook_applies_independent_title_and_description_filters(self, popen):
        config = ConfigParser(converters={"list": str.split})
        config.read_dict({"monitor": {
            "on_video_detected_command": "echo test",
            "on_video_detected_command_enabled": "true",
            "on_video_detected_command_allow_title_regex": "^Live Views",
            "on_video_detected_command_block_description_regex": "test stream",
        }})
        hook = _get_hook_from_config(config, "monitor", "on_video_detected")
        self.assertIsNotNone(hook)
        hook.spawn_subprocess({"title": "Live Views", "description": "NASA"})
        self.assertEqual(popen.call_count, 1)
        hook.spawn_subprocess({"title": "Other", "description": "Live Views"})
        hook.spawn_subprocess({"title": "Live Views", "description": "test stream"})
        self.assertEqual(popen.call_count, 1)

    def test_webhook_field_filters_and_legacy_combined_filter(self):
        config = ConfigParser()
        config.read_dict({"monitor": {
            "on_video_detected_webhook": '{"text": "ok"}',
            "on_video_detected_webhook_url": "https://example.com",
            "on_video_detected_webhook_enabled": "true",
            "on_video_detected_webhook_allow_regex": "NASA",
            "on_video_detected_webhook_allow_title_regex": "^Live Views",
            "on_video_detected_webhook_block_description_regex": "blocked",
        }})
        hook = _get_hook_from_config(config, "monitor", "on_video_detected", "_webhook")
        self.assertIsNotNone(hook.get({"title": "Live Views", "description": "NASA"}))
        self.assertIsNone(hook.get({"title": "Live Views", "description": "NASA blocked"}))
        self.assertIsNone(hook.get({"title": "Live Views", "description": "other"}))
