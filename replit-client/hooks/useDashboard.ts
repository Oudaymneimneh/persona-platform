/**
 * React Hooks for Dashboard Queries
 * 
 * Provides typed hooks for fetching dashboard data from GraphQL API.
 * 
 * @author Marcus AI Team
 */

import { useQuery, useMutation, useSubscription, gql } from '@apollo/client';

// =====================================================
// QUERIES
// =====================================================

export const DASHBOARD_METRICS_QUERY = gql`
  query DashboardMetrics($period: String = "24h") {
    dashboardMetrics(period: $period) {
      activeModules
      activeModulesChange
      recentConversations
      conversationsChange
      memoryUsageGB
      memoryUsageChange
      systemHealth
      systemHealthChange
      avgLatencyMs
      avgLatencyChange
      costPerDay
      costChange
      period
      lastUpdated
    }
  }
`;

export const RECENT_JOBS_QUERY = gql`
  query RecentJobs($limit: Int = 10) {
    jobs(limit: $limit) {
      id
      status
      stage
      progressPercent
      durationMs
      createdAt
      chunkCount
      avgChunkScore
    }
  }
`;

export const BRAIN_MAP_QUERY = gql`
  query BrainMap($jobId: UUID) {
    brainMap(jobId: $jobId) {
      nodes {
        id
        nodeType
        label
        description
        metadata
      }
      edges {
        id
        sourceNodeId
        targetNodeId
        edgeType
        weight
      }
      metadata
    }
  }
`;

export const JOB_DETAIL_QUERY = gql`
  query JobDetail($id: UUID!) {
    job(id: $id) {
      id
      status
      stage
      config
      progressPercent
      errorMessage
      startedAt
      completedAt
      durationMs
      chunkCount
      avgChunkScore
    }
  }
`;

export const CHUNKS_QUERY = gql`
  query Chunks($filter: ChunkFilter, $limit: Int = 100, $offset: Int = 0) {
    chunks(filter: $filter, limit: $limit, offset: $offset) {
      id
      text
      finalScore
      extractorType
      entities {
        text
        type
        count
      }
      relevanceReason
      createdAt
    }
  }
`;

// =====================================================
// MUTATIONS
// =====================================================

export const CREATE_DOCUMENT_MUTATION = gql`
  mutation CreateDocument($input: CreateDocumentInput!) {
    createDocument(input: $input) {
      id
      title
      sourceType
      createdAt
    }
  }
`;

export const RUN_PIPELINE_MUTATION = gql`
  mutation RunPipeline($input: RunPipelineInput!) {
    runPipeline(input: $input) {
      id
      status
      progressPercent
      createdAt
    }
  }
`;

// =====================================================
// SUBSCRIPTIONS
// =====================================================

export const JOB_UPDATED_SUBSCRIPTION = gql`
  subscription JobUpdated($jobId: UUID) {
    jobUpdated(jobId: $jobId) {
      id
      status
      stage
      progressPercent
      errorMessage
      durationMs
    }
  }
`;

export const METRICS_UPDATED_SUBSCRIPTION = gql`
  subscription MetricsUpdated {
    metricsUpdated {
      activeModules
      recentConversations
      systemHealth
      avgLatencyMs
      lastUpdated
    }
  }
`;

// =====================================================
// HOOKS
// =====================================================

/**
 * Fetch dashboard metrics (Active Modules, System Health, etc.)
 */
export function useDashboardMetrics(period: string = '24h') {
  return useQuery(DASHBOARD_METRICS_QUERY, {
    variables: { period },
    pollInterval: 30000, // Refresh every 30s
  });
}

/**
 * Fetch recent jobs
 */
export function useRecentJobs(limit: number = 10) {
  return useQuery(RECENT_JOBS_QUERY, {
    variables: { limit },
    pollInterval: 15000, // Refresh every 15s
  });
}

/**
 * Fetch brain map for visualization
 */
export function useBrainMap(jobId?: string) {
  return useQuery(BRAIN_MAP_QUERY, {
    variables: { jobId },
    skip: !jobId,
  });
}

/**
 * Fetch job details
 */
export function useJobDetail(jobId: string) {
  return useQuery(JOB_DETAIL_QUERY, {
    variables: { id: jobId },
  });
}

/**
 * Fetch chunks with optional filters
 */
export function useChunks(
  filter?: {
    jobId?: string;
    minScore?: number;
    extractorType?: string;
    searchText?: string;
  },
  limit: number = 100,
  offset: number = 0
) {
  return useQuery(CHUNKS_QUERY, {
    variables: { filter, limit, offset },
  });
}

/**
 * Create a new document
 */
export function useCreateDocument() {
  return useMutation(CREATE_DOCUMENT_MUTATION, {
    refetchQueries: ['RecentJobs'],
  });
}

/**
 * Run extraction pipeline
 */
export function useRunPipeline() {
  return useMutation(RUN_PIPELINE_MUTATION, {
    refetchQueries: ['RecentJobs', 'DashboardMetrics'],
  });
}

/**
 * Subscribe to job updates
 */
export function useJobUpdates(jobId?: string) {
  return useSubscription(JOB_UPDATED_SUBSCRIPTION, {
    variables: { jobId },
    skip: !jobId,
  });
}

/**
 * Subscribe to dashboard metrics updates
 */
export function useMetricsUpdates() {
  return useSubscription(METRICS_UPDATED_SUBSCRIPTION);
}

