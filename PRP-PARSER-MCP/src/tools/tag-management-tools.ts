/**
 * Tag Management Tools - Organize and search tasks using tags
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { Props } from "../types";
import { TagManagementSchema } from "../types/prp-types";
import { withDatabase } from "../database/utils";
import { addTaskTags, removeTaskTags, getTagHierarchy, searchTasksByTags, getTaskById } from "../database/prp-queries";
import { z } from "zod";

export function registerTagManagementTools(server: McpServer, env: Env, props: Props): void {
    
    // Tool 1: Manage Task Tags
    server.tool(
        "manageTaskTags",
        "Add, remove, or replace tags for a task. Supports batch operations and prevents duplicate tags.",
        TagManagementSchema.shape,
        async ({ taskId, action, tags }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    const task = await getTaskById(db, taskId);
                    if (!task) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Task with ID ${taskId} not found`
                            }]
                        };
                    }

                    const normalizedTags = tags.map(tag => tag.toLowerCase().trim());
                    
                    switch (action) {
                        case 'add':
                            await addTaskTags(db, taskId, normalizedTags);
                            break;
                        case 'remove':
                            await removeTaskTags(db, taskId, normalizedTags);
                            break;
                        case 'replace':
                            await removeTaskTags(db, taskId, task.tags);
                            await addTaskTags(db, taskId, normalizedTags);
                            break;
                    }

                    const updatedTask = await getTaskById(db, taskId);
                    
                    console.log(`[${props.login}] ${action} tags for task: ${task.title}`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully ${action}ed tags for task: ${task.title}

                            **Task ID:** ${taskId}
                            **Action:** ${action}
                            **Previous Tags:** ${task.tags.join(', ')}
                            **New Tags:** ${(updatedTask?.tags || []).join(', ')}
                            **Modified By:** ${props.login}`
                        }]
                    };
                });
            } catch (error) {
                console.error(`[${props.login}] Error managing tags:`, error);
                let errorMessage="";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to manage tags: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 2: Search Tasks by Tags
    server.tool(
        "searchTasksByTag",
        "Find tasks using tag-based filtering with pagination support.",
        {
            tags: z.array(z.string().min(1)).min(1, "At least one tag required"),
            limit: z.number().min(1).max(100).default(10),
            offset: z.number().min(0).default(0)
        },
        async ({ tags, limit, offset }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    const normalizedTags = tags.map(tag => tag.toLowerCase().trim());
                    const tasks = await searchTasksByTags(db, normalizedTags, limit, offset);
                    
                    const summary = {
                        searchTags: normalizedTags,
                        resultsFound: tasks.length,
                        byStatus: tasks.reduce((acc, task) => {
                            acc[task.status] = (acc[task.status] || 0) + 1;
                            return acc;
                        }, {} as Record<string, number>),
                        byPriority: tasks.reduce((acc, task) => {
                            acc[task.priority] = (acc[task.priority] || 0) + 1;
                            return acc;
                        }, {} as Record<string, number>)
                    };

                    console.log(`[${props.login}] Searched tasks by tags: ${normalizedTags.join(', ')} - ${tasks.length} results`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Found ${tasks.length} tasks with tags: ${normalizedTags.join(', ')}

                            **Tasks:**
                            \`\`\`json
                            ${JSON.stringify(tasks, null, 2)}
                            \`\`\`

                            **Summary:**
                            \`\`\`json
                            ${JSON.stringify(summary, null, 2)}
                            \`\`\`

                            **Pagination:**
                            \`\`\`json
                            ${JSON.stringify({ limit, offset, hasMore: tasks.length === limit }, null, 2)}
                            \`\`\``
                        }]
                    };
                });
            } catch (error) {
                console.error(`[${props.login}] Error searching by tags:`, error);
                let errorMessage="";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to search by tags: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 3: Get Tag Hierarchy
    server.tool(
        "getTagHierarchy",
        "Retrieve all tags with their usage statistics for organization and analysis.",
        {},
        async () => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    const tagStats = await getTagHierarchy(db);
                    
                    const analysis = {
                        totalUniqueTags: tagStats.length,
                        totalUsages: tagStats.reduce((sum, tag) => sum + tag.usageCount, 0),
                        mostUsedTags: tagStats.slice(0, 10),
                        averageUsagePerTag: tagStats.length > 0 
                            ? (tagStats.reduce((sum, tag) => sum + tag.usageCount, 0) / tagStats.length).toFixed(2)
                            : 0,
                        singleUseTags: tagStats.filter(tag => tag.usageCount === 1).length
                    };

                    console.log(`[${props.login}] Retrieved tag hierarchy - ${tagStats.length} unique tags`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Retrieved ${tagStats.length} unique tags with usage statistics

                            **Tags:**
                            \`\`\`json
                            ${JSON.stringify(tagStats, null, 2)}
                            \`\`\`

                            **Analysis:**
                            \`\`\`json
                            ${JSON.stringify(analysis, null, 2)}
                            \`\`\``
                        }]
                    };
                });
            } catch (error) {
                console.error(`[${props.login}] Error getting tag hierarchy:`, error);
                let errorMessage="";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to get tag hierarchy: ${errorMessage}`
                    }]
                };
            }
        }
    );
}
