import unittest
import sys
from unittest.mock import MagicMock

# --- Stubs for data module ---
sys.modules['data'] = MagicMock()
sys.modules['data.chat'] = MagicMock()
sys.modules['data.chat'].WARNING_DIALOGUE = "warning"
sys.modules['data.chat'].WARNING_CHOICES = ["ok"]
sys.modules['data.chat'].TUTORIAL_DIALOGUE = "tut"
sys.modules['data.chat'].SEARCH_DIALOGUES_HOME = []
sys.modules['data.chat'].UNDERGROUND_STRINGS = {}

sys.modules['data.settings'] = MagicMock()
sys.modules['data.settings'].ENEMY_DETECTION_RADIUS = 100
sys.modules['data.settings'].TILE_SIZE = 16
sys.modules['data.settings'].MAP_FILE = ""
sys.modules['data.settings'].HOME_EAT_POS = (0,0)
sys.modules['data.settings'].EMPTY_SPOT_HOME = (0,0)

sys.modules['kivy'] = MagicMock()
sys.modules['kivy.clock'] = MagicMock()

from managers.story import StoryManager, STORY_CONFIG

class TestStoryManager(unittest.TestCase):

    def setUp(self):
        self.mock_game = MagicMock()
        self.mock_game.current_day = 1
        self.manager = StoryManager(self.mock_game)

    def test_get_config_returns_correct_day(self):
        # Action
        config = self.manager.get_config()

        # Assert
        self.assertEqual(config["name"], "Day 1")
        self.assertEqual(config["visible_npcs"], [0])

    def test_get_config_handles_invalid_day(self):
        # Arrange
        self.mock_game.current_day = 99

        # Action
        config = self.manager.get_config()

        # Assert
        self.assertEqual(config, {})

    def test_is_npc_visible_day_1(self):
        # Arrange
        self.mock_game.current_day = 1

        # Assert
        self.assertTrue(self.manager.is_npc_visible(0))
        self.assertFalse(self.manager.is_npc_visible(1))
        self.assertFalse(self.manager.is_npc_visible(2))

    def test_is_npc_visible_day_2(self):
        # Arrange
        self.mock_game.current_day = 2

        # Assert
        self.assertFalse(self.manager.is_npc_visible(0))
        self.assertTrue(self.manager.is_npc_visible(1))

    def test_update_checks_warning_triggers(self):
        # Arrange
        self.mock_game.warning_dismissed = False
        self.mock_game.player.logic_pos = (656, 100) # Should hit trigger for day 1
        
        # Action
        self.manager.update(0.1)

        # Assert
        self.assertTrue(self.mock_game.warning_triggered)
        self.mock_game.show_dialogue_above_reaper.assert_called_once()

    def test_update_ignores_warning_if_dismissed(self):
        # Arrange
        self.mock_game.warning_dismissed = True
        self.mock_game.player.logic_pos = (656, 100) # Even though position matches
        self.mock_game.warning_triggered = False

        # Action
        self.manager.update(0.1)

        # Assert
        self.assertFalse(self.mock_game.warning_triggered)
        self.mock_game.show_dialogue_above_reaper.assert_not_called()

if __name__ == '__main__':
    unittest.main()
