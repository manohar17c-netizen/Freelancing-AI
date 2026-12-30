import io
import json
import os
import sys
import unittest
import urllib.error
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import resumes


class AIFeedbackTest(unittest.TestCase):
    def test_claude_response(self):
        response = io.BytesIO(json.dumps({"content": [{"type": "text", "text": '{"questions":["Example?"]}'}]}).encode())
        with patch.dict(os.environ, {"NEXCRUIT_AI_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "placeholder"}), \
             patch('urllib.request.urlopen', return_value=response):
            self.assertEqual(resumes.generate_json('Test', {}), {"questions": ["Example?"]})

    def test_provider_failures_are_explained(self):
        for status, body, expected in [(400, '{"error":{"message":"Credit balance is too low"}}', 'credits'),
                                       (401, '{}', '401'), (404, '{}', '404'), (429, '{}', '429'),
                                       (529, '{}', '529')]:
            error = urllib.error.HTTPError('https://example.invalid', status, 'error', {}, io.BytesIO(body.encode()))
            with self.subTest(status=status), patch.dict(os.environ, {
                'NEXCRUIT_AI_PROVIDER': 'anthropic', 'ANTHROPIC_API_KEY': 'placeholder'
            }), patch('urllib.request.urlopen', side_effect=error):
                with self.assertRaisesRegex(ValueError, expected):
                    resumes.generate_json('Test', {})

    def test_network_and_response_failures(self):
        with patch.dict(os.environ, {"NEXCRUIT_AI_PROVIDER": "anthropic", "ANTHROPIC_API_KEY": "placeholder"}):
            with patch('urllib.request.urlopen', side_effect=urllib.error.URLError('offline')):
                with self.assertRaisesRegex(ValueError, 'could not be reached'):
                    resumes.generate_json('Test', {})
            with patch('urllib.request.urlopen', return_value=io.BytesIO(b'not json')):
                with self.assertRaisesRegex(ValueError, 'unexpected response'):
                    resumes.generate_json('Test', {})


if __name__ == '__main__':
    unittest.main()
