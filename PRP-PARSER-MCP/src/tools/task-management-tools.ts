/**
 * Task Management Tools - CRUD operations for tasks with filtering and relationships
 * Provides comprehensive task management functionality for PRP-derived tasks
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { 
    Props
} from "../types";
import { 
    CreateTaskSchema,
    UpdateTaskSchema,
    TaskFilterSchema,
    PRPSchemas
} from "../types/prp-types";
import { withDatabase } from "../database/utils";
import { 
    createTask,
    getTasksWithFilters,
    getTaskById,
    updateTask,
    deleteTask
} from "../database/prp-queries";
import { z } from "zod";

/**
 * Register all task management tools
 */
export function registerTaskManagementTools(server: McpServer, env: Env, props: Props): void {
    
    // Tool 1: Create Task - Create a new task associated with a PRP
    server.tool(
        "createTask",
        "Create a new task with comprehensive metadata. Tasks must be associated with a PRP and can include dependencies, estimates, and tags.",
        CreateTaskSchema.shape,
        async (taskData) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Validate the task data
                    const validatedData = CreateTaskSchema.parse(taskData);
                    
                    // Create the task
                    const taskId = await createTask(db, validatedData);
                    
                    // Retrieve the created task with full details
                    const createdTask = await getTaskById(db, taskId);
                    
                    console.log(`[${props.login}] Created task: ${createdTask?.title} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully created task: ${createdTask?.title || 'Unknown'}

                            **Task ID:** ${taskId}
                            **Task:**
                            \`\`\`json
                            ${JSON.stringify(createdTask, null, 2)}
                            \`\`\`

                            **Created By:** ${props.login}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error creating task:`, error);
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
                        text: `**Database Error:** Failed to create task: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 2: Get Tasks - Retrieve tasks with filtering and pagination
    server.tool(
        "getTasks",
        "Retrieve tasks with advanced filtering options including PRP association, status, priority, and tags. Supports pagination for large datasets.",
        TaskFilterSchema.shape,
        async (filters) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Validate filters
                    const validatedFilters = TaskFilterSchema.parse(filters);
                    
                    // Get tasks with filters
                    const tasks = await getTasksWithFilters(db, validatedFilters);
                    
                    // Generate summary statistics
                    const summary = {
                        totalRetrieved: tasks.length,
                        byStatus: tasks.reduce((acc, task) => {
                            acc[task.status] = (acc[task.status] || 0) + 1;
                            return acc;
                        }, {} as Record<string, number>),
                        byPriority: tasks.reduce((acc, task) => {
                            acc[task.priority] = (acc[task.priority] || 0) + 1;
                            return acc;
                        }, {} as Record<string, number>),
                        totalEstimatedHours: tasks.reduce((sum, task) => 
                            sum + (task.estimatedHours || 0), 0),
                        uniqueTags: [...new Set(tasks.flatMap(task => task.tags))],
                        hasMore: tasks.length === validatedFilters.limit
                    };

                    console.log(`[${props.login}] Retrieved ${tasks.length} tasks with filters:`, validatedFilters);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Found ${tasks.length} tasks matching criteria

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
                            ${JSON.stringify({ limit: validatedFilters.limit, offset: validatedFilters.offset, hasMore: tasks.length === validatedFilters.limit }, null, 2)}
                            \`\`\``
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error retrieving tasks:`, error);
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
                        text: `**Database Error:** Failed to get tasks: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 3: Get Task Details - Get comprehensive details of a specific task
    server.tool(
        "getTaskDetails",
        "Retrieve detailed information about a specific task including its relationships, dependencies, and full metadata.",
        {
            taskId: z.number().min(1, "Task ID must be a positive number")
        },
        async ({ taskId }) => {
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

                    // Get dependency details if any
                    interface DependencyDetail {
                        id: number;
                        title: string;
                        status: 'pending' | 'in_progress' | 'completed' | 'blocked';
                    }
                    
                    let dependencyDetails: DependencyDetail[] = [];
                    if (task.dependencies && task.dependencies.length > 0) {
                        const dependencyPromises = task.dependencies.map(depId => getTaskById(db, depId));
                        const dependencies = await Promise.all(dependencyPromises);
                        dependencyDetails = dependencies
                            .filter(dep => dep !== null)
                            .map(dep => ({ 
                                id: dep!.id, 
                                title: dep!.title, 
                                status: dep!.status 
                            }));
                    }

                    // Get dependent tasks (tasks that depend on this one)
                    const dependentTasks = await getTasksWithFilters(db, {
                        limit: 50,
                        offset: 0
                    });
                    
                    interface DependentTask {
                        id: number;
                        title: string;
                        status: 'pending' | 'in_progress' | 'completed' | 'blocked';
                    }
                    
                    const dependents: DependentTask[] = dependentTasks
                        .filter(t => t.dependencies.includes(taskId))
                        .map(t => ({ id: t.id, title: t.title, status: t.status }));

                    const analysis = {
                        hasDescription: !!task.description,
                        hasEstimate: !!task.estimatedHours,
                        hasDependencies: task.dependencies.length > 0,
                        hasDependents: dependents.length > 0,
                        tagCount: task.tags.length,
                        isBlocked: task.status === 'blocked' || 
                                  (task.dependencies.length > 0 && 
                                   dependencyDetails.some(dep => dep.status !== 'completed'))
                    };

                    console.log(`[${props.login}] Retrieved task details for: ${task.title} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Retrieved task details for: ${task.title}

                            **Task:**
                            \`\`\`json
                            ${JSON.stringify(task, null, 2)}
                            \`\`\`

                            **Relationships:**
                            \`\`\`json
                            ${JSON.stringify({ dependencies: dependencyDetails, dependents }, null, 2)}
                            \`\`\`

                            **Analysis:**
                            \`\`\`json
                            ${JSON.stringify(analysis, null, 2)}
                            \`\`\``
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error retrieving task details:`, error);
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
                        text: `**Database Error:** Failed to retrieve task details: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 4: Update Task - Modify existing task information
    server.tool(
        "updateTask",
        "Update an existing task with new information. Can modify title, description, status, priority, estimates, and metadata.",
        {
            taskId: z.number().min(1, "Task ID must be a positive number"),
            updates: UpdateTaskSchema.shape
        },
        async ({ taskId, updates }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Validate updates
                    const validatedUpdates = UpdateTaskSchema.parse(updates);
                    
                    // Check if task exists first
                    const existingTask = await getTaskById(db, taskId);
                    if (!existingTask) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Task with ID ${taskId} not found`
                            }]
                        };
                    }

                    // Perform the update
                    const updateSuccessful = await updateTask(db, taskId, validatedUpdates);
                    
                    if (!updateSuccessful) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** No changes were made to the task`
                            }]
                        };
                    }

                    // Get updated task details
                    const updatedTask = await getTaskById(db, taskId);
                    
                    const changesSummary = Object.keys(validatedUpdates).map(key => {
                        const oldValue = existingTask[key as keyof typeof existingTask];
                        const newValue = validatedUpdates[key as keyof typeof validatedUpdates];
                        return {
                            field: key,
                            oldValue,
                            newValue
                        };
                    });

                    console.log(`[${props.login}] Updated task: ${updatedTask?.title || 'Unknown'} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully updated task: ${updatedTask?.title || 'Unknown'}

                            **Updated By:** ${props.login}
                            **Updated At:** ${new Date().toISOString()}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error updating task:`, error);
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
                        text: `**Database Error:** Failed to update task: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 5: Delete Task - Remove a task and its associations
    server.tool(
        "deleteTask",
        "Delete a task permanently. This will also remove all associated tags and update dependent tasks. Use with caution as this action cannot be undone.",
        {
            taskId: z.number().min(1, "Task ID must be a positive number"),
            confirmDelete: z.boolean().default(false)
        },
        async ({ taskId, confirmDelete }) => {
            try {
                if (!confirmDelete) {
                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Error:** Delete confirmation required. Set confirmDelete to true to proceed with deletion.`
                        }]
                    };
                }

                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Get task details before deletion for the response
                    const taskToDelete = await getTaskById(db, taskId);
                    if (!taskToDelete) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Task with ID ${taskId} not found`
                            }]
                        };
                    }

                    // Check for dependent tasks
                    const allTasks = await getTasksWithFilters(db, { limit: 1000, offset: 0 });
                    const dependentTasks = allTasks.filter(t => t.dependencies.includes(taskId));
                    
                    if (dependentTasks.length > 0) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Cannot delete task. ${dependentTasks.length} other task(s) depend on this task: ${
                                    dependentTasks.map(t => `"${t.title}" (ID: ${t.id})`).join(', ')
                                }`
                            }]
                        };
                    }

                    // Perform deletion
                    const deleteSuccessful = await deleteTask(db, taskId);
                    
                    if (!deleteSuccessful) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Task deletion failed - task may not exist`
                            }]
                        };
                    }

                    console.log(`[${props.login}] Deleted task: ${taskToDelete.title} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully deleted task: ${taskToDelete.title}

                            **Deleted Task:**
                            \`\`\`json
                            ${JSON.stringify({ id: taskToDelete.id, title: taskToDelete.title, prpId: taskToDelete.prpId }, null, 2)}
                            \`\`\`

                            **Deleted By:** ${props.login}
                            **Deleted At:** ${new Date().toISOString()}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error deleting task:`, error);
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
                        text: `**Database Error:** Failed to delete task: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 6: List All Tasks - Get comprehensive overview of all tasks
    server.tool(
        "listAllTasks",
        "Get a comprehensive overview of all tasks with statistics and groupings. Useful for project management and reporting.",
        {
            groupBy: z.enum(['status', 'priority', 'prp', 'none']).default('status'),
            includeSummary: z.boolean().default(true)
        },
        async ({ groupBy, includeSummary }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Get all tasks
                    const allTasks = await getTasksWithFilters(db, { 
                        limit: 1000, 
                        offset: 0 
                    });

                    let groupedTasks: Record<string, typeof allTasks> = {};
                    
                    // Group tasks based on selected criterion
                    if (groupBy === 'none') {
                        groupedTasks['all'] = allTasks;
                    } else {
                        groupedTasks = allTasks.reduce((groups, task) => {
                            const rawValue = task[groupBy as keyof typeof task];
                            const groupKey = rawValue !== null && rawValue !== undefined ? String(rawValue) : 'unknown';
                            if (!groups[groupKey]) groups[groupKey] = [];
                            groups[groupKey].push(task);
                            return groups;
                        }, {} as Record<string, typeof allTasks>);
                    }

                    let summary = {};
                    if (includeSummary) {
                        summary = {
                            totalTasks: allTasks.length,
                            byStatus: {
                                pending: allTasks.filter(t => t.status === 'pending').length,
                                in_progress: allTasks.filter(t => t.status === 'in_progress').length,
                                completed: allTasks.filter(t => t.status === 'completed').length,
                                blocked: allTasks.filter(t => t.status === 'blocked').length
                            },
                            byPriority: {
                                high: allTasks.filter(t => t.priority === 'high').length,
                                medium: allTasks.filter(t => t.priority === 'medium').length,
                                low: allTasks.filter(t => t.priority === 'low').length
                            },
                            totalEstimatedHours: allTasks.reduce((sum, t) => sum + (t.estimatedHours || 0), 0),
                            completionRate: allTasks.length > 0 
                                ? (allTasks.filter(t => t.status === 'completed').length / allTasks.length * 100).toFixed(1) 
                                : 0,
                            avgTasksPerPRP: allTasks.length > 0 
                                ? (allTasks.length / new Set(allTasks.map(t => t.prpId)).size).toFixed(1)
                                : 0,
                            topTags: Object.entries(
                                allTasks.flatMap(t => t.tags).reduce((acc, tag) => {
                                    acc[tag] = (acc[tag] || 0) + 1;
                                    return acc;
                                }, {} as Record<string, number>)
                            )
                            .sort(([,a], [,b]) => b - a)
                            .slice(0, 10)
                            .map(([tag, count]) => ({ tag, count }))
                        };
                    }

                    console.log(`[${props.login}] Listed all tasks - Total: ${allTasks.length}, Grouped by: ${groupBy}`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Retrieved ${allTasks.length} tasks grouped by ${groupBy}

                            **Grouped Tasks:**
                            \`\`\`json
                            ${JSON.stringify(groupedTasks, null, 2)}
                            \`\`\`

                            **Summary:**
                            \`\`\`json
                            ${JSON.stringify(summary, null, 2)}
                            \`\`\`

                            **Group By:** ${groupBy}
                            **Timestamp:** ${new Date().toISOString()}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error listing all tasks:`, error);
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
                        text: `**Database Error:** Failed to list all tasks: ${errorMessage}`
                    }]
                };
            }
        }
    );
}
