/**
 * Type definitions for OpenAI integration
 * Includes schemas and interfaces for structured LLM responses
 */

import { z } from "zod";

// ===================================================
// OpenAI Configuration Types
// ===================================================

/**
 * OpenAI client configuration
 */
export interface OpenAIConfig {
    apiKey: string;
    model: string;
    maxTokens?: number;
    temperature?: number;
    timeout?: number;
    maxRetries?: number;
}

/**
 * OpenAI usage tracking
 */
export interface OpenAIUsage {
    promptTokens: number;
    completionTokens: number;
    totalTokens: number;
    cost?: number; // Estimated cost in USD
}

// ===================================================
// PRP Analysis Schemas
// ===================================================

/**
 * Schema for individual task extracted from PRP
 */
export const PRPTaskSchema = z.object({
    title: z.string()
        .min(1, "Task title cannot be empty")
        .max(200, "Task title too long"),
    
    description: z.string()
        .min(10, "Task description must be at least 10 characters")
        .max(1000, "Task description too long"),
    
    priority: z.enum(['low', 'medium', 'high'])
        .describe("Task priority based on business impact and dependencies"),
    
    estimatedHours: z.number()
        .min(0.5, "Minimum 0.5 hours")
        .max(80, "Maximum 80 hours per task")
        .optional()
        .nullable()
        .describe("Estimated development time in hours"),
    
    dependencies: z.array(z.string())
        .default([])
        .describe("Names/titles of tasks this task depends on"),
    
    tags: z.array(z.string())
        .default([])
        .describe("Technical or category tags for organization"),
    
    category: z.enum([
        'setup', 'backend', 'frontend', 'database', 'api', 'testing', 
        'deployment', 'documentation', 'security', 'integration', 'ui/ux'
    ]).optional()
        .nullable()
        .describe("Primary category of the task"),
    
    acceptanceCriteria: z.array(z.string())
        .default([])
        .describe("Specific criteria that must be met for task completion")
});

/**
 * Schema for metadata extracted from PRP analysis
 */
export const PRPMetadataSchema = z.object({
    complexity: z.enum(['low', 'medium', 'high'])
        .describe("Overall project complexity assessment"),
    
    estimatedDuration: z.string()
        .optional()
        .nullable()
        .describe("Human-readable project duration estimate (e.g., '4-6 weeks')"),
    
    technicalStack: z.array(z.string())
        .default([])
        .describe("Technologies, frameworks, and tools mentioned"),
    
    risks: z.array(z.string())
        .default([])
        .describe("Potential risks and challenges identified"),
    
    dependencies: z.array(z.string())
        .default([])
        .describe("External dependencies and requirements"),
    
    assumptions: z.array(z.string())
        .default([])
        .describe("Key assumptions made in the analysis")
});

/**
 * Complete PRP analysis schema for structured OpenAI responses
 */
export const PRPAnalysisSchema = z.object({
    goals: z.array(z.string().min(1))
        .min(1, "At least one goal must be identified")
        .describe("Main objectives and goals of the project"),
    
    targetUsers: z.array(z.string().min(1))
        .default([])
        .describe("Target user personas and stakeholders"),
    
    successCriteria: z.array(z.string().min(1))
        .default([])
        .describe("Measurable success criteria and acceptance conditions"),
    
    tasks: z.array(PRPTaskSchema)
        .min(1, "At least one task must be extracted")
        .max(50, "Too many tasks (maximum 50 per analysis)")
        .describe("Actionable tasks extracted from the PRP"),
    
    metadata: PRPMetadataSchema
        .describe("Additional analysis metadata and insights")
});

// ===================================================
// OpenAI Request/Response Types
// ===================================================

/**
 * PRP parsing request options
 */
export interface PRPParsingOptions {
    extractionLevel: 'basic' | 'detailed';
    includeMetadata: boolean;
    maxTasks?: number;
    focusAreas?: string[];
}

/**
 * Task extraction context
 */
export interface TaskExtractionContext {
    existingTasks?: Array<{ title: string; description: string; }>;
    focusArea?: string;
    excludeCategories?: string[];
    priorityGuidance?: string;
}

/**
 * PRP structure analysis result
 */
export interface PRPStructureAnalysis {
    completeness: 'low' | 'medium' | 'high';
    missingElements: string[];
    suggestions: string[];
    estimatedComplexity: 'low' | 'medium' | 'high';
    qualityScore: number; // 0-100
    sections: {
        hasGoals: boolean;
        hasRequirements: boolean;
        hasSuccessCriteria: boolean;
        hasUserStories: boolean;
        hasTechnicalSpecs: boolean;
    };
    readabilityScore: number; // 0-100
}

// ===================================================
// Validation Schemas for Tool Inputs
// ===================================================

/**
 * Schema for PRP parsing tool input
 */
export const ParsePRPInputSchema = z.object({
    prpContent: z.string()
        .min(100, "PRP content must be at least 100 characters")
        .max(50000, "PRP content too long (max 50,000 characters)"),
    
    options: z.object({
        extractionLevel: z.enum(['basic', 'detailed']).default('detailed'),
        includeMetadata: z.boolean().default(true),
        maxTasks: z.number().min(1).max(50).default(25),
        focusAreas: z.array(z.string()).optional()
    }).default({})
});

/**
 * Schema for task extraction tool input
 */
export const ExtractTasksInputSchema = z.object({
    prpContent: z.string()
        .min(50, "Content must be at least 50 characters")
        .max(10000, "Content too long for task extraction"),
    
    context: z.object({
        existingTasks: z.array(z.object({
            title: z.string(),
            description: z.string()
        })).optional(),
        focusArea: z.string().max(100).optional(),
        excludeCategories: z.array(z.string()).optional(),
        priorityGuidance: z.string().max(500).optional()
    }).default({})
});

/**
 * Schema for PRP structure analysis tool input
 */
export const AnalyzePRPStructureInputSchema = z.object({
    prpContent: z.string()
        .min(50, "Content must be at least 50 characters")
        .max(20000, "Content too long for structure analysis")
});

// ===================================================
// Error Handling Types
// ===================================================

/**
 * OpenAI API error categories
 */
export type OpenAIErrorType = 
    | 'authentication'
    | 'rate_limit'
    | 'service_unavailable'
    | 'invalid_request'
    | 'parsing_error'
    | 'validation_error'
    | 'timeout'
    | 'unknown';

/**
 * Structured error response for OpenAI operations
 */
export interface OpenAIErrorResponse {
    type: OpenAIErrorType;
    message: string;
    details?: any;
    retryable: boolean;
    suggestedAction?: string;
}

// ===================================================
// Type exports and schema validation helpers
// ===================================================

/**
 * Inferred types from Zod schemas
 */
export type PRPTask = z.infer<typeof PRPTaskSchema>;
export type PRPMetadata = z.infer<typeof PRPMetadataSchema>;
export type PRPAnalysis = z.infer<typeof PRPAnalysisSchema>;
export type ParsePRPInput = z.infer<typeof ParsePRPInputSchema>;
export type ExtractTasksInput = z.infer<typeof ExtractTasksInputSchema>;
export type AnalyzePRPStructureInput = z.infer<typeof AnalyzePRPStructureInputSchema>;

/**
 * Collection of all OpenAI-related schemas for easy import
 */
export const OpenAISchemas = {
    PRPTask: PRPTaskSchema,
    PRPMetadata: PRPMetadataSchema,
    PRPAnalysis: PRPAnalysisSchema,
    ParsePRPInput: ParsePRPInputSchema,
    ExtractTasksInput: ExtractTasksInputSchema,
    AnalyzePRPStructureInput: AnalyzePRPStructureInputSchema
} as const;

// ===================================================
// Utility Types for API Integration
// ===================================================

/**
 * OpenAI chat completion message for type safety
 */
export interface ChatMessage {
    role: 'system' | 'user' | 'assistant';
    content: string;
}

/**
 * Structured output configuration for OpenAI requests
 */
export interface StructuredOutputConfig {
    type: 'json_schema';
    json_schema: {
        name: string;
        schema: any;
        strict?: boolean;
    };
}

/**
 * OpenAI request parameters with our defaults
 */
export interface OpenAIRequestParams {
    model: string;
    messages: ChatMessage[];
    response_format?: StructuredOutputConfig;
    max_tokens?: number;
    temperature?: number;
    top_p?: number;
    frequency_penalty?: number;
    presence_penalty?: number;
}
