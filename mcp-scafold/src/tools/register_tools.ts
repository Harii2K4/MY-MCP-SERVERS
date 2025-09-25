import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { Props } from "../types";
import { registerDatabaseTools } from "./database-tools";

/**
 * Register all tools based on user permissions
 */
export function registerAllTools(server: McpServer, env: Env, props: Props): void {
    registerDatabaseTools(server, env, props);
}