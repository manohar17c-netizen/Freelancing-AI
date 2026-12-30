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

    def test_gemini_uses_only_generic_role_skills(self):
        env = {'NEXCRUIT_AI_PROVIDER': 'gemini', 'GEMINI_API_KEY': 'placeholder',
               'NEXCRUIT_AI_MODEL': 'gemini-3.1-flash-lite'}
        response = io.BytesIO(json.dumps({'candidates': [{'content': {'parts': [
            {'text': '{"questions":["How would you use SQL?"]}'}]}}]}).encode())
        with patch.dict(os.environ, env), patch('urllib.request.urlopen', return_value=response) as call:
            questions = resumes.ai_questions({'gaps': ['personal detail'], 'matched': []},
                                             'Confidential goal', 'SQL:5, Private project:2')
            self.assertEqual(questions, ['How would you use SQL?'])
            body = json.loads(call.call_args.args[0].data)
            sent = json.dumps(body)
            self.assertIn('sql', sent)
            self.assertNotIn('personal detail', sent)
            self.assertNotIn('Confidential goal', sent)
            self.assertNotIn('Private project', sent)
            with self.assertRaisesRegex(ValueError, 'Resume text is not sent'):
                resumes.ai_review('SQL:5', 'private resume', '')


if __name__ == '__main__':
    unittest.main()
