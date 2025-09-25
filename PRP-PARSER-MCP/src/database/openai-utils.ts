/**
 * OpenAI integration utilities for PRP parsing and task extraction
 * Provides structured LLM responses with proper error handling and validation
 */

import OpenAI from "openai";
import { zodResponseFormat } from "openai/helpers/zod";
import { PRPAnalysisSchema, PRPTaskSchema, PRPAnalysis } from "../types/openai-types";

/**
 * OpenAI configuration and client management
 */
export class OpenAIManager {
    private client: OpenAI;
    private model: string;
    private maxTokens: number;
    private temperature: number;

    constructor(apiKey: string, model: string = "gpt-4o-mini") {
        if (!apiKey) {
            throw new Error("OpenAI API key is required");
        }

        this.client = new OpenAI({ 
            apiKey,
            // Add timeout and retry configuration for Cloudflare Workers
            timeout: 30000, // 30 seconds
            maxRetries: 2
        });
        
        this.model = model;
        this.maxTokens = 4000;
        this.temperature = 0.1; // Low temperature for consistent structured outputs
    }

    /**
     * Parse a PRP document and extract structured information using OpenAI
     */
    async parsePRP(prpContent: string, options: {
        extractionLevel?: 'basic' | 'detailed';
        includeMetadata?: boolean;
    } = {}): Promise<PRPAnalysis> {
        const { extractionLevel = 'detailed', includeMetadata = true } = options;

        try {
            const systemPrompt = this.buildPRPParsingPrompt(extractionLevel, includeMetadata);
            
            const response = await this.client.chat.completions.parse({
                model: this.model,
                messages: [
                    {
                        role: "system",
                        content: systemPrompt
                    },
                    {
                        role: "user",
                        content: `Please parse the following PRP document and extract structured information:\n\n${prpContent}`
                    }
                ],
                response_format: zodResponseFormat(PRPAnalysisSchema, "prp_analysis"),
                max_tokens: this.maxTokens,
                temperature: this.temperature
            });

            const message = response.choices[0]?.message;
            if (!message?.parsed) {
                throw new Error("No parsed content received from OpenAI");
            }
            
            return message.parsed;

        } catch (error) {
            console.error('OpenAI PRP parsing error:', error);
            
            if (error instanceof OpenAI.APIError) {
                throw new Error(`OpenAI API Error: ${error.message} (Status: ${error.status})`);
            }
            
            if (error instanceof Error) {
                throw new Error(`PRP parsing failed: ${error.message}`);
            }
            
            // Handle cases where error is not an Error instance
            throw new Error(`PRP parsing failed: ${String(error)}`);
        }
    }

    /**
     * Extract specific tasks from PRP content
     */
    async extractTasks(prpContent: string, context?: {
        existingTasks?: Array<{ title: string; description: string; }>;
        focusArea?: string;
    }): Promise<Array<typeof PRPTaskSchema._type>> {
        try {
            const systemPrompt = this.buildTaskExtractionPrompt(context);
            
            const response = await this.client.chat.completions.parse({
                model: this.model,
                messages: [
                    {
                        role: "system",
                        content: systemPrompt
                    },
                    {
                        role: "user",
                        content: `Extract actionable tasks from this PRP content:\n\n${prpContent}`
                    }
                ],
                response_format: zodResponseFormat(PRPTaskSchema.array(), "task_extraction"),
                max_tokens: this.maxTokens,
                temperature: this.temperature
            });

            const message = response.choices[0]?.message;
            if (!message?.parsed) {
                throw new Error("No parsed tasks received from OpenAI");
            }
            
            return message.parsed;

        } catch (error) {
            console.error('OpenAI task extraction error:', error);
            
            if (error instanceof OpenAI.APIError) {
                throw new Error(`OpenAI API Error: ${error.message} (Status: ${error.status})`);
            }
            
            if (error instanceof Error) {
                throw new Error(`Task extraction failed: ${error.message}`);
            }
            
            // Handle cases where error is not an Error instance
            throw new Error(`Task extraction failed: ${String(error)}`);
        }
    }

    /**
     * Analyze PRP structure and provide recommendations
     */
    async analyzePRPStructure(prpContent: string): Promise<{
        completeness: 'low' | 'medium' | 'high';
        missingElements: string[];
        suggestions: string[];
        estimatedComplexity: 'low' | 'medium' | 'high';
        qualityScore: number; // 0-100
    }> {
        try {
            const systemPrompt = `
You are a PRP (Product Requirement Prompt) analysis expert. Analyze the given PRP for completeness, structure, and quality.

Evaluate these aspects:
1. Completeness - Are all essential sections present (Purpose, Goals, Requirements, Success Criteria)?
2. Clarity - Are requirements clearly defined and unambiguous?
3. Feasibility - Are the requirements technically feasible and well-scoped?
4. Structure - Is the document well-organized and easy to follow?

Provide your analysis in the following JSON format:
{
  "completeness": "low" | "medium" | "high",
  "missingElements": ["array", "of", "missing", "sections"],
  "suggestions": ["array", "of", "improvement", "suggestions"],
  "estimatedComplexity": "low" | "medium" | "high",
  "qualityScore": number (0-100)
}
            `;

            const response = await this.client.chat.completions.create({
                model: this.model,
                messages: [
                    {
                        role: "system",
                        content: systemPrompt
                    },
                    {
                        role: "user",
                        content: `Analyze this PRP document:\n\n${prpContent}`
                    }
                ],
                max_tokens: 1000,
                temperature: this.temperature
            });

            const content = response.choices[0]?.message?.content;
            if (!content) {
                throw new Error("No content received from OpenAI");
            }

            // Clean the content by removing markdown code block formatting
            const cleanedContent = this.cleanJSONResponse(content);
            return JSON.parse(cleanedContent);

        } catch (error) {
            console.error('OpenAI PRP analysis error:', error);
            
            if (error instanceof OpenAI.APIError) {
                throw new Error(`OpenAI API Error: ${error.message} (Status: ${error.status})`);
            }
            
            if (error instanceof Error) {
                throw new Error(`PRP analysis failed: ${error.message}`);
            }
            
            // Handle cases where error is not an Error instance
            throw new Error(`PRP analysis failed: ${String(error)}`);
        }
    }

    /**
     * Build system prompt for PRP parsing
     */
    private buildPRPParsingPrompt(extractionLevel: string, includeMetadata: boolean): string {
        const basePrompt = `
You are an expert PRP (Product Requirement Prompt) parser that extracts structured information from technical documents.

Your task is to analyze a PRP document and extract:
1. Main goals and objectives
2. Target users and personas  
3. Success criteria and metrics
4. Actionable tasks with priorities and estimates
5. Technical requirements and constraints

${includeMetadata ? `
Also analyze:
- Overall complexity level (low/medium/high)
- Estimated project duration
- Key technical dependencies
- Risk factors and mitigation strategies
` : ''}

Follow these guidelines:
- Extract specific, actionable tasks (not vague descriptions)
- Assign realistic priority levels based on dependencies and business impact
- Provide time estimates in hours for development tasks
- Identify clear dependencies between tasks
- Use descriptive but concise task titles
- Include relevant technical tags for categorization

${extractionLevel === 'detailed' ? `
For detailed extraction:
- Break down large features into smaller, manageable tasks
- Include setup, implementation, testing, and documentation tasks
- Consider integration points and API design tasks
- Add deployment and monitoring considerations
` : `
For basic extraction:
- Focus on high-level feature tasks
- Group related functionality together
- Provide general time estimates
`}

Output your analysis as valid JSON following the provided schema.
        `;

        return basePrompt.trim();
    }

    /**
     * Build system prompt for task extraction
     */
    private buildTaskExtractionPrompt(context?: {
        existingTasks?: Array<{ title: string; description: string; }>;
        focusArea?: string;
    }): string {
        let prompt = `
You are a task extraction specialist. Extract specific, actionable development tasks from PRP content.

Guidelines for task extraction:
- Each task should be specific and measurable
- Include clear acceptance criteria in descriptions
- Estimate effort in hours (1-40 hour range)
- Assign appropriate priority levels (low/medium/high)
- Add relevant technical tags for categorization
- Consider dependencies between tasks

Focus on extracting:
- Development tasks (coding, implementation)
- Design tasks (UI/UX, architecture)
- Testing tasks (unit, integration, end-to-end)
- Documentation tasks
- Setup and configuration tasks
- Deployment and DevOps tasks
        `;

        if (context?.focusArea) {
            prompt += `\n\nSpecial focus area: ${context.focusArea}`;
        }

        if (context?.existingTasks && context.existingTasks.length > 0) {
            prompt += `\n\nExisting tasks to avoid duplicating:\n`;
            context.existingTasks.forEach(task => {
                prompt += `- ${task.title}: ${task.description}\n`;
            });
        }

        prompt += `\n\nOutput the tasks as a JSON array following the provided schema.`;

        return prompt.trim();
    }

    /**
     * Clean JSON response by removing markdown formatting
     */
    private cleanJSONResponse(content: string): string {
        // Remove markdown code block formatting (```json...```)
        let cleaned = content.trim();
        
        // Remove opening code block markers
        cleaned = cleaned.replace(/^```(?:json)?\s*\n?/i, '');
        
        // Remove closing code block markers
        cleaned = cleaned.replace(/\n?```\s*$/i, '');
        
        // Remove any remaining leading/trailing whitespace
        return cleaned.trim();
    }

    /**
     * Get usage statistics for monitoring costs
     */
    getUsageStats(): {
        model: string;
        maxTokens: number;
        temperature: number;
    } {
        return {
            model: this.model,
            maxTokens: this.maxTokens,
            temperature: this.temperature
        };
    }

    /**
     * Update model configuration
     */
    updateConfig(config: {
        model?: string;
        maxTokens?: number;
        temperature?: number;
    }): void {
        if (config.model) this.model = config.model;
        if (config.maxTokens) this.maxTokens = config.maxTokens;
        if (config.temperature !== undefined) this.temperature = config.temperature;
    }
}

/**
 * Utility function to create OpenAI manager instance
 */
export function createOpenAIManager(env: Env): OpenAIManager {
    const apiKey = (env as any).OPENAI_API_KEY;
    const model = (env as any).OPENAI_MODEL || 'gpt-4o-mini';
    
    if (!apiKey) {
        throw new Error('OPENAI_API_KEY environment variable is required');
    }
    
    return new OpenAIManager(apiKey, model);
}

/**
 * Error handling utilities for OpenAI operations
 */
export function handleOpenAIError(error: unknown): string {
    if (error instanceof OpenAI.APIError) {
        switch (error.status) {
            case 401:
                return "Invalid OpenAI API key. Please check your configuration.";
            case 429:
                return "OpenAI API rate limit exceeded. Please try again later.";
            case 500:
                return "OpenAI service is temporarily unavailable. Please try again.";
            case 503:
                return "OpenAI service overloaded. Please try again in a few moments.";
            default:
                return `OpenAI API error: ${error.message}`;
        }
    }
    
    if (error instanceof Error) {
        return error.message;
    }
    
    return "Unknown error occurred during OpenAI operation";
}

/**
 * Validate PRP content before sending to OpenAI
 */
export function validatePRPContent(content: string): { isValid: boolean; error?: string } {
    if (!content || content.trim().length === 0) {
        return { isValid: false, error: "PRP content cannot be empty" };
    }
    
    if (content.length < 100) {
        return { isValid: false, error: "PRP content is too short (minimum 100 characters required)" };
    }
    
    if (content.length > 50000) {
        return { isValid: false, error: "PRP content is too long (maximum 50,000 characters allowed)" };
    }
    
    // Check for minimum structure indicators
    const hasGoals = /goal|objective|purpose|aim/i.test(content);
    const hasRequirements = /requirement|feature|functionality|must|should/i.test(content);
    
    if (!hasGoals && !hasRequirements) {
        return { 
            isValid: false, 
            error: "PRP content should contain goals/objectives and requirements/features" 
        };
    }
    
    return { isValid: true };
}
