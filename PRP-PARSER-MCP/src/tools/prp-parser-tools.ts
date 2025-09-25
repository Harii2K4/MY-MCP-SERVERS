/**
 * PRP Parser Tools - OpenAI-powered PRP parsing and analysis tools
 * Provides intelligent extraction of tasks, goals, and documentation from PRP files
 */

import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { 
    Props 
} from "../types";
import { 
    ParsePRPInputSchema,
    ExtractTasksInputSchema,
    AnalyzePRPStructureInputSchema
} from "../types/openai-types";
import { withDatabase } from "../database/utils";
import { createOpenAIManager, validatePRPContent, handleOpenAIError } from "../database/openai-utils";
import { createPRP, createTasksFromAnalysis, getPRPById, getAllPRPs } from "../database/prp-queries";
import * as z from 'zod';
import { OpenAIError } from "openai/error";

/**
 * Register all PRP parsing tools
 */
export function registerPRPParserTools(server: McpServer, env: Env, props: Props): void {
    // Tool 1: Parse PRP - Main parsing tool with OpenAI integration
    server.tool(
        "parsePRP",
        "Parse a PRP (Product Requirement Prompt) file and extract structured information including tasks, goals, and documentation using OpenAI. This is the primary tool for converting unstructured PRPs into actionable task data.",
        ParsePRPInputSchema.shape,
        async ({ prpContent, options = {} }) => {
            try {
                // Validate PRP content before processing
                const validation = validatePRPContent(prpContent);
                if (!validation.isValid) {
                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Error:** Invalid PRP content: ${validation.error}`
                        }]
                    };
                }

                // Initialize OpenAI manager
                const openaiManager = createOpenAIManager(env);
                
                // Parse PRP using OpenAI
                console.log(`[${props.login}] Parsing PRP with ${options.extractionLevel || 'detailed'} extraction level`);
                
                const analysis = await openaiManager.parsePRP(prpContent, {
                    extractionLevel: options.extractionLevel || 'detailed',
                    includeMetadata: options.includeMetadata !== false
                });

                // Store the parsed PRP and tasks in database
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    // Create the PRP record
                    const prpId = await createPRP(db, {
                        title: `PRP Parsed on ${new Date().toLocaleDateString()}`,
                        content: prpContent,
                        goals: analysis.goals,
                        targetUsers: analysis.targetUsers,
                        successCriteria: analysis.successCriteria,
                        metadata: analysis.metadata,
                        complexity: analysis.metadata.complexity,
                        estimatedDuration: analysis.metadata.estimatedDuration ?? undefined
                    }, props.login);

                    // Create tasks from the analysis
                    const taskIds = await createTasksFromAnalysis(db, prpId, analysis.tasks);

                    const summary = {
                        prpId,
                        extractedGoals: analysis.goals.length,
                        extractedTasks: analysis.tasks.length,
                        complexity: analysis.metadata.complexity,
                        estimatedDuration: analysis.metadata.estimatedDuration ?? undefined,
                        technicalStack: analysis.metadata.technicalStack,
                        taskIds
                    };

                    console.log(`[${props.login}] Successfully parsed PRP: ${taskIds.length} tasks created`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Database Operation Executed Successfully**

            **Results:**
            \`\`\`json
            ${JSON.stringify({
                summary,
                analysis: {
                    goals: analysis.goals,
                    targetUsers: analysis.targetUsers,
                    successCriteria: analysis.successCriteria,
                    tasks: analysis.tasks.map((task, index) => ({
                        id: taskIds[index],
                        ...task
                    })),
                    metadata: analysis.metadata
                }
            }, null, 2)}
            \`\`\``
                                    }]
                                };
                            });

                        } catch (error) {
                            console.error(`[${props.login}] PRP parsing error:`, error);
                            const errorMessage = handleOpenAIError(error);
                            return {
                                content: [{
                                    type: "text" as const,
                                    text: `**Database Error:** PRP parsing failed: ${errorMessage}`
                                }]
                            };
                        }
                    }
                );

    // Tool 2: Extract Tasks - Focused task extraction from PRP content
    server.tool(
        "extractTasks",
        "Extract specific actionable tasks from PRP content using OpenAI. Use this when you want to focus on task extraction without storing a full PRP record.",
        ExtractTasksInputSchema.shape,
        async ({ prpContent, context = {} }) => {
            try {
                // Validate content
                if (!prpContent || prpContent.trim().length < 50) {
                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Error:** PRP content must be at least 50 characters long`
                        }]
                    };
                }

                // Initialize OpenAI manager
                const openaiManager = createOpenAIManager(env);
                
                console.log(`[${props.login}] Extracting tasks from PRP content`);
                
                // Extract tasks with context
                const tasks = await openaiManager.extractTasks(prpContent, context);

                const taskSummary = {
                    totalTasks: tasks.length,
                    byPriority: {
                        high: tasks.filter(t => t.priority === 'high').length,
                        medium: tasks.filter(t => t.priority === 'medium').length,
                        low: tasks.filter(t => t.priority === 'low').length
                    },
                    byCategory: tasks.reduce((acc, task) => {
                        const category = task.category || 'uncategorized';
                        acc[category] = (acc[category] || 0) + 1;
                        return acc;
                    }, {} as Record<string, number>),
                    estimatedHours: tasks.reduce((sum, task) => sum + (task.estimatedHours || 0), 0),
                    uniqueTags: [...new Set(tasks.flatMap(task => task.tags))]
                };

                console.log(`[${props.login}] Successfully extracted ${tasks.length} tasks`);

                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Operation Executed Successfully**

                    **Extracted ${tasks.length} Tasks:**
                    \`\`\`json
                    ${JSON.stringify(tasks, null, 2)}
                    \`\`\`

                    **Summary:**
                    \`\`\`json
                    ${JSON.stringify(taskSummary, null, 2)}
                    \`\`\`

                    **Context:**
                    \`\`\`json
                    ${JSON.stringify(context, null, 2)}
                    \`\`\``,
                                        }]
                };

            } catch (error) {
                console.error(`[${props.login}] Task extraction error:`, error);
                let errorMessage = "Unknown error";
                if (error instanceof OpenAIError) {
                    errorMessage = handleOpenAIError(error);
                }
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Task extraction failed: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 3: Analyze PRP Structure - Validate and assess PRP quality
    server.tool(
        "analyzePRPStructure",
        "Analyze the structure and quality of a PRP document using OpenAI. Provides recommendations for improvement and completeness assessment.",
        AnalyzePRPStructureInputSchema.shape,
        async ({ prpContent }) => {
            try {
                // Validate content
                const validation = validatePRPContent(prpContent);
                if (!validation.isValid) {
                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Error:** Invalid PRP content: ${validation.error}`
                        }]
                    };
                }

                // Initialize OpenAI manager
                const openaiManager = createOpenAIManager(env);
                
                console.log(`[${props.login}] Analyzing PRP structure and quality`);
                
                // Analyze PRP structure
                const analysis = await openaiManager.analyzePRPStructure(prpContent);

                // Additional structural checks
                const wordCount = prpContent.split(/\s+/).length;
                const hasCodeBlocks = /```/.test(prpContent);
                const hasLists = /^\s*[-*+]\s/m.test(prpContent) || /^\s*\d+\.\s/m.test(prpContent);
                
                const enhancedAnalysis = {
                    ...analysis,
                    metrics: {
                        wordCount,
                        characterCount: prpContent.length,
                        hasCodeBlocks,
                        hasLists,
                        estimatedReadingTime: Math.ceil(wordCount / 200) // minutes
                    },
                    recommendations: [
                        ...analysis.suggestions,
                        ...(analysis.qualityScore < 60 ? [
                            "Consider adding more detailed requirements and acceptance criteria",
                            "Include specific technical constraints and dependencies",
                            "Add measurable success criteria and KPIs"
                        ] : []),
                        ...(wordCount < 200 ? ["Consider expanding the PRP with more detailed information"] : []),
                        ...(!hasLists ? ["Use bullet points or numbered lists to improve readability"] : [])
                    ]
                };

                console.log(`[${props.login}] PRP analysis completed - Quality Score: ${analysis.qualityScore}%`);

                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Operation Executed Successfully**

                    **PRP Analysis Complete:**
                    Quality Score: ${analysis.qualityScore}% (${analysis.completeness} completeness)

                    **Analysis:**
                    \`\`\`json
                    ${JSON.stringify(enhancedAnalysis, null, 2)}
                    \`\`\``
                                        }]
                };

            } catch (error) {
                console.error(`[${props.login}] PRP analysis error:`, error);
                let errorMessage = "Unknown error";
                if (error instanceof OpenAIError) {
                    errorMessage = handleOpenAIError(error);
                }
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** PRP analysis failed: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 4: Get Stored PRPs - Retrieve previously parsed PRPs
    server.tool(
        "getStoredPRPs",
        "Retrieve a list of previously parsed and stored PRPs with summary information including task counts and completion status.",
        {
            limit: z.number().min(1).max(100).default(10),
            offset: z.number().min(0).default(0)
        },
        async ({ limit = 10, offset = 0 }) => {
            try {
                return await withDatabase(env.DATABASE_URL, async (db) => {
                    const prps = await getAllPRPs(db, limit, offset);

                    const summary = {
                        totalRetrieved: prps.length,
                        hasMore: prps.length === limit, // Indicates if there might be more records
                        byComplexity: prps.reduce((acc, prp) => {
                            acc[prp.complexity] = (acc[prp.complexity] || 0) + 1;
                            return acc;
                        }, {} as Record<string, number>),
                        totalTasks: prps.reduce((sum, prp) => sum + prp.totalTasks, 0),
                        avgCompletionRate: prps.length > 0 
                            ? prps.reduce((sum, prp) => sum + prp.completionPercentage, 0) / prps.length 
                            : 0
                    };

                    console.log(`[${props.login}] Retrieved ${prps.length} stored PRPs`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Database Operation Executed Successfully**

                        **Retrieved ${prps.length} Stored PRPs:**
                        \`\`\`json
                        ${JSON.stringify(prps, null, 2)}
                        \`\`\`

                        **Summary:**
                        \`\`\`json
                        ${JSON.stringify(summary, null, 2)}
                        \`\`\`

                        **Pagination:**
                        \`\`\`json
                        ${JSON.stringify({ limit, offset, hasMore: summary.hasMore }, null, 2)}
                        \`\`\``,    
                    }]
                };
                });

            } catch (error) {
                console.error(`[${props.login}] Error retrieving stored PRPs:`, error);
                let errorMessage = "Unknown error";
                if (error instanceof OpenAIError) {
                    errorMessage = handleOpenAIError(error);
                }
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to retrieve stored PRPs: ${errorMessage}`
                    }]
                };
            }
        }
    );

    // Tool 5: Get PRP Details - Get full details of a specific PRP
    server.tool(
        "getPRPDetails",
        "Retrieve detailed information about a specific PRP including its content, extracted data, and associated tasks.",
        {
            prpId: z.number().min(1)
        },
        async ({ prpId }) => {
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

                    console.log(`[${props.login}] Retrieved PRP details for ID: ${prpId}`);

                    return {
                        content: [{
                            type: "text" as const,
                            text: `**Database Operation Executed Successfully**

                        **PRP Details Retrieved:** ${prp.title}

                        **Analysis:**
                        \`\`\`json
                        ${JSON.stringify({
                            wordCount: prp.content.split(/\s+/).length,
                            goalCount: prp.goals.length,
                            userCount: prp.targetUsers.length,
                            criteriaCount: prp.successCriteria.length,
                            complexity: prp.complexity,
                            estimatedDuration: prp.estimatedDuration
                        }, null, 2)}
                        \`\`\`

                        **PRP Data:**
                        \`\`\`json
                        ${JSON.stringify(prp, null, 2)}
                        \`\`\``
                                            }]
                                        };
                                        });

                                    } catch (error) {
                console.error(`[${props.login}] Error retrieving PRP details:`, error);
                let errorMessage = "Unknown error";
                if (error instanceof OpenAIError) {
                    errorMessage = handleOpenAIError(error);
                }
                if (error instanceof Error) {
                    errorMessage = error.message;
                }
                return {
                    content: [{
                        type: "text" as const,
                        text: `**Database Error:** Failed to retrieve PRP details: ${errorMessage}`
                    }]
                };
            }
        }
    );
}
