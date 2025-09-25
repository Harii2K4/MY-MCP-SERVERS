# Model Context Protocol (MCP) Server + GitHub OAuth + PostgreSQL Database

This is a comprehensive [Model Context Protocol (MCP)](https://modelcontextprotocol.io/introduction) server that provides remote MCP connections with GitHub OAuth authentication and PostgreSQL database integration. Built on Cloudflare Workers, it offers secure database operations with role-based access control.

## 🚀 Core Capabilities

### 🔐 Authentication & Security
- **GitHub OAuth Integration**: Secure authentication via GitHub OAuth 2.1
- **Role-Based Access Control**: Different permissions for different GitHub users
- **Session Management**: Persistent authentication state with Cloudflare KV
- **SQL Injection Prevention**: Built-in query validation and sanitization

### 🗄️ Database Operations
- **PostgreSQL Integration**: Direct connection to PostgreSQL databases
- **Read-Only Queries**: Safe SELECT operations for all authenticated users
- **Write Operations**: INSERT, UPDATE, DELETE restricted to privileged users
- **Schema Discovery**: Automatic table and column introspection
- **Query Validation**: Real-time SQL syntax and security validation

### ☁️ Cloudflare Workers Resources

#### **Core Bindings**
- **Durable Objects**: `MyMCP` class for persistent state management
- **KV Storage**: `OAUTH_KV` for OAuth tokens and session data
- **AI Binding**: `AI` for Cloudflare Workers AI integration
- **PostgreSQL**: Direct database connections via connection strings

#### **Available Tools**

##### 1. `listTables` - Database Schema Discovery
- **Access**: All authenticated users
- **Purpose**: Discover database structure, tables, and columns
- **Returns**: Complete schema with table names, column types, constraints
- **Usage**: Run this first to understand available data

##### 2. `queryDatabase` - Safe Read Operations
- **Access**: All authenticated users
- **Purpose**: Execute SELECT queries and read-only operations
- **Security**: Automatically blocks write operations
- **Validation**: Real-time SQL syntax checking
- **Usage**: Data analysis, reporting, and exploration

##### 3. `executeDatabase` - Full Database Control
- **Access**: Restricted to specific GitHub usernames (see `ALLOWED_USERNAMES`)
- **Purpose**: Execute any SQL including INSERT, UPDATE, DELETE, DDL
- **Security**: Full write access with audit logging
- **Validation**: SQL syntax checking before execution
- **Usage**: Database administration, data modifications, schema changes

#### **Cloudflare Platform Features**

##### **Workers AI**
- **Binding**: `AI` - Access to Cloudflare's AI models
- **Models**: Text generation, embeddings, and more
- **Usage**: AI-powered features and intelligent data processing

##### **Durable Objects**
- **Class**: `MyMCP` - Persistent state across requests
- **Features**: 
  - User session management
  - Connection pooling optimization
  - State persistence across worker invocations

##### **KV Storage**
- **Namespace**: `OAUTH_KV` - Global key-value storage
- **Usage**: 
  - OAuth token storage
  - User session data
  - Configuration caching

##### **Observability**
- **Built-in**: Request logging, error tracking, performance metrics
- **Integration**: Cloudflare Analytics dashboard
- **Debugging**: Real-time logs via `wrangler tail`

### 🔧 Development & Deployment

#### **Local Development Setup**
```bash
# Clone and install
npm install

# Create GitHub OAuth App for development
# Homepage URL: http://localhost:8788
# Callback URL: http://localhost:8788/callback

# Set up local environment
cp .dev.vars.example .dev.vars
# Edit .dev.vars with your GitHub OAuth credentials

# Start local development
npm run dev
# Server runs at http://localhost:8788
```

#### **Production Deployment**
```bash
# Create GitHub OAuth App for production
# Homepage URL: https://your-worker.your-subdomain.workers.dev
# Callback URL: https://your-worker.your-subdomain.workers.dev/callback

# Set secrets
wrangler secret put GITHUB_CLIENT_ID
wrangler secret put GITHUB_CLIENT_SECRET
wrangler secret put COOKIE_ENCRYPTION_KEY

# Create KV namespace
wrangler kv namespace create "OAUTH_KV"
# Update wrangler.jsonc with your KV namespace ID

# Deploy
npm run deploy
```

#### **Database Configuration**
```bash
# Set database connection string
wrangler secret put DATABASE_URL
# Format: postgresql://username:password@host:port/database
```

### 🎯 Usage Examples

#### **Schema Discovery**
```
"List all tables in my database"
"Show me the database schema"
"What tables are available?"
```

#### **Data Analysis**
```
"Query the top 10 users by activity"
"Show me sales data from last month"
"Count records in the orders table"
```

#### **Database Administration** (Privileged Users)
```
"Create a new table for user preferences"
"Update the status of order #12345"
"Insert new product categories"
```

### 🔐 Security Model

#### **Access Control**
- **Public**: No access without authentication
- **Authenticated**: GitHub OAuth required for all operations
- **Read-Only**: All users can query but not modify data
- **Write Access**: Restricted to specific GitHub usernames in `ALLOWED_USERNAMES`

#### **SQL Security**
- **Query Validation**: Real-time SQL syntax checking
- **Injection Prevention**: Parameterized queries and sanitization
- **Operation Classification**: Automatic detection of read vs write operations
- **Audit Trail**: All database operations logged with user context

### 🌐 MCP Client Integration

#### **Claude Desktop Configuration**
```json
{
  "mcpServers": {
    "database-mcp": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://your-worker.your-subdomain.workers.dev/mcp"
      ]
    }
  }
}
```

#### **Cursor Configuration**
- **Type**: Command
- **Command**: `npx mcp-remote https://your-worker.your-subdomain.workers.dev/mcp`

#### **Testing with Inspector**
```bash
npx @modelcontextprotocol/inspector@latest
# Connect to: https://your-worker.your-subdomain.workers.dev/mcp
```

### 📊 Monitoring & Debugging

#### **Real-time Logs**
```bash
wrangler tail
```

#### **Performance Metrics**
- **Cloudflare Analytics**: Built-in dashboard
- **Database Performance**: Query execution times
- **Error Rates**: Failed authentication and query errors

#### **Health Checks**
- **Database Connectivity**: Automatic connection testing
- **OAuth Flow**: Authentication status monitoring
- **Tool Availability**: Real-time tool registration status

## Getting Started

Clone the repo directly & install dependencies: `npm install`.

Alternatively, you can use the command line below to get the remote MCP Server created on your local machine:
```bash
npm create cloudflare@latest -- my-mcp-server --template=cloudflare/ai/demos/remote-mcp-github-oauth
```

### For Production
Create a new [GitHub OAuth App](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/creating-an-oauth-app): 
- For the Homepage URL, specify `https://mcp-github-oauth.<your-subdomain>.workers.dev`
- For the Authorization callback URL, specify `https://mcp-github-oauth.<your-subdomain>.workers.dev/callback`
- Note your Client ID and generate a Client secret. 
- Set secrets via Wrangler
```bash
wrangler secret put GITHUB_CLIENT_ID
wrangler secret put GITHUB_CLIENT_SECRET
wrangler secret put COOKIE_ENCRYPTION_KEY # add any random string here e.g. openssl rand -hex 32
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
Enter `https://mcp-github-oauth.<your-subdomain>.workers.dev/sse` and hit connect. Once you go through the authentication flow, you'll see the Tools working: 

<img width="640" alt="image" src="https://github.com/user-attachments/assets/7973f392-0a9d-4712-b679-6dd23f824287" />

You now have a remote MCP server deployed! 

### Access Control

This MCP server uses GitHub OAuth for authentication. All authenticated GitHub users can access basic tools like "add" and "userInfoOctokit".

The "generateImage" tool is restricted to specific GitHub users listed in the `ALLOWED_USERNAMES` configuration:

```typescript
// Add GitHub usernames for image generation access
const ALLOWED_USERNAMES = new Set([
  'yourusername',
  'teammate1'
]);
```

### Access the remote MCP server from Claude Desktop

Open Claude Desktop and navigate to Settings -> Developer -> Edit Config. This opens the configuration file that controls which MCP servers Claude can access.

Replace the content with the following configuration. Once you restart Claude Desktop, a browser window will open showing your OAuth login page. Complete the authentication flow to grant Claude access to your MCP server. After you grant access, the tools will become available for you to use. 

```
{
  "mcpServers": {
    "math": {
      "command": "npx",
      "args": [
        "mcp-remote",
        "https://mcp-github-oauth.<your-subdomain>.workers.dev/sse"
      ]
    }
  }
}
```

Once the Tools (under 🔨) show up in the interface, you can ask Claude to use them. For example: "Could you use the math tool to add 23 and 19?". Claude should invoke the tool and show the result generated by the MCP server.

### For Local Development
If you'd like to iterate and test your MCP server, you can do so in local development. This will require you to create another OAuth App on GitHub: 
- For the Homepage URL, specify `http://localhost:8788`
- For the Authorization callback URL, specify `http://localhost:8788/callback`
- Note your Client ID and generate a Client secret. 
- Create a `.dev.vars` file in your project root with: 
```
GITHUB_CLIENT_ID=your_development_github_client_id
GITHUB_CLIENT_SECRET=your_development_github_client_secret
```

#### Develop & Test
Run the server locally to make it available at `http://localhost:8788`
`wrangler dev`

To test the local server, enter `http://localhost:8788/sse` into Inspector and hit connect. Once you follow the prompts, you'll be able to "List Tools". 

#### Using Claude and other MCP Clients

When using Claude to connect to your remote MCP server, you may see some error messages. This is because Claude Desktop doesn't yet support remote MCP servers, so it sometimes gets confused. To verify whether the MCP server is connected, hover over the 🔨 icon in the bottom right corner of Claude's interface. You should see your tools available there.

#### Using Cursor and other MCP Clients

To connect Cursor with your MCP server, choose `Type`: "Command" and in the `Command` field, combine the command and args fields into one (e.g. `npx mcp-remote https://<your-worker-name>.<your-subdomain>.workers.dev/sse`).

Note that while Cursor supports HTTP+SSE servers, it doesn't support authentication, so you still need to use `mcp-remote` (and to use a STDIO server, not an HTTP one).

You can connect your MCP server to other MCP clients like Windsurf by opening the client's configuration file, adding the same JSON that was used for the Claude setup, and restarting the MCP client.

## How does it work? 

#### OAuth Provider
The OAuth Provider library serves as a complete OAuth 2.1 server implementation for Cloudflare Workers. It handles the complexities of the OAuth flow, including token issuance, validation, and management. In this project, it plays the dual role of:

- Authenticating MCP clients that connect to your server
- Managing the connection to GitHub's OAuth services
- Securely storing tokens and authentication state in KV storage

#### Durable MCP
Durable MCP extends the base MCP functionality with Cloudflare's Durable Objects, providing:
- Persistent state management for your MCP server
- Secure storage of authentication context between requests
- Access to authenticated user information via `this.props`
- Support for conditional tool availability based on user identity

#### MCP Remote
The MCP Remote library enables your server to expose tools that can be invoked by MCP clients like the Inspector. It:
- Defines the protocol for communication between clients and your server
- Provides a structured way to define tools
- Handles serialization and deserialization of requests and responses
- Maintains the Server-Sent Events (SSE) connection between clients and your server
