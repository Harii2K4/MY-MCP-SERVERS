import * as Sentry from "@sentry/cloudflare";
// Error handling helper for MCP tools with Sentry

export function handleError(error: unknown): { content: Array<{ type: "text"; text: string; isError?: boolean }> } {
    const eventId = Sentry.captureException(error);

    const errorMessage = [
        "**Error**",
        "There was a problem with your request.",
        "Please report the following to the support team:",
        `**Event ID**: ${eventId}`,
        process.env.NODE_ENV !== "production"
            ? error instanceof Error
                ? error.message
                : String(error)
            : "",
    ].join("\n\n");

    return {
        content: [
            {
                type: "text",
                text: errorMessage,
                isError: true,
            },
        ],
    };
}
