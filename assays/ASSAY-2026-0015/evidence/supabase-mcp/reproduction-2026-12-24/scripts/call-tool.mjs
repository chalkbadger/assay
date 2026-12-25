// Calls one tool by name over Streamable HTTP and prints the raw result or error.
// Usage: node call-tool.mjs <url> <bearer> <toolName> '<json args>'
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StreamableHTTPClientTransport } from '@modelcontextprotocol/sdk/client/streamableHttp.js';
const [url, bearer, name, argsJson] = process.argv.slice(2);
const transport = new StreamableHTTPClientTransport(new URL(url), { requestInit: { headers: { Authorization: 'Bearer ' + bearer } } });
const client = new Client({ name: 'assay-call-tool', version: '0.0.1' });
await client.connect(transport);
try {
  const res = await client.callTool({ name, arguments: JSON.parse(argsJson) });
  console.log(JSON.stringify({ outcome: 'result', isError: res.isError ?? false, content: res.content }));
} catch (e) {
  console.log(JSON.stringify({ outcome: 'jsonrpc-error', code: e.code, message: e.message }));
}
await client.close();
