/**
 * Database query utilities for PRP and task operations
 * Provides type-safe database operations with proper error handling
 */

import postgres from "postgres";
import { PRP, Task,CreateTaskRequest, TaskFilter, PRPSummary } from "../types/prp-types";

// ===================================================
// PRP Management Functions
// ===================================================

/**
 * Create a new PRP in the database
 */
export async function createPRP(
    db: postgres.Sql,
    data: {
        title: string;
        content: string;
        goals: string[];
        targetUsers: string[];
        successCriteria: string[];
        metadata?: any;
        complexity?: 'low' | 'medium' | 'high';
        estimatedDuration?: string;
    },
    createdBy: string
): Promise<number> {
    const result = await db`
        INSERT INTO prps (
            title, content, goals, target_users, success_criteria, 
            metadata, complexity, estimated_duration, created_by
        ) VALUES (
            ${data.title}, ${data.content}, ${data.goals}, ${data.targetUsers}, 
            ${data.successCriteria}, ${JSON.stringify(data.metadata || {})}, 
            ${data.complexity || 'medium'}, ${data.estimatedDuration || null}, ${createdBy}
        ) RETURNING id
    `;
    return result[0].id;
}

/**
 * Get PRP by ID with full details
 */
export async function getPRPById(db: postgres.Sql, prpId: number): Promise<PRP | null> {
    const result = await db`
        SELECT 
            id, title, content, goals, target_users, success_criteria,
            metadata, complexity, estimated_duration, created_by,
            created_at, updated_at
        FROM prps 
        WHERE id = ${prpId}
    `;
    
    if (result.length === 0) return null;
    
    const row = result[0];
    return {
        id: row.id,
        title: row.title,
        content: row.content,
        goals: row.goals,
        targetUsers: row.target_users,
        successCriteria: row.success_criteria,
        metadata: row.metadata,
        complexity: row.complexity,
        estimatedDuration: row.estimated_duration,
        createdBy: row.created_by,
        createdAt: new Date(row.created_at),
        updatedAt: new Date(row.updated_at)
    };
}

/**
 * Get all PRPs with summary information
 */
export async function getAllPRPs(
    db: postgres.Sql,
    limit: number = 10,
    offset: number = 0
): Promise<PRPSummary[]> {
    const result = await db`
        SELECT * FROM prp_summary
        ORDER BY created_at DESC
        LIMIT ${limit} OFFSET ${offset}
    `;
    
    return result.map(row => ({
        id: row.id,
        title: row.title,
        complexity: row.complexity,
        estimatedDuration: row.estimated_duration,
        createdBy: row.created_by,
        createdAt: new Date(row.created_at),
        updatedAt: new Date(row.updated_at),
        totalTasks: row.total_tasks,
        completedTasks: row.completed_tasks,
        inProgressTasks: row.in_progress_tasks,
        pendingTasks: row.pending_tasks,
        blockedTasks: row.blocked_tasks,
        totalEstimatedHours: row.total_estimated_hours,
        completionPercentage: row.completion_percentage
    }));
}

/**
 * Update PRP content and metadata
 */
export async function updatePRP(
    db: postgres.Sql,
    prpId: number,
    updates: Partial<Pick<PRP, 'title' | 'content' | 'goals' | 'targetUsers' | 'successCriteria' | 'metadata' | 'complexity' | 'estimatedDuration'>>
): Promise<boolean> {
    const updateFields: string[] = [];
    const updateValues: any[] = [];
    let paramIndex = 1;

    // Build dynamic update query
    if (updates.title !== undefined) {
        updateFields.push(`title = $${paramIndex++}`);
        updateValues.push(updates.title);
    }
    if (updates.content !== undefined) {
        updateFields.push(`content = $${paramIndex++}`);
        updateValues.push(updates.content);
    }
    if (updates.goals !== undefined) {
        updateFields.push(`goals = $${paramIndex++}`);
        updateValues.push(updates.goals);
    }
    if (updates.targetUsers !== undefined) {
        updateFields.push(`target_users = $${paramIndex++}`);
        updateValues.push(updates.targetUsers);
    }
    if (updates.successCriteria !== undefined) {
        updateFields.push(`success_criteria = $${paramIndex++}`);
        updateValues.push(updates.successCriteria);
    }
    if (updates.metadata !== undefined) {
        updateFields.push(`metadata = $${paramIndex++}`);
        updateValues.push(JSON.stringify(updates.metadata));
    }
    if (updates.complexity !== undefined) {
        updateFields.push(`complexity = $${paramIndex++}`);
        updateValues.push(updates.complexity);
    }
    if (updates.estimatedDuration !== undefined) {
        updateFields.push(`estimated_duration = $${paramIndex++}`);
        updateValues.push(updates.estimatedDuration);
    }

    if (updateFields.length === 0) return false;

    updateValues.push(prpId);
    
    const query = `
        UPDATE prps 
        SET ${updateFields.join(', ')}, updated_at = NOW() 
        WHERE id = $${paramIndex}
    `;
    
    const result = await db.unsafe(query, updateValues);
    return result.count > 0;
}

// ===================================================
// Task Management Functions
// ===================================================

/**
 * Create a new task associated with a PRP
 */
export async function createTask(db: postgres.Sql, taskData: CreateTaskRequest): Promise<number> {
    const result = await db`
        INSERT INTO tasks (
            prp_id, title, description, priority, status, 
            estimated_hours, dependencies, task_order, metadata
        ) VALUES (
            ${taskData.prpId}, ${taskData.title}, ${taskData.description || null},
            ${taskData.priority || 'medium'}, ${taskData.status || 'pending'},
            ${taskData.estimatedHours || null}, ${taskData.dependencies || []},
            ${taskData.taskOrder || 0}, ${JSON.stringify(taskData.metadata || {})}
        ) RETURNING id
    `;
    return result[0].id;
}

/**
 * Create multiple tasks from PRP analysis
 */
export async function createTasksFromAnalysis(
    db: postgres.Sql,
    prpId: number,
    tasks: Array<{
        title: string;
        description: string;
        priority?: 'low' | 'medium' | 'high';
        estimatedHours?: number | null;
        dependencies?: string[];
        tags?: string[];
        category?: string | null;
        acceptanceCriteria?: string[];
    }>
): Promise<number[]> {
    const taskIds: number[] = [];
    
    for (let i = 0; i < tasks.length; i++) {
        const task = tasks[i];
        
        // Create the task (convert null values to undefined for database compatibility)
        const taskId = await createTask(db, {
            prpId,
            title: task.title,
            description: task.description,
            priority: task.priority || 'medium',
            status: 'pending',
            estimatedHours: task.estimatedHours ?? undefined, // Convert null to undefined
            dependencies: [], // Will be resolved after all tasks are created
            taskOrder: i + 1
        });
        
        taskIds.push(taskId);
        
        // Add tags if provided
        if (task.tags && task.tags.length > 0) {
            await addTaskTags(db, taskId, task.tags);
        }
    }
    
    return taskIds;
}

/**
 * Get tasks with filtering and pagination
 */
export async function getTasksWithFilters(
    db: postgres.Sql,
    filters: TaskFilter
): Promise<Task[]> {
    let whereConditions: string[] = [];
    let queryParams: any[] = [];
    let paramIndex = 1;

    // Build WHERE conditions based on filters
    if (filters.prpId !== undefined) {
        whereConditions.push(`t.prp_id = $${paramIndex++}`);
        queryParams.push(filters.prpId);
    }
    if (filters.status !== undefined) {
        whereConditions.push(`t.status = $${paramIndex++}`);
        queryParams.push(filters.status);
    }
    if (filters.priority !== undefined) {
        whereConditions.push(`t.priority = $${paramIndex++}`);
        queryParams.push(filters.priority);
    }
    if (filters.tags && filters.tags.length > 0) {
        whereConditions.push(`EXISTS (
            SELECT 1 FROM task_tags tt 
            WHERE tt.task_id = t.id 
            AND tt.tag_name = ANY($${paramIndex++})
        )`);
        queryParams.push(filters.tags);
    }

    const whereClause = whereConditions.length > 0 
        ? `WHERE ${whereConditions.join(' AND ')}`
        : '';

    const query = `
        SELECT 
            t.id, t.prp_id, t.title, t.description, t.priority, t.status,
            t.estimated_hours, t.dependencies, t.task_order, t.metadata,
            t.created_at, t.updated_at,
            ARRAY_AGG(tt.tag_name ORDER BY tt.tag_name) FILTER (WHERE tt.tag_name IS NOT NULL) as tags
        FROM tasks t
        LEFT JOIN task_tags tt ON t.id = tt.task_id
        ${whereClause}
        GROUP BY t.id, t.prp_id, t.title, t.description, t.priority, t.status,
                 t.estimated_hours, t.dependencies, t.task_order, t.metadata,
                 t.created_at, t.updated_at
        ORDER BY t.task_order ASC, t.created_at ASC
        LIMIT $${paramIndex++} OFFSET $${paramIndex++}
    `;

    queryParams.push(filters.limit || 10, filters.offset || 0);

    const result = await db.unsafe(query, queryParams);
    
    return result.map(row => ({
        id: row.id,
        prpId: row.prp_id,
        title: row.title,
        description: row.description,
        priority: row.priority,
        status: row.status,
        estimatedHours: row.estimated_hours,
        dependencies: row.dependencies,
        taskOrder: row.task_order,
        metadata: row.metadata,
        tags: row.tags || [],
        createdAt: new Date(row.created_at),
        updatedAt: new Date(row.updated_at)
    }));
}

/**
 * Get task by ID with all details including tags
 */
export async function getTaskById(db: postgres.Sql, taskId: number): Promise<Task | null> {
    const result = await db`
        SELECT 
            t.id, t.prp_id, t.title, t.description, t.priority, t.status,
            t.estimated_hours, t.dependencies, t.task_order, t.metadata,
            t.created_at, t.updated_at,
            ARRAY_AGG(tt.tag_name ORDER BY tt.tag_name) FILTER (WHERE tt.tag_name IS NOT NULL) as tags
        FROM tasks t
        LEFT JOIN task_tags tt ON t.id = tt.task_id
        WHERE t.id = ${taskId}
        GROUP BY t.id, t.prp_id, t.title, t.description, t.priority, t.status,
                 t.estimated_hours, t.dependencies, t.task_order, t.metadata,
                 t.created_at, t.updated_at
    `;
    
    if (result.length === 0) return null;
    
    const row = result[0];
    return {
        id: row.id,
        prpId: row.prp_id,
        title: row.title,
        description: row.description,
        priority: row.priority,
        status: row.status,
        estimatedHours: row.estimated_hours,
        dependencies: row.dependencies,
        taskOrder: row.task_order,
        metadata: row.metadata,
        tags: row.tags || [],
        createdAt: new Date(row.created_at),
        updatedAt: new Date(row.updated_at)
    };
}

/**
 * Update task information
 */
export async function updateTask(
    db: postgres.Sql,
    taskId: number,
    updates: Partial<Pick<Task, 'title' | 'description' | 'priority' | 'status' | 'estimatedHours' | 'dependencies' | 'taskOrder' | 'metadata'>>
): Promise<boolean> {
    const updateFields: string[] = [];
    const updateValues: any[] = [];
    let paramIndex = 1;

    // Build dynamic update query
    if (updates.title !== undefined) {
        updateFields.push(`title = $${paramIndex++}`);
        updateValues.push(updates.title);
    }
    if (updates.description !== undefined) {
        updateFields.push(`description = $${paramIndex++}`);
        updateValues.push(updates.description);
    }
    if (updates.priority !== undefined) {
        updateFields.push(`priority = $${paramIndex++}`);
        updateValues.push(updates.priority);
    }
    if (updates.status !== undefined) {
        updateFields.push(`status = $${paramIndex++}`);
        updateValues.push(updates.status);
    }
    if (updates.estimatedHours !== undefined) {
        updateFields.push(`estimated_hours = $${paramIndex++}`);
        updateValues.push(updates.estimatedHours);
    }
    if (updates.dependencies !== undefined) {
        updateFields.push(`dependencies = $${paramIndex++}`);
        updateValues.push(updates.dependencies);
    }
    if (updates.taskOrder !== undefined) {
        updateFields.push(`task_order = $${paramIndex++}`);
        updateValues.push(updates.taskOrder);
    }
    if (updates.metadata !== undefined) {
        updateFields.push(`metadata = $${paramIndex++}`);
        updateValues.push(JSON.stringify(updates.metadata));
    }

    if (updateFields.length === 0) return false;

    updateValues.push(taskId);
    
    const query = `
        UPDATE tasks 
        SET ${updateFields.join(', ')}, updated_at = NOW() 
        WHERE id = $${paramIndex}
    `;
    
    const result = await db.unsafe(query, updateValues);
    return result.count > 0;
}

/**
 * Delete a task and its associated tags
 */
export async function deleteTask(db: postgres.Sql, taskId: number): Promise<boolean> {
    const result = await db`
        DELETE FROM tasks WHERE id = ${taskId}
    `;
    return result.count > 0;
}

// ===================================================
// Tag Management Functions
// ===================================================

/**
 * Add tags to a task
 */
export async function addTaskTags(db: postgres.Sql, taskId: number, tags: (string | null | undefined)[]): Promise<void> {
    if (tags.length === 0) return;
    
    // Filter out null/undefined values and ensure all values are strings
    const validTags = tags
        .filter(tag => tag != null && typeof tag === 'string')
        .map(tag => tag.toLowerCase().trim())
        .filter(tag => tag.length > 0); // Remove empty strings
    
    if (validTags.length === 0) return;
    
    const values = validTags.map(tagName => ({ taskId, tagName }));
    
    await db`
        INSERT INTO task_tags (task_id, tag_name) 
        SELECT * FROM ${db(values, 'taskId', 'tagName')}
        ON CONFLICT (task_id, tag_name) DO NOTHING
    `;
}

/**
 * Remove tags from a task
 */
export async function removeTaskTags(db: postgres.Sql, taskId: number, tags: (string | null | undefined)[]): Promise<void> {
    if (tags.length === 0) return;
    
    // Filter and clean tags safely
    const validTags = tags
        .filter(tag => tag != null && typeof tag === 'string')
        .map(tag => tag.toLowerCase().trim())
        .filter(tag => tag.length > 0);
    
    if (validTags.length === 0) return;
    
    await db`
        DELETE FROM task_tags 
        WHERE task_id = ${taskId} 
        AND tag_name = ANY(${validTags})
    `;
}

/**
 * Get all unique tags with usage count
 */
export async function getTagHierarchy(db: postgres.Sql): Promise<Array<{tagName: string, usageCount: number}>> {
    const result = await db`
        SELECT tag_name, COUNT(*) as usage_count
        FROM task_tags
        GROUP BY tag_name
        ORDER BY usage_count DESC, tag_name ASC
    `;
    
    return result.map(row => ({
        tagName: row.tag_name,
        usageCount: parseInt(row.usage_count)
    }));
}

/**
 * Search tasks by tag names
 */
export async function searchTasksByTags(
    db: postgres.Sql,
    tags: (string | null | undefined)[],
    limit: number = 10,
    offset: number = 0
): Promise<Task[]> {
    // Filter and clean tags safely
    const validTags = tags
        .filter(tag => tag != null && typeof tag === 'string')
        .map(tag => tag.toLowerCase().trim())
        .filter(tag => tag.length > 0);
    
    if (validTags.length === 0) return [];
    
    const result = await db`
        SELECT DISTINCT 
            t.id, t.prp_id, t.title, t.description, t.priority, t.status,
            t.estimated_hours, t.dependencies, t.task_order, t.metadata,
            t.created_at, t.updated_at,
            ARRAY_AGG(tt2.tag_name ORDER BY tt2.tag_name) FILTER (WHERE tt2.tag_name IS NOT NULL) as tags
        FROM tasks t
        JOIN task_tags tt ON t.id = tt.task_id
        LEFT JOIN task_tags tt2 ON t.id = tt2.task_id
        WHERE tt.tag_name = ANY(${validTags})
        GROUP BY t.id, t.prp_id, t.title, t.description, t.priority, t.status,
                 t.estimated_hours, t.dependencies, t.task_order, t.metadata,
                 t.created_at, t.updated_at
        ORDER BY t.created_at DESC
        LIMIT ${limit} OFFSET ${offset}
    `;
    
    return result.map(row => ({
        id: row.id,
        prpId: row.prp_id,
        title: row.title,
        description: row.description,
        priority: row.priority,
        status: row.status,
        estimatedHours: row.estimated_hours,
        dependencies: row.dependencies,
        taskOrder: row.task_order,
        metadata: row.metadata,
        tags: row.tags || [],
        createdAt: new Date(row.created_at),
        updatedAt: new Date(row.updated_at)
    }));
}
