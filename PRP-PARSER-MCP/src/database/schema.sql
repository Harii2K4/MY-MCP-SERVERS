-- PRP Parser MCP Server Database Schema
-- This schema supports PRP (Product Requirement Prompt) parsing and task management
-- with comprehensive relationships and indexing for optimal performance

-- ===================================================
-- Drop existing tables in correct order (for clean setup)
-- ===================================================
DROP TABLE IF EXISTS task_tags CASCADE;
DROP TABLE IF EXISTS tasks CASCADE;
DROP TABLE IF EXISTS prps CASCADE;

-- ===================================================
-- Main PRP (Product Requirement Prompt) Table
-- ===================================================
CREATE TABLE prps (
    id SERIAL PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    content TEXT NOT NULL,
    goals TEXT[], -- Array of extracted goals from PRP
    target_users TEXT[], -- Array of target user personas
    success_criteria TEXT[], -- Array of success criteria
    metadata JSONB DEFAULT '{}', -- Additional structured metadata from OpenAI
    complexity VARCHAR(20) CHECK (complexity IN ('low', 'medium', 'high')) DEFAULT 'medium',
    estimated_duration VARCHAR(100), -- Human-readable duration estimate
    created_by VARCHAR(100) NOT NULL, -- GitHub username of creator
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ===================================================
-- Tasks Table (Extracted from PRPs)
-- ===================================================
CREATE TABLE tasks (
    id SERIAL PRIMARY KEY,
    prp_id INTEGER NOT NULL REFERENCES prps(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    priority VARCHAR(20) CHECK (priority IN ('low', 'medium', 'high')) DEFAULT 'medium',
    status VARCHAR(20) CHECK (status IN ('pending', 'in_progress', 'completed', 'blocked')) DEFAULT 'pending',
    estimated_hours DECIMAL(5,1) CHECK (estimated_hours > 0 OR estimated_hours IS NULL),
    dependencies INTEGER[], -- Array of task IDs that this task depends on
    task_order INTEGER DEFAULT 0, -- Order/sequence of task execution
    metadata JSONB DEFAULT '{}', -- Additional task-specific information
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- ===================================================
-- Task Tags Table (Many-to-Many relationship)
-- ===================================================
CREATE TABLE task_tags (
    id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    tag_name VARCHAR(100) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- Prevent duplicate tags for the same task
    UNIQUE(task_id, tag_name)
);

-- ===================================================
-- Performance Indexes
-- ===================================================

-- PRP indexes for common queries
CREATE INDEX idx_prps_created_by ON prps(created_by);
CREATE INDEX idx_prps_complexity ON prps(complexity);
CREATE INDEX idx_prps_created_at ON prps(created_at DESC);
CREATE INDEX idx_prps_title ON prps USING gin(to_tsvector('english', title));
CREATE INDEX idx_prps_content_search ON prps USING gin(to_tsvector('english', content));

-- Task indexes for filtering and relationships
CREATE INDEX idx_tasks_prp_id ON tasks(prp_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_created_at ON tasks(created_at DESC);
CREATE INDEX idx_tasks_order ON tasks(prp_id, task_order);
CREATE INDEX idx_tasks_title ON tasks USING gin(to_tsvector('english', title));

-- Tag indexes for search and organization
CREATE INDEX idx_task_tags_task_id ON task_tags(task_id);
CREATE INDEX idx_task_tags_name ON task_tags(tag_name);
CREATE INDEX idx_task_tags_name_lower ON task_tags(LOWER(tag_name));

-- ===================================================
-- Triggers for automatic timestamp updates
-- ===================================================

-- Function to update updated_at timestamps
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply triggers to tables that need automatic timestamp updates
CREATE TRIGGER update_prps_updated_at BEFORE UPDATE ON prps 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_tasks_updated_at BEFORE UPDATE ON tasks 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ===================================================
-- Views for Common Queries
-- ===================================================

-- View to get tasks with their PRP information and tag counts
CREATE OR REPLACE VIEW tasks_with_prp_info AS
SELECT 
    t.id,
    t.prp_id,
    t.title as task_title,
    t.description,
    t.priority,
    t.status,
    t.estimated_hours,
    t.dependencies,
    t.task_order,
    t.metadata as task_metadata,
    t.created_at as task_created_at,
    t.updated_at as task_updated_at,
    p.title as prp_title,
    p.complexity as prp_complexity,
    p.created_by as prp_created_by,
    COUNT(tt.id) as tag_count,
    ARRAY_AGG(tt.tag_name ORDER BY tt.tag_name) FILTER (WHERE tt.tag_name IS NOT NULL) as tags
FROM tasks t
JOIN prps p ON t.prp_id = p.id
LEFT JOIN task_tags tt ON t.id = tt.task_id
GROUP BY t.id, t.prp_id, t.title, t.description, t.priority, t.status, 
         t.estimated_hours, t.dependencies, t.task_order, t.metadata,
         t.created_at, t.updated_at, p.title, p.complexity, p.created_by;

-- View to get PRP summary with task statistics
CREATE OR REPLACE VIEW prp_summary AS
SELECT 
    p.id,
    p.title,
    p.complexity,
    p.estimated_duration,
    p.created_by,
    p.created_at,
    p.updated_at,
    COUNT(t.id) as total_tasks,
    COUNT(t.id) FILTER (WHERE t.status = 'completed') as completed_tasks,
    COUNT(t.id) FILTER (WHERE t.status = 'in_progress') as in_progress_tasks,
    COUNT(t.id) FILTER (WHERE t.status = 'pending') as pending_tasks,
    COUNT(t.id) FILTER (WHERE t.status = 'blocked') as blocked_tasks,
    SUM(t.estimated_hours) FILTER (WHERE t.estimated_hours IS NOT NULL) as total_estimated_hours,
    ROUND(
        (COUNT(t.id) FILTER (WHERE t.status = 'completed')::float / 
         NULLIF(COUNT(t.id), 0) * 100), 2
    ) as completion_percentage
FROM prps p
LEFT JOIN tasks t ON p.id = t.prp_id
GROUP BY p.id, p.title, p.complexity, p.estimated_duration, p.created_by, p.created_at, p.updated_at;

-- ===================================================
-- Sample Data for Testing
-- ===================================================

-- Sample PRP
INSERT INTO prps (title, content, goals, target_users, success_criteria, complexity, estimated_duration, created_by) VALUES (
    'E-commerce Analytics Dashboard',
    'Build a comprehensive analytics dashboard for e-commerce platforms that provides real-time insights into sales performance, customer behavior, and inventory management. The dashboard should be built using React and TypeScript with a PostgreSQL backend.',
    ARRAY[
        'Provide real-time sales analytics',
        'Track customer behavior patterns',
        'Monitor inventory levels and alerts',
        'Generate automated reports'
    ],
    ARRAY[
        'E-commerce managers',
        'Data analysts',
        'Business stakeholders',
        'Operations teams'
    ],
    ARRAY[
        'Dashboard loads within 3 seconds',
        'Real-time data updates every 5 minutes',
        'Mobile responsive design',
        'User authentication and role management',
        '99.9% uptime requirement'
    ],
    'high',
    '6-8 weeks',
    'developer_user'
);

-- Sample tasks for the PRP
INSERT INTO tasks (prp_id, title, description, priority, status, estimated_hours, task_order, dependencies) VALUES 
(1, 'Set up project structure and dependencies', 'Initialize React TypeScript project with necessary dependencies for dashboard development', 'high', 'completed', 8, 1, ARRAY[]::INTEGER[]),
(1, 'Design database schema for analytics data', 'Create PostgreSQL schema for storing sales, customer, and inventory data', 'high', 'completed', 12, 2, ARRAY[1]),
(1, 'Implement user authentication system', 'Set up JWT-based authentication with role management', 'high', 'in_progress', 16, 3, ARRAY[1]),
(1, 'Create sales analytics components', 'Build React components for displaying sales charts and metrics', 'medium', 'pending', 20, 4, ARRAY[2, 3]),
(1, 'Implement real-time data sync', 'Set up WebSocket connections for real-time dashboard updates', 'medium', 'pending', 14, 5, ARRAY[3, 4]),
(1, 'Add inventory management features', 'Create inventory tracking and alert system', 'medium', 'pending', 18, 6, ARRAY[2]),
(1, 'Implement automated reporting', 'Build report generation and email scheduling system', 'low', 'pending', 16, 7, ARRAY[4, 5]);

-- Sample tags for tasks
INSERT INTO task_tags (task_id, tag_name) VALUES 
(1, 'setup'),
(1, 'frontend'),
(2, 'database'),
(2, 'backend'),
(3, 'authentication'),
(3, 'security'),
(4, 'frontend'),
(4, 'charts'),
(4, 'analytics'),
(5, 'realtime'),
(5, 'websocket'),
(6, 'inventory'),
(6, 'alerts'),
(7, 'reporting'),
(7, 'automation');

-- ===================================================
-- Useful Queries for Testing
-- ===================================================

-- Query to test the setup
-- SELECT 'Schema created successfully' as status;

-- Test view functionality
-- SELECT * FROM prp_summary WHERE id = 1;
-- SELECT * FROM tasks_with_prp_info WHERE prp_id = 1;

-- Test tag search functionality
-- SELECT DISTINCT tag_name FROM task_tags ORDER BY tag_name;
