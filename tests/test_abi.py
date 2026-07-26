import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from abiextract.abi import canonical_type, extract, load_abi
from abiextract.cli import main
from abiextract.keccak import keccak_256

ABI = [
    {'type': 'function', 'name': 'transfer', 'inputs': [{'name': 'to', 'type': 'address'}, {'name': 'amount', 'type': 'uint256'}]},
    {'type': 'event', 'name': 'Transfer', 'inputs': [{'name': 'from', 'type': 'address', 'indexed': True}, {'name': 'to', 'type': 'address', 'indexed': True}, {'name': 'amount', 'type': 'uint256', 'indexed': False}]},
]

class KeccakTest(unittest.TestCase):
    def test_transfer_selector(self):
        digest = keccak_256(b'transfer(address,uint256)')
        self.assertEqual(digest[:4].hex(), 'a9059cbb')

    def test_transfer_event_topic(self):
        digest = keccak_256(b'Transfer(address,address,uint256)')
        self.assertEqual(digest.hex(), 'ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef')

class AbiTest(unittest.TestCase):
    def test_extract_transfer_rows(self):
        rows = extract(ABI)
        self.assertEqual([row['kind'] for row in rows], ['event', 'function'])
        self.assertEqual(rows[0]['hash'], '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef')
        self.assertEqual(rows[1]['hash'], '0xa9059cbb')
        self.assertEqual(rows[1]['signature'], 'transfer(address,uint256)')

    def test_tuple_array_type(self):
        param = {'type': 'tuple[]', 'components': [{'type': 'address'}, {'type': 'uint256'}]}
        self.assertEqual(canonical_type(param), '(address,uint256)[]')

    def test_load_wrapped_abi(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.abi.json'
            path.write_text(json.dumps({'abi': ABI}), encoding='utf-8')
            self.assertEqual(len(load_abi(path)), 2)

    def test_rejects_non_array(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.json'
            path.write_text('{}', encoding='utf-8')
            with self.assertRaises(ValueError):
                load_abi(path)

class CliTest(unittest.TestCase):
    def test_selectors_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'token.abi.json'
            path.write_text(json.dumps(ABI), encoding='utf-8')
            out = StringIO()
            with redirect_stdout(out):
                code = main([str(path), '--selectors'])
            self.assertEqual(code, 0)
            self.assertIn('0xa9059cbb', out.getvalue())
            self.assertNotIn('0xddf252ad', out.getvalue())

    def test_missing_file_returns_two(self):
        err = StringIO()
        with redirect_stderr(err):
            code = main(['/path/that/does/not/exist.json'])
        self.assertEqual(code, 2)
        self.assertIn('abiextract:', err.getvalue())
