---
name: "PRP Parser MCP Server"
description: "Production-ready MCP server for parsing Product Requirement Prompts (PRPs) and managing tasks using OpenAI LLM integration"
---

## Purpose

Build a production-ready MCP (Model Context Protocol) server that parses Product Requirement Prompts (PRPs) and extracts structured task information using OpenAI's GPT models. This server provides an AI-powered task management system specifically designed for PRP documents, similar to Claude Taskmaster but optimized for PRPs instead of PRDs.

## Core Principles

1. **Context is King**: Include ALL necessary MCP patterns, OpenAI integration, and database schema designs
2. **Validation Loops**: Provide executable tests from TypeScript compilation to production deployment
3. **LLM-First Approach**: Use OpenAI for intelligent PRP parsing instead of regex patterns
4. **Modular Design**: One task per file with clear separation of concerns
5. **Global Rules**: Follow all MCP server guide rules and user preferences

---

## Goal

Build a production-ready MCP (Model Context Protocol) server with:

- **PRP Parsing Tools**: OpenAI-powered extraction of tasks, goals, and documentation from PRP files
- **Task Management**: CRUD operations on tasks with relationships to parent PRPs
- **Documentation Management**: Store and manage PRP metadata, goals, target users, and contextual information
- **Tag System**: Categorize and organize tasks with flexible tagging
- **GitHub OAuth authentication** with role-based access control
- **Cloudflare Workers deployment** with monitoring
- **PostgreSQL database integration** for persistent storage

## Why

- **Developer Productivity**: Enable AI assistants to efficiently parse and manage PRP-based project requirements
- **Structured Task Management**: Convert unstructured PRPs into actionable, trackable tasks
- **Enterprise Security**: GitHub OAuth with granular permission system
- **Scalability**: Cloudflare Workers global edge deployment with PostgreSQL persistence
- **AI Integration**: Leverage OpenAI's language understanding for intelligent requirement extraction
- **Team Collaboration**: Centralized task and documentation management for PRP-driven development

## What

### MCP Server Features

**Core MCP Tools:**

- **PRP Parsing Tools**:
  - `parsePRP`: Parse a PRP file and extract tasks, goals, and documentation using OpenAI
  - `extractTasks`: Extract specific task information from PRP content
  - `analyzePRPStructure`: Analyze and validate PRP structure and completeness

- **Task Management Tools**:
  - `createTask`: Create new tasks with full metadata
  - `getTasks`: Retrieve tasks with filtering and pagination
  - `updateTask`: Modify existing task information
  - `deleteTask`: Remove tasks from the system
  - `listAllTasks`: Get comprehensive task overview

- **Documentation Management Tools**:
  - `getPRPDocumentation`: Retrieve associated documentation for PRPs
  - `updatePRPDocumentation`: Modify PRP-related documentation
  - `getTaskDocumentation`: Fetch documentation specific to tasks
  - `addTaskInformation`: Append additional information to tasks

- **Tag and Organization Tools**:
  - `manageTaskTags`: Add, remove, and update task tags
  - `searchTasksByTag`: Find tasks using tag-based filtering
  - `getTagHierarchy`: Retrieve tag organization structure

**Authentication & Authorization:**

- GitHub OAuth 2.0 integration with signed cookie approval system
- Role-based access control (read-only vs privileged users)
- User context propagation to all MCP tools
- Secure session management with HMAC-signed cookies

**Database Integration:**

- PostgreSQL connection pooling with automatic cleanup
- Comprehensive data models for PRPs, tasks, documentation, and tags
- SQL injection protection and query validation
- Read/write operation separation based on user permissions

**OpenAI Integration:**

- GPT-4o-mini or GPT-4.1-nano for PRP parsing
- Structured prompt engineering for consistent task extraction
- Error handling and fallback strategies for API failures
- Token optimization and cost management

**Deployment & Monitoring:**

- Cloudflare Workers with Durable Objects for state management
- Environment-based configuration (development vs production)
- Real-time logging and error tracking

### Success Criteria

- [ ] MCP server passes validation with MCP Inspector
- [ ] GitHub OAuth flow works end-to-end (authorization → callback → MCP access)
- [ ] OpenAI integration successfully parses PRPs and extracts structured task data
- [ ] TypeScript compilation succeeds with no errors
- [ ] Local development server starts and responds correctly
- [ ] Production deployment to Cloudflare Workers succeeds
- [ ] Database schema supports all required operations
- [ ] All CRUD operations work correctly for tasks, documentation, and tags
- [ ] PRP parsing produces consistent, structured output
- [ ] Authentication prevents unauthorized access to sensitive operations
- [ ] Error handling provides user-friendly messages without leaking system details

## All Needed Context

### Documentation & References (MUST READ)

```yaml
# CRITICAL MCP PATTERNS - Read these first
- file: PRPs/ai_docs/mcp_patterns.md
  why: Core MCP development patterns, security practices, and error handling

# OPENAI INTEGRATION PATTERNS
- file: PRPs/ai_docs/openai_api_usage.md
  why: How to use the OpenAI API to get structured responses from LLMs

# TOOL REGISTRATION SYSTEM - Understand the modular approach
- file: src/tools/register_tools.ts
  why: Central registry showing how all tools are imported and registered - STUDY this pattern

# EXAMPLE MCP TOOLS - Look here how to create and register new tools
- file: src/tools/database-tools.ts
  why: Example tools for a Postgres MCP server showing best practices for tool creation and registration

# EXISTING CODEBASE PATTERNS - Study these implementations
- file: src/index.ts
  why: Complete MCP server with authentication, database, and tools - MIRROR this pattern

- file: src/github-handler.ts
  why: OAuth flow implementation - USE this exact pattern for authentication

- folder: src/database/
  why: Database security, connection pooling, SQL validation - FOLLOW these patterns

- file: src/types.ts
  why: TypeScript type definitions and Zod schemas - EXTEND these patterns

- file: wrangler.jsonc
  why: Cloudflare Workers configuration - COPY this pattern for deployment

- file: .devs.vars.example
  why: Environment variables including OpenAI API key - COPY this pattern

# EXTERNAL REFERENCES
- url: https://github.com/eyaltoledano/claude-task-master
  why: Reference implementation for task management patterns (adapt for PRPs instead of PRDs)

- url: https://modelcontextprotocol.io/docs/concepts/tools
  why: MCP tool registration and schema definition patterns

- url: https://platform.openai.com/docs/api-reference/chat/create
  why: OpenAI Chat Completions API for structured LLM responses

- url: https://platform.openai.com/docs/guides/structured-outputs
  why: OpenAI structured outputs for consistent task extraction
```

### Current Codebase Tree

```bash
src/
├── database/
│   ├── connection.ts       # PostgreSQL connection pooling
│   ├── security.ts         # SQL injection protection
│   └── utils.ts           # Database utility functions
├── tools/
│   ├── database-tools.ts   # Example database operations
│   └── register_tools.ts   # Central tool registration
├── github-handler.ts       # OAuth implementation
├── index.ts               # Main MCP server class
├── types.ts               # TypeScript definitions
├── utils.ts               # General utilities
└── workers-oauth-utils.ts  # OAuth helper functions

PRPs/
├── ai_docs/
│   ├── mcp_patterns.md     # MCP development patterns
│   └── openai_api_usage.md # OpenAI integration examples
└── INITIAL.md             # Requirements document

Configuration:
├── wrangler.jsonc         # Cloudflare Workers config
├── .devs.vars.example     # Environment template
├── tsconfig.json          # TypeScript configuration
└── package.json           # Dependencies
```

### Desired Codebase Tree (Files to add/modify)

```bash
# New PRP-specific tool files
src/tools/
├── prp-parser-tools.ts    # PRP parsing and analysis tools
├── task-management-tools.ts # Task CRUD operations
├── documentation-tools.ts  # Documentation management
└── tag-management-tools.ts # Tag and organization tools

# New database schema and utilities
src/database/
├── schema.sql             # Database schema for PRPs, tasks, tags
├── prp-queries.ts         # PRP-specific database operations
└── openai-utils.ts        # OpenAI integration utilities

# New type definitions
src/types/
├── prp-types.ts           # PRP and task data models
├── openai-types.ts        # OpenAI request/response types
└── database-types.ts      # Database entity types

# Tests
tests/
├── prp-parser.test.ts     # PRP parsing functionality tests
├── task-management.test.ts # Task CRUD operation tests
└── openai-integration.test.ts # OpenAI API integration tests
```

### Known Gotchas & Critical Patterns

```typescript
// CRITICAL: OpenAI API Integration Pattern
import OpenAI from "openai";

const openai = new OpenAI({
  apiKey: env.OPENAI_API_KEY,
});

// Use structured outputs for consistent PRP parsing
const response = await openai.chat.completions.create({
  model: env.OPENAI_MODEL || "gpt-4o-mini",
  messages: [
    {
      role: "system",
      content: "You are a PRP parser that extracts structured task information..."
    },
    {
      role: "user",
      content: `Parse this PRP and extract tasks:\n\n${prpContent}`
    }
  ],
  response_format: {
    type: "json_schema",
    json_schema: {
      name: "prp_analysis",
      schema: PRPAnalysisSchema // Zod schema converted to JSON Schema
    }
  }
});

// CRITICAL: Database Schema for PRP Management
CREATE TABLE prps (
  id SERIAL PRIMARY KEY,
  title VARCHAR(255) NOT NULL,
  content TEXT NOT NULL,
  goals TEXT[],
  target_users TEXT[],
  success_criteria TEXT[],
  created_by VARCHAR(100) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE tasks (
  id SERIAL PRIMARY KEY,
  prp_id INTEGER REFERENCES prps(id) ON DELETE CASCADE,
  title VARCHAR(255) NOT NULL,
  description TEXT,
  priority VARCHAR(20) DEFAULT 'medium',
  status VARCHAR(20) DEFAULT 'pending',
  estimated_hours INTEGER,
  dependencies INTEGER[],
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE task_tags (
  id SERIAL PRIMARY KEY,
  task_id INTEGER REFERENCES tasks(id) ON DELETE CASCADE,
  tag_name VARCHAR(100) NOT NULL,
  created_at TIMESTAMP DEFAULT NOW()
);

// CRITICAL: Error handling for OpenAI API
try {
  const response = await openai.chat.completions.create(params);
  return response.choices[0].message.content;
} catch (error) {
  if (error instanceof OpenAI.APIError) {
    console.error('OpenAI API Error:', error.status, error.message);
    return createErrorResponse(`OpenAI API Error: ${error.message}`);
  }
  throw error;
}

// CRITICAL: PRP parsing validation
const PRPTaskSchema = z.object({
  title: z.string().min(1),
  description: z.string(),
  priority: z.enum(['low', 'medium', 'high']),
  estimatedHours: z.number().optional(),
  dependencies: z.array(z.string()).optional(),
  tags: z.array(z.string()).optional()
});

const PRPAnalysisSchema = z.object({
  goals: z.array(z.string()),
  targetUsers: z.array(z.string()),
  successCriteria: z.array(z.string()),
  tasks: z.array(PRPTaskSchema),
  metadata: z.object({
    complexity: z.enum(['low', 'medium', 'high']),
    estimatedDuration: z.string().optional()
  })
});
```

## Implementation Blueprint

### Data Models & Types

```typescript
// PRP and Task data models
interface PRP {
  id: number;
  title: string;
  content: string;
  goals: string[];
  targetUsers: string[];
  successCriteria: string[];
  createdBy: string;
  createdAt: Date;
  updatedAt: Date;
}

interface Task {
  id: number;
  prpId: number;
  title: string;
  description: string;
  priority: "low" | "medium" | "high";
  status: "pending" | "in_progress" | "completed" | "blocked";
  estimatedHours?: number;
  dependencies: number[];
  tags: string[];
  createdAt: Date;
  updatedAt: Date;
}

// OpenAI integration types
interface OpenAIConfig {
  apiKey: string;
  model: string;
  maxTokens?: number;
  temperature?: number;
}

// Environment interface (extend existing)
interface Env {
  DATABASE_URL: string;
  GITHUB_CLIENT_ID: string;
  GITHUB_CLIENT_SECRET: string;
  OAUTH_KV: KVNamespace;
  OPENAI_API_KEY: string;
  OPENAI_MODEL: string;
}
```

### List of Tasks (Complete in order)

```yaml
Task 1 - Database Schema Setup:
  CREATE database schema file (src/database/schema.sql):
    - CREATE tables for prps, tasks, task_tags
    - ADD indexes for performance optimization
    - INCLUDE foreign key constraints and data validation
    - ADD sample data for testing

  CREATE database query utilities (src/database/prp-queries.ts):
    - IMPLEMENT PRP CRUD operations with proper error handling
    - ADD task management queries with relationship handling
    - INCLUDE tag management and search functionality
    - USE existing security patterns from database/security.ts

Task 2 - OpenAI Integration Setup:
  CREATE OpenAI utilities (src/database/openai-utils.ts):
    - IMPLEMENT OpenAI client initialization with error handling
    - CREATE PRP parsing prompts and response schemas
    - ADD structured output validation using Zod
    - IMPLEMENT token usage tracking and cost optimization

  CREATE OpenAI types (src/types/openai-types.ts):
    - DEFINE request/response interfaces for OpenAI API
    - CREATE Zod schemas for PRP analysis structure
    - ADD error handling types for API failures

Task 3 - PRP Parser Tools Implementation:
  CREATE PRP parser tools (src/tools/prp-parser-tools.ts):
    - IMPLEMENT parsePRP tool with OpenAI integration
    - ADD extractTasks tool for specific task extraction
    - CREATE analyzePRPStructure for validation
    - INCLUDE proper error handling and user feedback
    - FOLLOW existing tool registration patterns

Task 4 - Task Management Tools:
  CREATE task management tools (src/tools/task-management-tools.ts):
    - IMPLEMENT createTask with full validation
    - ADD getTasks with filtering and pagination
    - CREATE updateTask and deleteTask operations
    - IMPLEMENT listAllTasks with sorting options
    - USE permission-based access control

Task 5 - Documentation Management Tools:
  CREATE documentation tools (src/tools/documentation-tools.ts):
    - IMPLEMENT getPRPDocumentation for metadata retrieval
    - ADD updatePRPDocumentation with validation
    - CREATE getTaskDocumentation for task-specific info
    - IMPLEMENT addTaskInformation for incremental updates

Task 6 - Tag Management Tools:
  CREATE tag management tools (src/tools/tag-management-tools.ts):
    - IMPLEMENT manageTaskTags for tag CRUD operations
    - ADD searchTasksByTag with filtering
    - CREATE getTagHierarchy for organization view
    - INCLUDE tag analytics and usage statistics

Task 7 - Tool Registration Updates:
  UPDATE tool registry (src/tools/register_tools.ts):
    - IMPORT all new tool registration functions
    - ADD permission-based tool availability
    - ENSURE proper error handling for missing dependencies
    - TEST all tool registrations work correctly

Task 8 - Type Definitions:
  CREATE PRP types (src/types/prp-types.ts):
    - DEFINE all PRP and task interfaces
    - CREATE Zod validation schemas
    - ADD database entity types with relationships

  UPDATE main types (src/types.ts):
    - ADD new tool schemas for Zod validation
    - EXTEND Env interface with OpenAI variables
    - CREATE response types for new tools

Task 9 - Environment Configuration:
  UPDATE environment template (.devs.vars.example):
    - ADD OPENAI_API_KEY and OPENAI_MODEL variables
    - INCLUDE example values and documentation
    - ADD comments explaining usage

Task 10 - Testing Implementation:
  CREATE test files for all major components:
    - WRITE unit tests for PRP parsing functionality
    - TEST task management operations
    - VERIFY OpenAI integration works correctly
    - CREATE integration tests for full workflows

Task 11 - Documentation Updates:
  UPDATE README.md:
    - ADD PRP parser functionality documentation
    - INCLUDE setup instructions for OpenAI API
    - DOCUMENT all available tools and their usage
    - ADD examples of PRP parsing and task management
```

### Per Task Implementation Details

```typescript
// Task 3 - PRP Parser Tools Pattern
export function registerPRPParserTools(server: McpServer, env: Env, props: Props) {
  server.tool(
    "parsePRP",
    "Parse a PRP file and extract structured task information using OpenAI",
    {
      prpContent: z.string().min(1, "PRP content cannot be empty"),
      options: z
        .object({
          extractionLevel: z.enum(["basic", "detailed"]).optional(),
          includeMetadata: z.boolean().optional(),
        })
        .optional(),
    },
    async ({ prpContent, options = {} }) => {
      try {
        // Initialize OpenAI client
        const openai = new OpenAI({ apiKey: env.OPENAI_API_KEY });

        // Parse PRP using structured output
        const response = await openai.chat.completions.create({
          model: env.OPENAI_MODEL || "gpt-4o-mini",
          messages: [
            {
              role: "system",
              content: "You are a PRP parser that extracts structured task information...",
            },
            {
              role: "user",
              content: `Parse this PRP:\n\n${prpContent}`,
            },
          ],
          response_format: {
            type: "json_schema",
            json_schema: {
              name: "prp_analysis",
              schema: zodToJsonSchema(PRPAnalysisSchema),
            },
          },
        });

        const analysis = JSON.parse(response.choices[0].message.content);

        // Store in database
        return await withDatabase(env.DATABASE_URL, async (db) => {
          const prpId = await createPRP(db, analysis, props.login);
          await createTasksFromAnalysis(db, prpId, analysis.tasks);

          return createSuccessResponse(`Successfully parsed PRP and extracted ${analysis.tasks.length} tasks`, {
            prpId,
            taskCount: analysis.tasks.length,
            analysis,
          });
        });
      } catch (error) {
        console.error("PRP parsing error:", error);
        return createErrorResponse(`PRP parsing failed: ${error.message}`);
      }
    },
  );
}

// Task 4 - Task Management Pattern
export function registerTaskManagementTools(server: McpServer, env: Env, props: Props) {
  server.tool(
    "getTasks",
    "Retrieve tasks with filtering and pagination",
    {
      prpId: z.number().optional(),
      status: z.enum(["pending", "in_progress", "completed", "blocked"]).optional(),
      priority: z.enum(["low", "medium", "high"]).optional(),
      tags: z.array(z.string()).optional(),
      limit: z.number().min(1).max(100).default(10),
      offset: z.number().min(0).default(0),
    },
    async ({ prpId, status, priority, tags, limit, offset }) => {
      try {
        return await withDatabase(env.DATABASE_URL, async (db) => {
          const tasks = await getTasksWithFilters(db, {
            prpId,
            status,
            priority,
            tags,
            limit,
            offset,
          });

          return createSuccessResponse(`Retrieved ${tasks.length} tasks`, { tasks, total: tasks.length });
        });
      } catch (error) {
        return createErrorResponse(`Failed to retrieve tasks: ${error.message}`);
      }
    },
  );
}
```

### Integration Points

```yaml
OPENAI_INTEGRATION:
  - API Key: Store as Cloudflare Workers secret OPENAI_API_KEY
  - Model Configuration: Environment variable OPENAI_MODEL (default: gpt-4o-mini)
  - Structured Outputs: Use JSON Schema for consistent task extraction
  - Error Handling: Graceful fallbacks for API failures and rate limits

DATABASE_SCHEMA:
  - PostgreSQL tables: prps, tasks, task_tags with proper relationships
  - Indexes: Optimize for common query patterns (by status, priority, tags)
  - Foreign Keys: Ensure data integrity between PRPs and tasks
  - Migration Strategy: Use schema.sql for initial setup

CLOUDFLARE_WORKERS:
  - Environment Variables: Add OPENAI_API_KEY and OPENAI_MODEL
  - Durable Objects: Configure MCP agent binding for state persistence
  - KV Storage: OAuth state management (existing pattern)

GITHUB_OAUTH:
  - Permissions: Extend existing role-based access control
  - User Context: Use props.login for task ownership and access control
  - Write Operations: Require privileged user status for task modification

MCP_TOOLS:
  - Tool Registration: Follow existing modular pattern in register_tools.ts
  - Input Validation: Use Zod schemas for all tool parameters
  - Error Handling: Consistent error responses with createErrorResponse
  - Permission Checking: Implement user-based access control for sensitive operations
```

## Validation Gates

### Level 1: TypeScript & Configuration

```bash
# CRITICAL: Run these FIRST - fix any errors before proceeding
npm run type-check                 # TypeScript compilation
wrangler types                     # Generate Cloudflare Workers types

# Expected: No TypeScript errors
# If errors: Fix type issues, missing interfaces, import problems
```

### Level 2: Local Development Testing

```bash
# Start local development server
wrangler dev

# Test OAuth flow (should redirect to GitHub)
curl -v http://localhost:8787/authorize

# Test MCP endpoint (should return server info)
curl -v http://localhost:8787/mcp

# Expected: Server starts, OAuth redirects to GitHub, MCP responds with server info
# If errors: Check console output, verify environment variables, fix configuration
```

### Level 3: Unit Testing

```bash
# Run all unit tests
npm test

# Test specific components
npm test -- --grep "PRP parsing"
npm test -- --grep "Task management"
npm test -- --grep "OpenAI integration"

# Expected: All tests pass
# If errors: Fix failing functionality, update test expectations
```

### Level 4: Integration Testing

```bash
# Test PRP parsing with real content
curl -X POST http://localhost:8787/mcp \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/call", "params": {"name": "parsePRP", "arguments": {"prpContent": "..."}}}'

# Test task management operations
curl -X POST http://localhost:8787/mcp \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/call", "params": {"name": "getTasks", "arguments": {"limit": 5}}}'

# Test OpenAI API connectivity
curl -X POST http://localhost:8787/mcp \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/call", "params": {"name": "analyzePRPStructure", "arguments": {"prpContent": "test content"}}}'

# Expected: All operations work, OpenAI responses are structured correctly
# If errors: Check API keys, validate schemas, fix integration code
```

### Level 5: Database Operations Testing

```bash
# Test database schema creation
npm run db:migrate

# Test database connectivity and operations
curl -X POST http://localhost:8787/mcp \
  -H "Content-Type: application/json" \
  -d '{"method": "tools/call", "params": {"name": "listTables", "arguments": {}}}'

# Expected: Database tables exist, operations work correctly
# If errors: Fix schema issues, check connection settings
```

## Final Validation Checklist

### Core Functionality

- [ ] TypeScript compilation: `npm run type-check` passes
- [ ] Unit tests pass: `npm test` passes
- [ ] Local server starts: `wrangler dev` runs without errors
- [ ] MCP endpoint responds: `curl http://localhost:8787/mcp` returns server info
- [ ] OAuth flow works: Authentication redirects and completes successfully

### PRP Parser Specific

- [ ] OpenAI API integration: Can connect and get structured responses
- [ ] PRP parsing: Extracts tasks, goals, and documentation correctly
- [ ] Database operations: All CRUD operations work for PRPs and tasks
- [ ] Task management: Can create, read, update, delete tasks
- [ ] Tag system: Tag management and search functionality works
- [ ] Documentation management: Can store and retrieve PRP metadata

### Security & Performance

- [ ] Input validation: All tools validate inputs with Zod schemas
- [ ] SQL injection protection: Database queries are properly validated
- [ ] Permission checking: User access control works correctly
- [ ] Error handling: No sensitive information leaked in error messages
- [ ] OpenAI usage: Token usage is tracked and optimized

---

## Anti-Patterns to Avoid

### PRP Parser Specific

- ❌ Don't use regex for PRP parsing - always use OpenAI for intelligent extraction
- ❌ Don't skip input validation for PRP content - validate before processing
- ❌ Don't ignore OpenAI API errors - implement proper fallback strategies
- ❌ Don't store OpenAI responses without validation - verify structure first

### Database Design

- ❌ Don't create tables without proper relationships and constraints
- ❌ Don't skip indexes for frequently queried fields (status, priority, tags)
- ❌ Don't ignore database transaction boundaries for related operations

### Development Process

- ❌ Don't skip the validation loops - each level catches different issues
- ❌ Don't hardcode OpenAI model names - use environment variables
- ❌ Don't deploy without testing OpenAI integration thoroughly
- ❌ Don't ignore TypeScript errors - fix all type issues before deployment

## Quality Score: 9/10

**Confidence Level for One-Pass Implementation: High**

This PRP provides comprehensive context including:

- ✅ All necessary MCP patterns and existing codebase structure
- ✅ Detailed OpenAI integration patterns with error handling
- ✅ Complete database schema design for PRP and task management
- ✅ Step-by-step implementation tasks in logical order
- ✅ Executable validation gates for testing at each level
- ✅ Security considerations and anti-patterns to avoid
- ✅ Real code examples following existing project patterns

The implementation should succeed in one pass given the thorough context and clear guidance provided.
