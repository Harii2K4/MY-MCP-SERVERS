import OAuthProvider from "@cloudflare/workers-oauth-provider";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { McpAgent } from "agents/mcp";
import { GitHubHandler } from "./github-handler";
import { closeDb } from "./database/connection";
import { Connection } from "agents";
import { registerAllTools } from "./tools/register_tools_sentry";
import { Props } from "./types";
import * as Sentry from "@sentry/cloudflare";

function getSentryConfig(env: Env) {
	return {
	  dsn: (env as any).SENTRY_DSN,
      
	  // Set tracesSampleRate to 1.0 to capture 100% of transactions for performance monitoring.
	  
	  tracesSampleRate: 1,
	};
}

class MyMCPBase extends McpAgent<Env, Record<string, never>, Props> {
	server = new McpServer({
		name: "Github OAuth Proxy Demo",
		version: "1.0.0",
	});
	

	/**
	 * Cleanup database connections when Durable Object is shutting down
	 */
	async cleanup(): Promise<void> {
		try {
			await closeDb();
			console.log('Database connections closed successfully');
		} catch (error) {
			console.error('Error during database cleanup:', error);
		}
	}
	async onClose(conn: Connection, _code: number, _reason: string, _wasClean: boolean): Promise<void> {
		await this.cleanup();
	}
    
		
	
	async init() {
		//Register all the tools based on user permissions
         // Ensure props is available before using it
		 if (!this.props) {
            throw new Error('Props not initialized. Make sure OAuth authentication is complete.');
        }
		registerAllTools(this.server, this.env, this.props);
		
	}
};
	
export const MyMCP = Sentry.instrumentDurableObjectWithSentry(
	getSentryConfig,
	MyMCPBase
);

console.log("MyMCP initialized successfully with Sentry");

const worker = new OAuthProvider({
	// NOTE - during the summer 2025, the SSE protocol was deprecated and replaced by the Streamable-HTTP protocol
	// https://developers.cloudflare.com/agents/model-context-protocol/transport/#mcp-server-with-authentication
	apiHandlers: {
		"/sse": MyMCP.serveSSE("/sse"), // deprecated SSE protocol - use /mcp instead
		"/mcp": MyMCP.serve("/mcp"), // Streamable-HTTP protocol
	},
	authorizeEndpoint: "/authorize",
	clientRegistrationEndpoint: "/register",
	defaultHandler: GitHubHandler as any,
	tokenEndpoint: "/token",
});
console.log("Worker initialized successfully");

export default Sentry.withSentry(
	getSentryConfig,
	worker,
  ) satisfies ExportedHandler<Env>;
