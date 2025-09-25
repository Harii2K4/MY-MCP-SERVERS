import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { Props } from "../types";
import { registerDatabaseToolsWithSentry } from "./database-sentry";

/**
 * Register all MCP tools based on user permissions
 */
export function registerAllTools(server: McpServer, env: Env, props: Props) {
	// Register database tools
	registerDatabaseToolsWithSentry(server, env, props);
	
	// Future tools can be registered here
	// registerOtherTools(server, env, props);
}