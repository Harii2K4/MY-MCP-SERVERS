import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { Props } from "../types";
import { registerDatabaseTools } from "./database-tools";
import { registerPRPParserTools } from "./prp-parser-tools";
import { registerTaskManagementTools } from "./task-management-tools";
import { registerDocumentationTools } from "./documentation-tools";
import { registerTagManagementTools } from "./tag-management-tools";

/**
 * Register all tools based on user permissions
 */
export function registerAllTools(server: McpServer, env: Env, props: Props): void {
    // Core database tools (existing)
    registerDatabaseTools(server, env, props);
    
    // PRP Parser MCP tools
    registerPRPParserTools(server, env, props);
    registerTaskManagementTools(server, env, props);
    registerDocumentationTools(server, env, props);
    registerTagManagementTools(server, env, props);
    
    console.log(`Registered all PRP Parser MCP tools successfully`);
}