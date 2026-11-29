import json
from io import BytesIO
from pathlib import Path
import unittest
from unittest.mock import patch

from lib import media_tasks


class TaskResults(unittest.TestCase):
    def test_api_shapes_and_markdown(self):
        url = 'https://example.com/media/item (1).png?x=y'
        for name, (_, kind, field) in media_tasks.SERVICES.items():
            with self.subTest(service=name):
                row = {field: url}
                result = {'task_id': 'example', 'data': [row, row]}
                if name == 'seedance':
                    result['data'] = {'content': row}
                if name == 'kling':
                    result.update(row)
                if name == 'happyhorse':
                    row['state'] = 'succeeded'
                if name == 'midjourney':
                    result.update(row, success=True, progress=100)
                if name == 'wan':
                    result.update(row, success=True, state='completed')
                self.assertEqual(media_tasks.media_links(name, 'example', {'id': 'example', 'response': result}), [url])
                link = media_tasks.markdown(name, 0, url)
                self.assertIn('item%20(1).png'.replace('(', '%28').replace(')', '%29'), link)
                self.assertEqual(link.startswith('!'), kind == 'image')

    def test_task_identity_and_network_urls(self):
        for record in ({'id': 'other'}, {'id': 'id', 'response': {'task_id': 'other'}},
                       {'id': 'id', 'response': {'data': [{'image_url': 'file:///local'}]}},
                       {'id': 'id', 'response': {'data': [{'b64_json': 'encoded'}]}}):
            with self.subTest(record=record), self.assertRaises(ValueError):
                media_tasks.media_links('seedream', 'id', record)

    def test_retrieve_request_stays_on_service(self):
        class Response(BytesIO):
            status = 200
        with patch('lib.media_tasks.http.client.HTTPSConnection') as connect:
            client = connect.return_value
            client.getresponse.return_value = Response(b'{"id":"owned"}')
            self.assertEqual(media_tasks.retrieve('suno', 'owned', 'fixture'), {'id': 'owned'})
            connect.assert_called_once_with('api.acedata.cloud', timeout=25)
            method, path, body, headers = client.request.call_args.args
            self.assertEqual((method, path), ('POST', '/suno/tasks'))
            self.assertEqual(json.loads(body), {'action': 'retrieve', 'id': 'owned'})
            self.assertEqual(headers['Authorization'], 'Bearer fixture')
            client.close.assert_called_once()

    def test_new_services_only_return_completed_assets(self):
        image = 'https://example.com/grid.png'
        raw_image = 'https://example.com/original.png'
        video = 'https://example.com/film.mp4'
        preview = 'https://example.com/preview.mp4'
        results = (
            ('happyhorse', {'data': [{'video_url': preview, 'state': 'processing'},
                                     {'video_url': video, 'state': 'succeeded'}]}, [video]),
            ('midjourney', {'success': True, 'progress': 100, 'image_url': image,
                            'raw_image_url': raw_image}, [raw_image]),
            ('midjourney', {'success': True, 'progress': 100, 'image_url': image,
                            'raw_image_url': 'https://user@example.com/invalid'}, [image]),
            ('wan', {'success': True, 'state': 'completed', 'video_url': video}, [video]),
        )
        for service, result, expected in results:
            with self.subTest(service=service, result=result):
                record = {'id': 'id', 'response': result}
                self.assertEqual(media_tasks.media_links(service, 'id', record), expected)
        unfinished = (
            ('happyhorse', {'data': [{'video_url': preview, 'state': 'failed'}]}),
            ('midjourney', {'success': True, 'progress': 75, 'image_url': image}),
            ('wan', {'success': True, 'state': 'processing', 'video_url': preview}),
        )
        for service, result in unfinished:
            with self.subTest(service=service), self.assertRaises(ValueError):
                media_tasks.media_links(service, 'id', {'id': 'id', 'response': result})

    def test_command_palette_lists_each_product_once_and_keeps_generic_entry(self):
        root = Path(__file__).resolve().parents[1]
        entries = json.loads((root / 'Default.sublime-commands').read_text())
        insert = [entry for entry in entries if entry['command'] == 'ace_media_insert_task']
        self.assertEqual(sum('args' not in entry for entry in insert), 1)
        dedicated = [entry for entry in insert if 'args' in entry]
        self.assertCountEqual([entry['args']['service'] for entry in dedicated], media_tasks.SERVICES.keys())
        for entry in dedicated:
            key = entry['args']['service']
            self.assertIn(media_tasks.SERVICES[key][0], entry['caption'])
            self.assertEqual((root / 'icons' / (key + '.png')).read_bytes()[:8], b'\x89PNG\r\n\x1a\n')
