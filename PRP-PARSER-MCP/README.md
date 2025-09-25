# PRP Parser MCP Server

This is a production-ready [Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction) server that parses Product Requirement Prompts (PRPs) and extracts structured task information using OpenAI's GPT models. It provides an AI-powered task management system specifically designed for PRP documents with GitHub OAuth authentication.

## Features

**Core MCP Tools:**
- **PRP Parsing**: OpenAI-powered extraction of tasks, goals, and documentation from PRP files
- **Task Management**: CRUD operations on tasks with relationships to parent PRPs
- **Documentation Management**: Store and manage PRP metadata, goals, target users, and contextual information
- **Tag System**: Categorize and organize tasks with flexible tagging
- **GitHub OAuth Integration**: Role-based access control with secure authentication
- **PostgreSQL Integration**: Persistent storage for PRPs, tasks, and documentation

**Key Capabilities:**
- Parse unstructured PRPs into actionable, trackable tasks
- Extract goals, target users, and success criteria automatically
- Manage task priorities, dependencies, and status tracking
- Tag-based organization and search functionality
- Real-time collaboration on PRP-driven development

The MCP server (powered by [Cloudflare Workers](https://developers.cloudflare.com/workers/)): 

* Integrates with OpenAI API for intelligent PRP parsing
* Uses PostgreSQL for persistent data storage
* Acts as OAuth _Server_ to your MCP clients
* Acts as OAuth _Client_ to your _real_ OAuth server (GitHub)
* Provides structured task extraction from requirement documents

## Getting Started

Clone the repo directly & install dependencies: `npm install`.

Alternatively, you can use the command line below to get the remote MCP Server created on your local machine:
```bash
npm create cloudflare@latest -- my-mcp-server --template=cloudflare/ai/demos/remote-mcp-github-oauth
```

### For Production
Create a new [GitHub OAuth App](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/creating-an-oauth-app): 
- For the Homepage URL, specify `https://prp-parser-mcp.<your-subdomain>.workers.dev`
- For the Authorization callback URL, specify `https://prp-parser-mcp.<your-subdomain>.workers.dev/callback`
- Note your Client ID and generate a Client secret. 
- Set secrets via Wrangler
```bash
wrangler secret put GITHUB_CLIENT_ID
wrangler secret put GITHUB_CLIENT_SECRET
wrangler secret put COOKIE_ENCRYPTION_KEY # add any random string here e.g. openssl rand -hex 32
wrangler secret put OPENAI_API_KEY # your OpenAI API key for PRP parsing
wrangler secret put DATABASE_URL # PostgreSQL connection string
```

> [!IMPORTANT]
> When you create the first secret, Wrangler will ask if you want to create a new Worker. Submit "Y" to create a new Worker and save the secret.

#### Set up a KV namespace
- Create the KV namespace: 
`wrangler kv namespace create "OAUTH_KV"`
- Update the Wrangler file with the KV ID

#### Deploy & Test
Deploy the MCP server to make it available on your workers.dev domain 
` wrangler deploy`

Test the remote server using [Inspector](https://modelcontextprotocol.io/docs/tools/inspector): 

```
npx @modelcontextprotocol/inspector@latest
```
Enter `https://prp-parser-mcp.<your-subdomain>.workers.dev/sse` and hit connect. Once you go through the authentication flow, you'll see the PRP Parser Tools working: 

- `parsePRP`: Parse a PRP file and extract structured task information
- `extractTasks`: Extract specific task information from PRP content  
- `analyzePRPStructure`: Analyze and validate PRP structure
- `createTask`, `getTasks`, `updateTask`, `deleteTask`: Task management operations
- `getPRPDocumentation`, `updatePRPDocumentation`: Documentation management
- `manageTaskTags`, `searchTasksByTag`: Tag management and search

You now have a remote PRP Parser MCP server deployed! 

### Access Control

This MCP server uses GitHub OAuth for authentication. All authenticated GitHub users can access read-only tools like `getTasks`, `getPRPDocumentation`, and `searchTasksByTag`.

Write operations like `parsePRP`, `createTask`, `updateTask`, and `deleteTask` are restricted to specific GitHub users listed in the `ALLOWED_USERNAMES` configuration:

```typescript
// Add GitHub usernames for PRP parsing and task management access
const ALLOWED_USERNAMES = new Set([
  'yourusername',
  'teammate1',
  'project-manager'
]);
```

### Access the remote MCP server from Claude Desktop

Open Claude Desktop and navigate to Settings -> Developer -> Edit Config. This opens the configuration file that controls which MCP servers Claude can access.

Replace the content with the following configuration. Once you restart Claude Desktop, a browser window will open showing your OAuth login page. Complete the authentication flow to grant Claude access to your MCP server. After you grant access, the tools will become available for you to use. 

```
{
  "mcpServers": {
    "prp-parser": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://prp-parser-mcp.<your-subdomain>.workers.dev/sse"
      ]
    }
  }
}
```

Once the Tools (under 🔨) show up in the interface, you can ask Claude to use them. For example: "Could you parse this PRP and extract the tasks?" or "Show me all tasks with high priority". Claude should invoke the appropriate PRP parser tools and show the results.

### For Local Development
If you'd like to iterate and test your MCP server, you can do so in local development. This will require you to create another OAuth App on GitHub: 
- For the Homepage URL, specify `http://localhost:8787`
- For the Authorization callback URL, specify `http://localhost:8787/callback`
- Note your Client ID and generate a Client secret. 
- Create a `.dev.vars` file in your project root with: 
```
GITHUB_CLIENT_ID=your_development_github_client_id
GITHUB_CLIENT_SECRET=your_development_github_client_secret
COOKIE_ENCRYPTION_KEY=your_cookie_encryption_key
DATABASE_URL=postgresql://username:password@localhost:5432/database_name
NODE_ENV=development
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-4o-mini
```

#### Develop & Test
Run the server locally to make it available at `http://localhost:8787`
```bash
wrangler dev
```

To test the local server, enter `http://localhost:8787/sse` into Inspector and hit connect. Once you follow the prompts, you'll be able to see all the PRP Parser tools and test them with sample PRP content. 

#### Using Claude and other MCP Clients

When using Claude to connect to your remote MCP server, you may see some error messages. This is because Claude Desktop doesn't yet support remote MCP servers, so it sometimes gets confused. To verify whether the MCP server is connected, hover over the 🔨 icon in the bottom right corner of Claude's interface. You should see your tools available there.

#### Using Cursor and other MCP Clients

To connect Cursor with your MCP server, choose `Type`: "Command" and in the `Command` field, combine the command and args fields into one (e.g. `npx mcp-remote https://<your-worker-name>.<your-subdomain>.workers.dev/sse`).

Note that while Cursor supports HTTP+SSE servers, it doesn't support authentication, so you still need to use `mcp-remote` (and to use a STDIO server, not an HTTP one).

You can connect your MCP server to other MCP clients like Windsurf by opening the client's configuration file, adding the same JSON that was used for the Claude setup, and restarting the MCP client.

## Available Tools

### PRP Parsing Tools
- **`parsePRP`**: Parse a complete PRP file and extract structured task information using OpenAI
  - Input: PRP content (markdown text)
  - Output: Extracted tasks, goals, target users, success criteria
  - Requires: Write permissions

- **`extractTasks`**: Extract specific task information from PRP content sections  
  - Input: PRP content section, extraction options
  - Output: Structured task list with priorities and dependencies
  - Requires: Write permissions

- **`analyzePRPStructure`**: Analyze and validate PRP structure and completeness
  - Input: PRP content  
  - Output: Structure analysis, completeness score, recommendations
  - Requires: Read permissions

### Task Management Tools
- **`createTask`**: Create new tasks with full metadata
  - Input: Task details, PRP ID, priority, dependencies
  - Output: Created task with assigned ID
  - Requires: Write permissions

- **`getTasks`**: Retrieve tasks with filtering and pagination
  - Input: Filters (status, priority, tags), pagination options
  - Output: Filtered task list with metadata
  - Requires: Read permissions

- **`updateTask`**: Modify existing task information  
  - Input: Task ID, updated fields
  - Output: Updated task details
  - Requires: Write permissions

- **`deleteTask`**: Remove tasks from the system
  - Input: Task ID
  - Output: Confirmation of deletion
  - Requires: Write permissions

- **`listAllTasks`**: Get comprehensive task overview with sorting
  - Input: Sort options, include archived
  - Output: All tasks with summary statistics  
  - Requires: Read permissions

### Documentation Management Tools
- **`getPRPDocumentation`**: Retrieve PRP metadata and documentation
  - Input: PRP ID
  - Output: Goals, target users, success criteria, metadata
  - Requires: Read permissions

- **`updatePRPDocumentation`**: Modify PRP-related documentation
  - Input: PRP ID, updated documentation fields
  - Output: Updated PRP metadata
  - Requires: Write permissions

### Tag and Organization Tools  
- **`manageTaskTags`**: Add, remove, and update task tags
  - Input: Task ID, tag operations (add/remove/update)
  - Output: Updated tag list for task
  - Requires: Write permissions

- **`searchTasksByTag`**: Find tasks using tag-based filtering
  - Input: Tag names, search operators (AND/OR)
  - Output: Matching tasks with tag highlights
  - Requires: Read permissions

## Usage Examples

### Parse a PRP Document
```bash
# Using MCP Inspector
{
  "method": "tools/call", 
  "params": {
    "name": "parsePRP",
    "arguments": {
      "prpContent": "## Goal\nBuild a task management system...\n\n## Tasks\n- [ ] Set up database\n- [ ] Create API endpoints"
    }
  }
}
```

### Search Tasks by Tags
```bash  
{
  "method": "tools/call",
  "params": {
    "name": "searchTasksByTag", 
    "arguments": {
      "tags": ["backend", "high-priority"],
      "operator": "AND"
    }
  }
}
```

### Get Tasks with Filters
```bash
{
  "method": "tools/call",
  "params": {
    "name": "getTasks",
    "arguments": {
      "status": "in_progress",
      "priority": "high", 
      "limit": 10
    }
  }
}
```

## How does it work? 

#### OpenAI Integration
The PRP Parser integrates with OpenAI's GPT models to provide intelligent parsing of requirement documents:
- Uses structured outputs for consistent task extraction from unstructured PRP content
- Employs prompt engineering to identify goals, target users, and success criteria
- Leverages GPT-4o-mini for cost-effective parsing with high accuracy
- Implements error handling and fallback strategies for API reliability

#### PostgreSQL Database
The server uses PostgreSQL for persistent storage of PRP and task data:
- Stores PRPs with metadata including goals, target users, and creation context
- Manages tasks with relationships to parent PRPs, priorities, and dependencies  
- Implements tag system for flexible task organization and search
- Uses connection pooling and SQL injection protection for security

#### OAuth Provider
The OAuth Provider library serves as a complete OAuth 2.1 server implementation for Cloudflare Workers. It handles the complexities of the OAuth flow, including token issuance, validation, and management. In this project, it plays the dual role of:

- Authenticating MCP clients that connect to your server
- Managing the connection to GitHub's OAuth services
- Securely storing tokens and authentication state in KV storage
- Enforcing role-based access control for PRP parsing and task management operations

#### Durable MCP
Durable MCP extends the base MCP functionality with Cloudflare's Durable Objects, providing:
- Persistent state management for your MCP server
- Secure storage of authentication context between requests
- Access to authenticated user information via `this.props`
- Support for conditional tool availability based on user identity and permissions

#### MCP Remote
The MCP Remote library enables your server to expose PRP parser tools that can be invoked by MCP clients:
- Defines the protocol for communication between clients and your server
- Provides structured tool definitions for PRP parsing, task management, and documentation
- Handles serialization and deserialization of complex task data and metadata
- Maintains the Server-Sent Events (SSE) connection between clients and your server
