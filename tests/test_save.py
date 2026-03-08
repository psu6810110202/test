import unittest
import sys
import json
import os
from unittest.mock import MagicMock, mock_open, patch

# --- Stubs for UI module ---
sys.modules['kivy'] = MagicMock()
sys.modules['kivy.core.window'] = MagicMock()
sys.modules['ui'] = MagicMock()
sys.modules['ui.load'] = MagicMock()
sys.modules['ui.load'].SaveLoadScreen = MagicMock()

from managers.save import SaveManager

class TestSaveManager(unittest.TestCase):

    def setUp(self):
        self.mock_game = MagicMock()
        self.mock_game.current_day = 1
        self.mock_game.game_map.filename = "test_map.tmj"
        self.mock_game.player.logic_pos = (100, 200)
        self.mock_game.heart_ui.current_health = 3
        self.mock_game.play_time = 120
        self.mock_game.quest_success_count = 1
        self.mock_game.quest_item_fail = False
        self.mock_game.death_count = 0
        self.mock_game.warning_dismissed = False
        self.mock_game.has_received_blue_stone = True
        self.mock_game.has_received_lantern = False
        self.mock_game.tutorial_triggered = True
        self.mock_game.destroyed_enemies = ["enemy1"]
        self.mock_game.enemies = []
        self.mock_game.collected_stars = [(10, 10)]

        # Mock quest manager
        self.mock_game.quest_manager.to_dict.return_value = {
            "doll_parts": {"name": "Collect parts", "current_count": 0, "target_count": 3, "is_active": True},
            "find_food": {"name": "Find food", "current_count": 1, "target_count": 1, "is_active": True},
            "unrelated_quest": {"name": "Should not save", "current_count": 0, "target_count": 1, "is_active": False}
        }

        self.manager = SaveManager(self.mock_game)

    @patch('os.path.exists', return_value=True)
    def test_on_save_confirmed_filters_quests(self, mock_exists):
        # We don't want to actually write a file, so we mock open
        with patch('builtins.open', mock_open()) as mocked_file:
            self.manager.on_save_confirmed(slot_id=1)
            
            # Since open was called, let's look at what was written
            # json.dump calls write() several times, so we check the arguments
            handle = mocked_file()
            written_data = "".join(call.args[0] for call in handle.write.call_args_list)
            
            if written_data: # In python 3.x, json.dump writes directly
                parsed_json = json.loads(written_data)

                # Assert Core Data
                self.assertEqual(parsed_json["day"], 1)
                self.assertEqual(parsed_json["current_map"], "test_map.tmj")
                self.assertEqual(parsed_json["heart"], 3)
                self.assertEqual(parsed_json["destroyed_enemies"], ["enemy1"])

                # Assert Quests (Should only contain doll_parts and find_food for Day 1)
                quests = parsed_json["quests"]
                self.assertIn("doll_parts", quests)
                self.assertIn("find_food", quests)
                self.assertNotIn("unrelated_quest", quests)

    @patch('os.path.exists', return_value=True)
    def test_on_save_confirmed_creates_directories(self, mock_exists):
        # Setup mock to return False to trigger os.makedirs
        mock_exists.return_value = False
        
        with patch('os.makedirs') as mock_makedirs:
            with patch('builtins.open', mock_open()):
                self.manager.on_save_confirmed(slot_id=2)
                
                # Assert directory creation
                mock_makedirs.assert_called_with('saves')
    
    @patch('os.path.exists')
    @patch('os.listdir', return_value=['slot_1.json', 'slot_2.json'])
    @patch('os.path.getmtime')
    def test_get_latest_save_returns_correct_file(self, mock_mtime, mock_listdir, mock_exists):
        mock_exists.return_value = True
        
        # Make slot_2 newest by making its simulated mtime higher
        def mtime_side_effect(filepath):
            if 'slot_1.json' in filepath: return 100
            if 'slot_2.json' in filepath: return 200
            return 0
        mock_mtime.side_effect = mtime_side_effect
        
        mock_json_data = '{"day": 2, "heart": 2}'
        with patch('builtins.open', mock_open(read_data=mock_json_data)) as m_file:
            data = self.manager.get_latest_save_data()
            
            self.assertEqual(data["day"], 2)
            # Ensure it opened the correct file
            m_file.assert_called_with('saves\\slot_2.json' if os.name == 'nt' else 'saves/slot_2.json', 'r')

if __name__ == '__main__':
    unittest.main()
