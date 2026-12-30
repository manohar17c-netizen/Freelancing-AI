import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hiring import SCHEMA, hiring_action
from sample_data import SAMPLE_SCHEMA, profiles, seed_profiles


class SampleProfilesTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA + SAMPLE_SCHEMA)
        self.db.executemany('INSERT INTO user_roles VALUES(?,?)',
                            [('expert', 'hiring expert'), ('candidate', 'job seeker')])
        seed_profiles(self.db)
        self.addCleanup(self.db.close)

    def test_library_and_repeatable_seed(self):
        seed_profiles(self.db)
        self.assertEqual(len(profiles()), 104)
        status, result, _ = hiring_action(self.db, 'expert', 'sample-library', {})
        self.assertEqual(status, 200)
        self.assertEqual(sum(p['kind'] == 'job seeker' for p in result['profiles']), 100)
        self.assertEqual(len(result['profiles']), 104)

    def test_practice_round_and_individual_add(self):
        self.assertEqual(hiring_action(self.db, 'candidate', 'sample-round', {})[0], 403)
        self.assertEqual(hiring_action(self.db, 'expert', 'sample-round', {})[0], 200)
        self.assertEqual(hiring_action(self.db, 'expert', 'sample-round', {})[0], 409)
        self.assertEqual(self.db.execute('SELECT count(*) FROM applications').fetchone()[0], 6)
        job = self.db.execute('SELECT id FROM jobs ORDER BY id LIMIT 1').fetchone()[0]
        self.assertEqual(hiring_action(self.db, 'expert', 'sample-add',
                                       {'job': job, 'profile': 'candidate-024'})[0], 200)
        self.assertEqual(hiring_action(self.db, 'expert', 'sample-add',
                                       {'job': job, 'profile': 'candidate-024'})[0], 409)
        _, result, _ = hiring_action(self.db, 'expert', 'hiring', {})
        self.assertEqual(len(result['applications']), 7)
        self.assertIn('brief', result['applications'][0])


if __name__ == '__main__':
    unittest.main()
