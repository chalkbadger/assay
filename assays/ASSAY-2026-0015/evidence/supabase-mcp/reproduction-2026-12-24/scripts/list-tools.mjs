// Lists the tools a Supabase MCP server offers, over stdio or Streamable HTTP.
// Usage: node list-tools.mjs stdio [extra flags...] | node list-tools.mjs http <url> [bearer]
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';

const [mode, ...rest] = process.argv.slice(2);
let transport;
if (mode === 'stdio') {
  transport = new StdioClientTransport({
    command: './node_modules/.bin/mcp-server-supabase',
    args: rest,
    env: { ...process.env, SUPABASE_ACCESS_TOKEN: 'sbp_test_not_a_real_token' },
  });
} else {
  const [url, bearer] = rest;
  transport = new StreamableHTTPClientTransport(new URL(url), bearer ? { requestInit: { headers: { Authorization: 'Bearer ' + bearer } } } : {});
}
const client = new Client({ name: 'assay-list-tools', version: '0.0.1' });
await client.connect(transport);
const { tools } = await client.listTools();
const writes = ['apply_migration', 'create_project', 'deploy_edge_function', 'create_branch', 'delete_branch', 'pause_project', 'restore_project', 'merge_branch', 'reset_branch', 'rebase_branch'];
const names = tools.map(t => t.name).sort();
console.log(JSON.stringify({ count: names.length, writeTools: names.filter(n => writes.includes(n)), names }));
await client.close();
