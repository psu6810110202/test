import unittest
import sys
from unittest.mock import MagicMock

# --- Kivy Stubbing for testing ---
class MockKivy:
    pass

sys.modules['kivy'] = MagicMock()
sys.modules['kivy.uix'] = MagicMock()
sys.modules['kivy.uix.label'] = MagicMock()
sys.modules['kivy.graphics'] = MagicMock()
sys.modules['kivy.clock'] = MagicMock()
sys.modules['kivy.animation'] = MagicMock()
sys.modules['kivy.core'] = MagicMock()
sys.modules['kivy.core.window'] = MagicMock()
sys.modules['data'] = MagicMock()
sys.modules['data.settings'] = MagicMock()

# Now we can safely import our manager
from managers.quest import QuestManager, QuestData

class TestQuestManager(unittest.TestCase):

    def setUp(self):
        self.mock_game = MagicMock()
        self.manager = QuestManager(self.mock_game)

    def test_start_quest_creates_new_quest(self):
        # Action
        self.manager.start_quest("find_key", "Find the lost key", target=1, show_notif=False)

        # Assert
        self.assertIn("find_key", self.manager.active_quests)
        quest = self.manager.active_quests["find_key"]
        self.assertEqual(quest.name, "Find the lost key")
        self.assertEqual(quest.target_count, 1)
        self.assertEqual(quest.current_count, 0)
        self.assertTrue(quest.is_active)

    def test_update_quest_progress_increments_count(self):
        # Arrange
        self.manager.start_quest("collect_coins", "Collect Coins", target=3, show_notif=False)
        
        # Action
        self.manager.update_quest_progress("collect_coins", 1)

        # Assert
        quest = self.manager.active_quests["collect_coins"]
        self.assertEqual(quest.current_count, 1)
        self.assertTrue(quest.is_active)

    def test_update_quest_progress_completes_quest(self):
        # Arrange
        self.manager.start_quest("collect_coins", "Collect Coins", target=3, show_notif=False)
        
        # Action
        self.manager.update_quest_progress("collect_coins", 3)

        # Assert
        quest = self.manager.active_quests["collect_coins"]
        self.assertEqual(quest.current_count, 3)
        self.assertFalse(quest.is_active) # Should complete
        self.assertTrue(quest.completed_sidebar)

    def test_update_quest_progress_cap_at_target(self):
        # Arrange
        self.manager.start_quest("collect_coins", "Collect Coins", target=3, show_notif=False)
        
        # Action
        self.manager.update_quest_progress("collect_coins", 5)

        # Assert
        quest = self.manager.active_quests["collect_coins"]
        self.assertEqual(quest.current_count, 3) 

    def test_to_dict_serialization(self):
        # Arrange
        self.manager.start_quest("test", "Test Quest", target=2, show_notif=False)
        self.manager.active_quests["test"].current_count = 1

        # Action
        data = self.manager.to_dict()

        # Assert
        self.assertIn("test", data)
        self.assertEqual(data["test"]["name"], "Test Quest")
        self.assertEqual(data["test"]["current_count"], 1)
        self.assertEqual(data["test"]["target_count"], 2)
        self.assertTrue(data["test"]["is_active"])

    def test_from_dict_deserialization(self):
        # Arrange
        data = {
            "loaded_quest": {
                "name": "Loaded Quest",
                "current_count": 2,
                "target_count": 5,
                "is_active": True
            }
        }

        # Action
        self.manager.from_dict(data)

        # Assert
        self.assertIn("loaded_quest", self.manager.active_quests)
        q = self.manager.active_quests["loaded_quest"]
        self.assertEqual(q.name, "Loaded Quest")
        self.assertEqual(q.current_count, 2)
        self.assertEqual(q.target_count, 5)

if __name__ == '__main__':
    unittest.main()
