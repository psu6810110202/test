import unittest
import sys
from unittest.mock import MagicMock

# --- Kivy Stubbing for testing ---
sys.modules['kivy'] = MagicMock()
sys.modules['kivy.uix'] = MagicMock()
sys.modules['kivy.uix.widget'] = MagicMock()
sys.modules['kivy.graphics'] = MagicMock()
sys.modules['kivy.animation'] = MagicMock()
sys.modules['kivy.clock'] = MagicMock()

sys.modules['data'] = MagicMock()
sys.modules['data.settings'] = MagicMock()
sys.modules['data.settings'].TILE_SIZE = 16
sys.modules['data.settings'].PLAYER_START_X = 100
sys.modules['data.settings'].PLAYER_START_Y = 100
sys.modules['data.settings'].MAP_FILE = "map.tmj"

sys.modules['data.chat'] = MagicMock()
sys.modules['data.chat'].REAPER_DEATH_QUOTES = ["Oh dear.", "Again?"]

from managers.game_logic import GameplayManager

class MockEnemy:
    def __init__(self, _id, px, py):
        self.id = _id
        self.logic_pos = (px, py)
        self.is_stunned = False

    def stun(self, duration=3.0):
        self.is_stunned = True

class TestGameplayManager(unittest.TestCase):

    def setUp(self):
        self.mock_game = MagicMock()
        self.mock_game.death_count = 0
        self.mock_game.player.logic_pos = (50, 50)
        self.mock_game.enemies = []
        
        self.manager = GameplayManager(self.mock_game)

    def test_respawn_increments_death_count(self):
        # Action
        self.manager.respawn_at_reaper()

        # Assert
        self.assertEqual(self.mock_game.death_count, 1)

    def test_respawn_triggers_succumb_ending(self):
        # Arrange
        self.mock_game.death_count = 2

        # Action
        self.manager.respawn_at_reaper()

        # Assert
        self.assertEqual(self.mock_game.death_count, 3)
        self.mock_game.cutscene_manager.start_succumb_ending.assert_called_once()

    def test_use_stun_item_stuns_enemies_in_range(self):
        # Arrange
        enemy1 = MockEnemy("E1", 40, 40) # Close (approx 14 px)
        enemy2 = MockEnemy("E2", 300, 300) # Far
        self.mock_game.enemies = [enemy1, enemy2]
        self.mock_game.player.logic_pos = (50, 50)

        # Action
        self.manager.use_stun_item()

        # Assert
        self.assertTrue(enemy1.is_stunned)
        self.assertFalse(enemy2.is_stunned)
        self.assertEqual(self.mock_game.stun_cooldown, 15.0)

    def test_use_stun_item_plays_visual_and_sound(self):
        # Arrange
        enemy1 = MockEnemy("E1", 40, 40) # Close
        self.mock_game.enemies = [enemy1]
        
        # Action
        self.manager.use_stun_item()

        # Assert
        self.mock_game.shock_sound.play.assert_called_once()
        self.assertTrue(self.mock_game.canvas.after.__enter__.called)

if __name__ == '__main__':
    unittest.main()
