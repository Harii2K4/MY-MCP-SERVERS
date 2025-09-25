/**
 * Documentation Management Tools - Manage PRP and task documentation
 * Provides tools for storing, retrieving, and updating documentation associated with PRPs and tasks
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { 
    Props
} from "../types";
import { withDatabase } from "../database/utils";
import { 
    getPRPById,
    updatePRP,
    getTaskById,
    updateTask
} from "../database/prp-queries";
import { z } from "zod";

// Documentation-specific schemas
const DocumentationUpdateSchema = z.object({
    goals: z.array(z.string().min(1)).optional(),
    targetUsers: z.array(z.string().min(1)).optional(),
    successCriteria: z.array(z.string().min(1)).optional(),
    metadata: z.record(z.any()).optional(),
    notes: z.string().max(5000).optional()
});

const TaskDocumentationSchema = z.object({
    description: z.string().max(2000).optional(),
    acceptanceCriteria: z.array(z.string().min(1)).optional(),
    technicalNotes: z.string().max(1000).optional(),
    references: z.array(z.string().url()).optional(),
    metadata: z.record(z.any()).optional()
});

/**
 * Register all documentation management tools
 */
export function registerDocumentationTools(server: McpServer, env: Env, props: Props): void {
    
    // Tool 1: Get PRP Documentation - Retrieve documentation metadata for a PRP
    server.tool(
        "getPRPDocumentation",
        "Retrieve comprehensive documentation associated with a PRP including goals, success criteria, target users, and metadata.",
        {
            prpId: z.number().min(1, "PRP ID must be a positive number"),
            includeContent: z.boolean().default(false)
        },
        async ({ prpId, includeContent }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    const prp = await getPRPById(db, prpId);
                    
                    if (!prp) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** PRP with ID ${prpId} not found`
                            }]
                        };
                    }

                    // Build documentation response
                    const documentation = {
                        id: prp.id,
                        title: prp.title,
                        goals: prp.goals,
                        targetUsers: prp.targetUsers,
                        successCriteria: prp.successCriteria,
                        complexity: prp.complexity,
                        estimatedDuration: prp.estimatedDuration,
                        metadata: prp.metadata,
                        createdBy: prp.createdBy,
                        createdAt: prp.createdAt,
                        updatedAt: prp.updatedAt,
                        ...(includeContent && { content: prp.content })
                    };

                    // Generate documentation statistics
                    const stats = {
                        goalCount: prp.goals.length,
                        targetUserCount: prp.targetUsers.length,
                        successCriteriaCount: prp.successCriteria.length,
                        hasMetadata: Object.keys(prp.metadata).length > 0,
                        contentLength: prp.content.length,
                        wordCount: prp.content.split(/\s+/).length,
                        lastModified: prp.updatedAt.toISOString(),
                        daysSinceCreation: Math.floor((Date.now() - prp.createdAt.getTime()) / (1000 * 60 * 60 * 24))
                    };

                    console.log(`[${props.login}] Retrieved documentation for PRP: ${prp.title} (ID: ${prpId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Database Operation Executed Successfully**

                        **Retrieved ${prp.title} PRP:**
                        \`\`\`json
                        ${JSON.stringify(documentation, null, 2)}
                        \`\`\`

                        **Statistics:**
                        \`\`\`json
                        ${JSON.stringify(stats, null, 2)}
                        \`\`\`

                        **Created By:**
                        \`\`\`json
                        ${JSON.stringify({ createdBy: props.login }, null, 2)}
                        \`\`\``,    
                    }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error retrieving PRP documentation:`, error);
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
                        text: `**Database Error:** Failed to retrieve PRP documentation: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 2: Update PRP Documentation - Modify PRP documentation metadata
    server.tool(
        "updatePRPDocumentation",
        "Update documentation metadata for a PRP including goals, target users, success criteria, and additional notes.",
        {
            prpId: z.number().min(1, "PRP ID must be a positive number"),
            updates: DocumentationUpdateSchema.shape,
            addToExisting: z.boolean().default(true)
        },
        async ({ prpId, updates, addToExisting }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Check if PRP exists
                    const existingPRP = await getPRPById(db, prpId);
                    if (!existingPRP) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** PRP with ID ${prpId} not found`
                            }]
                        };
                    }

                    // Prepare update data
                    const updateData: any = {};
                    
                    if (updates.goals) {
                        updateData.goals = addToExisting 
                            ? [...existingPRP.goals, ...updates.goals].filter((goal, index, self) => self.indexOf(goal) === index)
                            : updates.goals;
                    }
                    
                    if (updates.targetUsers) {
                        updateData.targetUsers = addToExisting
                            ? [...existingPRP.targetUsers, ...updates.targetUsers].filter((user, index, self) => self.indexOf(user) === index)
                            : updates.targetUsers;
                    }
                    
                    if (updates.successCriteria) {
                        updateData.successCriteria = addToExisting
                            ? [...existingPRP.successCriteria, ...updates.successCriteria].filter((criteria, index, self) => self.indexOf(criteria) === index)
                            : updates.successCriteria;
                    }
                    
                    if (updates.metadata) {
                        updateData.metadata = addToExisting
                            ? { ...existingPRP.metadata, ...updates.metadata }
                            : updates.metadata;
                        
                        // Add notes to metadata if provided
                        if (updates.notes) {
                            updateData.metadata = {
                                ...updateData.metadata,
                                notes: updates.notes,
                                lastNotesUpdate: new Date().toISOString(),
                                notesUpdatedBy: props.login
                            };
                        }
                    } else if (updates.notes) {
                        updateData.metadata = {
                            ...existingPRP.metadata,
                            notes: updates.notes,
                            lastNotesUpdate: new Date().toISOString(),
                            notesUpdatedBy: props.login
                        };
                    }

                    // Perform the update
                    const updateSuccessful = await updatePRP(db, prpId, updateData);
                    
                    if (!updateSuccessful) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** No changes were made to the PRP documentation`
                            }]
                        };
                    }

                    // Get updated PRP
                    const updatedPRP = await getPRPById(db, prpId);
                    
                    const changesSummary = {
                        goalsChanged: updates.goals ? (addToExisting ? 'added' : 'replaced') : false,
                        targetUsersChanged: updates.targetUsers ? (addToExisting ? 'added' : 'replaced') : false,
                        successCriteriaChanged: updates.successCriteria ? (addToExisting ? 'added' : 'replaced') : false,
                        metadataChanged: updates.metadata ? 'updated' : false,
                        notesChanged: updates.notes ? 'updated' : false
                    };

                    console.log(`[${props.login}] Updated documentation for PRP: ${updatedPRP?.title} (ID: ${prpId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully updated documentation for PRP: ${updatedPRP?.title}

                            **Changes:**
                            \`\`\`json
                            ${JSON.stringify(changesSummary, null, 2)}
                            \`\`\`

                            **Updated PRP:**
                            \`\`\`json
                            ${JSON.stringify(updatedPRP, null, 2)}
                            \`\`\`

                            **Updated By:** ${props.login}
                            **Updated At:** ${new Date().toISOString()}`,
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error updating PRP documentation:`, error);
                let errorMessage = "";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to update PRP documentation: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 3: Get Task Documentation - Retrieve documentation for a specific task
    server.tool(
        "getTaskDocumentation",
        "Retrieve comprehensive documentation for a specific task including description, acceptance criteria, and technical notes.",
        {
            taskId: z.number().min(1, "Task ID must be a positive number"),
            includeRelated: z.boolean().default(true)
        },
        async ({ taskId, includeRelated }) => {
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

                    // Extract documentation from task metadata
                    const documentation = {
                        id: task.id,
                        title: task.title,
                        description: task.description,
                        acceptanceCriteria: task.metadata?.acceptanceCriteria || [],
                        technicalNotes: task.metadata?.technicalNotes || '',
                        references: task.metadata?.references || [],
                        tags: task.tags,
                        category: task.metadata?.category,
                        estimatedHours: task.estimatedHours,
                        priority: task.priority,
                        status: task.status,
                        dependencies: task.dependencies,
                        createdAt: task.createdAt,
                        updatedAt: task.updatedAt
                    };

                    let relatedInfo = {};
                    if (includeRelated) {
                        // Get PRP information
                        const prp = await getPRPById(db, task.prpId);
                        relatedInfo = {
                            prp: prp ? {
                                id: prp.id,
                                title: prp.title,
                                complexity: prp.complexity
                            } : null
                        };
                    }

                    // Generate documentation statistics
                    const stats = {
                        hasDescription: !!task.description,
                        hasAcceptanceCriteria: (task.metadata?.acceptanceCriteria || []).length > 0,
                        hasTechnicalNotes: !!(task.metadata?.technicalNotes),
                        hasReferences: (task.metadata?.references || []).length > 0,
                        tagCount: task.tags.length,
                        descriptionLength: task.description?.length || 0,
                        estimateProvided: !!task.estimatedHours,
                        hasDependencies: task.dependencies.length > 0
                    };

                    console.log(`[${props.login}] Retrieved documentation for task: ${task.title} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Retrieved documentation for task: ${task.title}

                            **Documentation:**
                            \`\`\`json
                            ${JSON.stringify(documentation, null, 2)}
                            \`\`\`

                            **Statistics:**
                            \`\`\`json
                            ${JSON.stringify(stats, null, 2)}
                            \`\`\`
                            ${includeRelated ? `
                            **Related Information:**
                            \`\`\`json
                            ${JSON.stringify(relatedInfo, null, 2)}
                            \`\`\`` : ''}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error retrieving task documentation:`, error);
                let errorMessage = "";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to retrieve task documentation: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 4: Add Task Information - Append additional documentation to a task
    server.tool(
        "addTaskInformation",
        "Add or update documentation information for a task including acceptance criteria, technical notes, and references.",
        {
            taskId: z.number().min(1, "Task ID must be a positive number"),
            information: TaskDocumentationSchema.shape,
            mergeMode: z.enum(['append', 'replace', 'merge']).default('merge')
        },
        async ({ taskId, information, mergeMode }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Check if task exists
                    const existingTask = await getTaskById(db, taskId);
                    if (!existingTask) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** Task with ID ${taskId} not found`
                            }]
                        };
                    }

                    // Prepare update data based on merge mode
                    const currentMetadata = existingTask.metadata || {};
                    let newMetadata = { ...currentMetadata };

                    // Handle description update
                    const updateData: any = {};
                    if (information.description !== undefined) {
                        updateData.description = information.description;
                    }

                    // Handle metadata updates
                    if (information.acceptanceCriteria) {
                        const currentCriteria = currentMetadata.acceptanceCriteria || [];
                        switch (mergeMode) {
                            case 'append':
                                newMetadata.acceptanceCriteria = [...currentCriteria, ...information.acceptanceCriteria];
                                break;
                            case 'replace':
                                newMetadata.acceptanceCriteria = information.acceptanceCriteria;
                                break;
                            case 'merge':
                                newMetadata.acceptanceCriteria = [...new Set([...currentCriteria, ...information.acceptanceCriteria])];
                                break;
                        }
                    }

                    if (information.technicalNotes) {
                        const currentNotes = currentMetadata.technicalNotes || '';
                        switch (mergeMode) {
                            case 'append':
                                newMetadata.technicalNotes = currentNotes ? `${currentNotes}\n\n${information.technicalNotes}` : information.technicalNotes;
                                break;
                            case 'replace':
                            case 'merge':
                                newMetadata.technicalNotes = information.technicalNotes;
                                break;
                        }
                    }

                    if (information.references) {
                        const currentReferences = currentMetadata.references || [];
                        switch (mergeMode) {
                            case 'append':
                                newMetadata.references = [...currentReferences, ...information.references];
                                break;
                            case 'replace':
                                newMetadata.references = information.references;
                                break;
                            case 'merge':
                                newMetadata.references = [...new Set([...currentReferences, ...information.references])];
                                break;
                        }
                    }

                    // Merge additional metadata
                    if (information.metadata) {
                        newMetadata = mergeMode === 'replace' 
                            ? { ...information.metadata, ...newMetadata } // Keep the documentation fields we just processed
                            : { ...newMetadata, ...information.metadata };
                    }

                    // Add tracking information
                    newMetadata.lastDocumentationUpdate = new Date().toISOString();
                    newMetadata.documentationUpdatedBy = props.login;

                    updateData.metadata = newMetadata;

                    // Perform the update
                    const updateSuccessful = await updateTask(db, taskId, updateData);
                    
                    if (!updateSuccessful) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** No changes were made to the task documentation`
                            }]
                        };
                    }

                    // Get updated task
                    const updatedTask = await getTaskById(db, taskId);
                    
                    const changesSummary = {
                        descriptionUpdated: information.description !== undefined,
                        acceptanceCriteriaUpdated: !!information.acceptanceCriteria,
                        technicalNotesUpdated: !!information.technicalNotes,
                        referencesUpdated: !!information.references,
                        metadataUpdated: !!information.metadata,
                        mergeMode
                    };

                    console.log(`[${props.login}] Added information to task: ${updatedTask?.title} (ID: ${taskId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Successfully updated documentation for task: ${updatedTask?.title}

                            **Changes:**
                            \`\`\`json
                            ${JSON.stringify(changesSummary, null, 2)}
                            \`\`\`

                            **Updated Task:**
                            \`\`\`json
                            ${JSON.stringify(updatedTask, null, 2)}
                            \`\`\`

                            **Updated By:** ${props.login}
                            **Updated At:** ${new Date().toISOString()}`,
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error adding task information:`, error);
                let errorMessage = "";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to add task information: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 5: Generate Documentation Report - Create comprehensive documentation summary
    server.tool(
        "generateDocumentationReport",
        "Generate a comprehensive documentation report for a PRP including all tasks, completeness analysis, and recommendations.",
        {
            prpId: z.number().min(1, "PRP ID must be a positive number"),
            includeTaskDetails: z.boolean().default(true),
            format: z.enum(['summary', 'detailed']).default('detailed')
        },
        async ({ prpId, includeTaskDetails, format }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Get PRP details
                    const prp = await getPRPById(db, prpId);
                    if (!prp) {
                        return {
                            content: [{
                                type: "text" as const,
                                text: `**Error:** PRP with ID ${prpId} not found`
                            }]
                        };
                    }

                    // Get all tasks for this PRP
                    const tasks = await db`
                        SELECT 
                            t.id, t.title, t.description, t.status, t.priority,
                            t.estimated_hours, t.metadata, t.dependencies,
                            ARRAY_AGG(tt.tag_name ORDER BY tt.tag_name) FILTER (WHERE tt.tag_name IS NOT NULL) as tags
                        FROM tasks t
                        LEFT JOIN task_tags tt ON t.id = tt.task_id
                        WHERE t.prp_id = ${prpId}
                        GROUP BY t.id, t.title, t.description, t.status, t.priority,
                                 t.estimated_hours, t.metadata, t.dependencies
                        ORDER BY t.task_order, t.created_at
                    `;

                    // Generate report
                    const report = {
                        prp: {
                            id: prp.id,
                            title: prp.title,
                            complexity: prp.complexity,
                            estimatedDuration: prp.estimatedDuration,
                            createdBy: prp.createdBy,
                            createdAt: prp.createdAt,
                            ...(format === 'detailed' && {
                                goals: prp.goals,
                                targetUsers: prp.targetUsers,
                                successCriteria: prp.successCriteria,
                                metadata: prp.metadata
                            })
                        },
                        taskSummary: {
                            totalTasks: tasks.length,
                            byStatus: tasks.reduce((acc, task) => {
                                acc[task.status] = (acc[task.status] || 0) + 1;
                                return acc;
                            }, {} as Record<string, number>),
                            byPriority: tasks.reduce((acc, task) => {
                                acc[task.priority] = (acc[task.priority] || 0) + 1;
                                return acc;
                            }, {} as Record<string, number>),
                            totalEstimatedHours: tasks.reduce((sum, task) => sum + (task.estimated_hours || 0), 0),
                            completionRate: tasks.length > 0 
                                ? (tasks.filter(t => t.status === 'completed').length / tasks.length * 100).toFixed(1) 
                                : 0
                        },
                        documentationCompleteness: {
                            prpGoals: prp.goals.length,
                            prpTargetUsers: prp.targetUsers.length,
                            prpSuccessCriteria: prp.successCriteria.length,
                            tasksWithDescription: tasks.filter(t => t.description).length,
                            tasksWithEstimates: tasks.filter(t => t.estimated_hours).length,
                            tasksWithAcceptanceCriteria: tasks.filter(t => t.metadata?.acceptanceCriteria?.length > 0).length,
                            completenessScore: Math.round(
                                ((prp.goals.length > 0 ? 20 : 0) +
                                 (prp.targetUsers.length > 0 ? 15 : 0) +
                                 (prp.successCriteria.length > 0 ? 15 : 0) +
                                 (tasks.filter(t => t.description).length / tasks.length * 25) +
                                 (tasks.filter(t => t.estimated_hours).length / tasks.length * 25))
                            )
                        },
                        ...(includeTaskDetails && format === 'detailed' && {
                            tasks: tasks.map(task => ({
                                id: task.id,
                                title: task.title,
                                description: task.description,
                                status: task.status,
                                priority: task.priority,
                                estimatedHours: task.estimated_hours,
                                tags: task.tags || [],
                                hasAcceptanceCriteria: !!(task.metadata?.acceptanceCriteria?.length),
                                hasTechnicalNotes: !!(task.metadata?.technicalNotes),
                                dependencyCount: task.dependencies?.length || 0
                            }))
                        }),
                        recommendations: [
                            ...(prp.goals.length === 0 ? ['Add clear project goals'] : []),
                            ...(prp.targetUsers.length === 0 ? ['Define target users and personas'] : []),
                            ...(prp.successCriteria.length === 0 ? ['Specify measurable success criteria'] : []),
                            ...(tasks.filter(t => !t.description).length > 0 ? [`${tasks.filter(t => !t.description).length} tasks need descriptions`] : []),
                            ...(tasks.filter(t => !t.estimated_hours).length > 0 ? [`${tasks.filter(t => !t.estimated_hours).length} tasks need time estimates`] : [])
                        ]
                    };

                    console.log(`[${props.login}] Generated documentation report for PRP: ${prp.title} (ID: ${prpId})`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Success:** Generated documentation report for PRP: ${prp.title}

                            **Report:**
                            \`\`\`json
                            ${JSON.stringify(report, null, 2)}
                            \`\`\`

                            **Generated By:** ${props.login}
                            **Generated At:** ${new Date().toISOString()}`
                        }]
                    };
                });

            } catch (error) {
                console.error(`[${props.login}] Error generating documentation report:`, error);
                let errorMessage = "";
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                else{
                    errorMessage = String(error);
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to generate documentation report: ${errorMessage}`
                    }]
                };
            }
        }
    );
}
