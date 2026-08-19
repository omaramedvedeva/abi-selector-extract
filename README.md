# abi-selector-extract

`abi-selector-extract` reads an ABI JSON file and prints 4-byte function selectors and 32-byte event topics. It uses only the Python standard library.

## Quick start

```sh
python -m abiextract token.abi.json --selectors
```

Example `token.abi.json`:

```json
[
  {"type": "function", "name": "transfer", "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}]},
  {"type": "event", "name": "Transfer", "inputs": [{"name": "from", "type": "address", "indexed": true}, {"name": "to", "type": "address", "indexed": true}, {"name": "amount", "type": "uint256", "indexed": false}]}
]
```

Output:

```text
function 0xa9059cbb  transfer(address,uint256)
event    0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef  Transfer(address,address,uint256)
```

## Options

| Flag | Description |
| --- | --- |
| `--selectors` | Print function selectors only. |
| `--events` | Print event topics only. |
| `--json` | Emit a JSON array instead of a table. |
| `--version` | Show the package version. |

If neither `--selectors` nor `--events` is passed, both kinds are printed.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Extraction completed. |
| `2` | The ABI file could not be read, parsed, or understood. |

## How it works

Function selectors are the first four bytes of Keccak-256 over the canonical signature. Event topics are the full 32-byte Keccak-256 hash. Tuple types are expanded from their `components` before hashing.

## Development

Run the test suite with:

```sh
python -m unittest discover -s tests -v
```

No dependencies are required beyond Python 3.10 or newer.
