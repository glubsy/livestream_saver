import re
from configparser import ConfigParser
from unittest import TestCase
from unittest.mock import Mock, patch

from livestream_saver.download import YoutubeLiveStream
from livestream_saver.livestream_saver import _get_target_params


class TestMonitorRegexFilters(TestCase):
    def test_title_only_filter_ignores_description_and_combines_with_other_filters(self):
        stream = YoutubeLiveStream.__new__(YoutubeLiveStream)
        stream._initial_metadata = None
        stream._title = "Live High-Definition Views from the International Space Station"
        stream._description = "NASA live stream"
        stream.log = Mock()
        stream.allow_regex = re.compile("NASA")
        stream.block_regex = None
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
