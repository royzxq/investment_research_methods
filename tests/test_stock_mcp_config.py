"""Project approval policy, without launching an MCP server or querying markets."""
from pathlib import Path
import unittest

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib


class StockMCPConfigTests(unittest.TestCase):
    def test_only_announcements_have_a_project_approval_override(self):
        config = Path(__file__).resolve().parents[1] / '.codex/config.toml'
        server = tomllib.loads(config.read_text())['mcp_servers']['stock_analysis']
        self.assertCountEqual(server['enabled_tools'], ['get_announcements', 'get_etf_details'])
        self.assertNotIn('default_tools_approval_mode', server)
        self.assertEqual(server['tools'], {'get_announcements': {'approval_mode': 'approve'}})
        self.assertFalse(server.get('env_vars') or server.get('env'))
        self.assertEqual(server['command'], '/bin/sh')
        self.assertEqual(server['args'][0], '-c')
        self.assertIn('stock-analysis-0.2.11/bin', server['args'][1])
        self.assertTrue(server['args'][1].endswith('exec "$bin/python" -I -B "$bin/stock-analysis-mcp"'))
