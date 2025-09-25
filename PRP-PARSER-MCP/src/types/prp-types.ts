/**
 * Type definitions for PRP (Product Requirement Prompt) data models
 * Comprehensive types for database entities, API requests, and business logic
 */

import { z } from "zod";

// ===================================================
// Core Data Models
// ===================================================

/**
 * Main PRP (Product Requirement Prompt) entity
 */
export interface PRP {
    id: number;
    title: string;
    content: string;
    goals: string[];
    targetUsers: string[];
    successCriteria: string[];
    metadata: Record<string, any>;
    complexity: 'low' | 'medium' | 'high';
    estimatedDuration?: string;
    createdBy: string;
    createdAt: Date;
    updatedAt: Date;
}

/**
 * Task entity with full relationship data
 */
export interface Task {
    id: number;
    prpId: number;
    title: string;
    description: string;
    priority: 'low' | 'medium' | 'high';
    status: 'pending' | 'in_progress' | 'completed' | 'blocked';
    estimatedHours?: number;
    dependencies: number[]; // Array of task IDs
    taskOrder: number;
    metadata: Record<string, any>;
    tags: string[];
    createdAt: Date;
    updatedAt: Date;
}

/**
 * Task tag relationship entity
 */
export interface TaskTag {
    id: number;
    taskId: number;
    tagName: string;
    createdAt: Date;
}

/**
 * PRP summary with aggregated statistics
 */
export interface PRPSummary {
    id: number;
    title: string;
    complexity: 'low' | 'medium' | 'high';
    estimatedDuration?: string;
    createdBy: string;
    createdAt: Date;
    updatedAt: Date;
    totalTasks: number;
    completedTasks: number;
    inProgressTasks: number;
    pendingTasks: number;
    blockedTasks: number;
    totalEstimatedHours?: number;
    completionPercentage: number;
}

// ===================================================
// Request/Response Types
// ===================================================

/**
 * Request to create a new task
 */
export interface CreateTaskRequest {
    prpId: number;
    title: string;
    description?: string;
    priority?: 'low' | 'medium' | 'high';
    status?: 'pending' | 'in_progress' | 'completed' | 'blocked';
    estimatedHours?: number;
    dependencies?: number[];
    taskOrder?: number;
    metadata?: Record<string, any>;
}

/**
 * Filter parameters for task queries
 */
export interface TaskFilter {
    prpId?: number;
    status?: 'pending' | 'in_progress' | 'completed' | 'blocked';
    priority?: 'low' | 'medium' | 'high';
    tags?: string[];
    limit?: number;
    offset?: number;
}

/**
 * Task update request
 */
export interface UpdateTaskRequest {
    title?: string;
    description?: string;
    priority?: 'low' | 'medium' | 'high';
    status?: 'pending' | 'in_progress' | 'completed' | 'blocked';
    estimatedHours?: number;
    dependencies?: number[];
    taskOrder?: number;
    metadata?: Record<string, any>;
}

/**
 * PRP creation request
 */
export interface CreatePRPRequest {
    title: string;
    content: string;
    goals?: string[];
    targetUsers?: string[];
    successCriteria?: string[];
    metadata?: Record<string, any>;
    complexity?: 'low' | 'medium' | 'high';
    estimatedDuration?: string;
}

/**
 * Tag management request
 */
export interface TagManagementRequest {
    taskId: number;
    action: 'add' | 'remove' | 'replace';
    tags: string[];
}

// ===================================================
// Zod Validation Schemas
// ===================================================

/**
 * Schema for validating task creation
 */
export const CreateTaskSchema = z.object({
    prpId: z.number().min(1, "PRP ID must be a positive number"),
    title: z.string().min(1, "Task title is required").max(255, "Title too long"),
    description: z.string().max(2000, "Description too long").optional(),
    priority: z.enum(['low', 'medium', 'high']).default('medium'),
    status: z.enum(['pending', 'in_progress', 'completed', 'blocked']).default('pending'),
    estimatedHours: z.number().min(0.5).max(200, "Estimated hours must be between 0.5 and 200").optional(),
    dependencies: z.array(z.number().min(1)).default([]),
    taskOrder: z.number().min(0).default(0),
    metadata: z.record(z.any()).default({})
});

/**
 * Schema for validating task updates
 */
export const UpdateTaskSchema = z.object({
    title: z.string().min(1).max(255).optional(),
    description: z.string().max(2000).optional(),
    priority: z.enum(['low', 'medium', 'high']).optional(),
    status: z.enum(['pending', 'in_progress', 'completed', 'blocked']).optional(),
    estimatedHours: z.number().min(0.5).max(200).optional(),
    dependencies: z.array(z.number().min(1)).optional(),
    taskOrder: z.number().min(0).optional(),
    metadata: z.record(z.any()).optional()
});

/**
 * Schema for validating PRP creation
 */
export const CreatePRPSchema = z.object({
    title: z.string().min(1, "PRP title is required").max(255, "Title too long"),
    content: z.string().min(100, "PRP content must be at least 100 characters").max(50000, "Content too long"),
    goals: z.array(z.string().min(1)).default([]),
    targetUsers: z.array(z.string().min(1)).default([]),
    successCriteria: z.array(z.string().min(1)).default([]),
    metadata: z.record(z.any()).default({}),
    complexity: z.enum(['low', 'medium', 'high']).default('medium'),
    estimatedDuration: z.string().max(100).optional()
});

/**
 * Schema for validating task filtering
 */
export const TaskFilterSchema = z.object({
    prpId: z.number().min(1).optional(),
    status: z.enum(['pending', 'in_progress', 'completed', 'blocked']).optional(),
    priority: z.enum(['low', 'medium', 'high']).optional(),
    tags: z.array(z.string().min(1)).optional(),
    limit: z.number().min(1).max(100).default(10),
    offset: z.number().min(0).default(0)
});

/**
 * Schema for validating tag management operations
 */
export const TagManagementSchema = z.object({
    taskId: z.number().min(1, "Task ID must be a positive number"),
    action: z.enum(['add', 'remove', 'replace']),
    tags: z.array(z.string().min(1).max(50, "Tag name too long"))
        .min(1, "At least one tag is required")
        .max(20, "Too many tags (maximum 20)")
});

// ===================================================
// Analysis and Reporting Types
// ===================================================

/**
 * PRP analysis result from OpenAI
 */
export interface PRPAnalysis {
    goals: string[];
    targetUsers: string[];
    successCriteria: string[];
    tasks: TaskFromAnalysis[];
    metadata: {
        complexity: 'low' | 'medium' | 'high';
        estimatedDuration?: string;
        technicalStack?: string[];
        risks?: string[];
        dependencies?: string[];
    };
}

/**
 * Task extracted from PRP analysis
 */
export interface TaskFromAnalysis {
    title: string;
    description: string;
    priority: 'low' | 'medium' | 'high';
    estimatedHours?: number;
    dependencies: string[]; // Task titles, not IDs
    tags: string[];
    category?: string;
    acceptanceCriteria?: string[];
}

/**
 * Task statistics for reporting
 */
export interface TaskStatistics {
    total: number;
    byStatus: Record<'pending' | 'in_progress' | 'completed' | 'blocked', number>;
    byPriority: Record<'low' | 'medium' | 'high', number>;
    totalEstimatedHours: number;
    completedHours: number;
    averageTaskSize: number;
    completionRate: number;
    topTags: Array<{ tag: string; count: number }>;
}

/**
 * PRP progress report
 */
export interface PRPProgressReport {
    prp: PRPSummary;
    tasks: TaskStatistics;
    timeline: {
        estimatedCompletionDate?: Date;
        daysRemaining?: number;
        milestones: Array<{
            name: string;
            targetDate: Date;
            status: 'upcoming' | 'in_progress' | 'completed' | 'overdue';
            tasksCount: number;
        }>;
    };
    recommendations: string[];
}

// ===================================================
// Database Operation Results
// ===================================================

/**
 * Standard database operation result wrapper
 */
export interface DatabaseResult<T = any> {
    success: boolean;
    data?: T;
    error?: string;
    duration?: number;
    affectedRows?: number;
}

/**
 * Batch operation result
 */
export interface BatchOperationResult<T = any> {
    totalRequested: number;
    successCount: number;
    failureCount: number;
    results: Array<{
        success: boolean;
        data?: T;
        error?: string;
        index: number;
    }>;
}

// ===================================================
// Export schemas for use in tools
// ===================================================

export const PRPSchemas = {
    CreateTask: CreateTaskSchema,
    UpdateTask: UpdateTaskSchema,
    CreatePRP: CreatePRPSchema,
    TaskFilter: TaskFilterSchema,
    TagManagement: TagManagementSchema
} as const;
