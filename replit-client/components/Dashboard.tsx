/**
 * Dashboard Component - Main View
 * 
 * Displays real-time metrics from the Marcus AI extraction pipeline.
 * Wired to GraphQL backend via Apollo hooks.
 * 
 * @author Marcus AI Team
 */

import React from 'react';
import { useDashboardMetrics, useRecentJobs, useMetricsUpdates } from '../hooks/useDashboard';

interface MetricCardProps {
  title: string;
  value: string | number;
  change?: number;
  unit?: string;
  icon?: React.ReactNode;
}

function MetricCard({ title, value, change, unit, icon }: MetricCardProps) {
  const changeColor = change && change > 0 ? 'text-green-600' : 'text-red-600';
  const changeSymbol = change && change > 0 ? '+' : '';
  
  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex items-center justify-between mb-2">
        <h3 className="text-gray-600 text-sm font-medium">{title}</h3>
        {icon && <div className="text-gray-400">{icon}</div>}
      </div>
      
      <div className="flex items-baseline">
        <p className="text-3xl font-bold text-gray-900">
          {value}
          {unit && <span className="text-lg text-gray-600 ml-1">{unit}</span>}
        </p>
      </div>
      
      {change !== undefined && change !== null && (
        <div className="mt-2">
          <span className={`text-sm font-medium ${changeColor}`}>
            {changeSymbol}{change.toFixed(1)}%
          </span>
          <span className="text-gray-500 text-sm ml-1">from last period</span>
        </div>
      )}
    </div>
  );
}

interface JobRowProps {
  job: {
    id: string;
    status: string;
    stage?: string;
    progressPercent: number;
    durationMs?: number;
    chunkCount: number;
  };
}

function JobRow({ job }: JobRowProps) {
  const statusColors = {
    pending: 'bg-yellow-100 text-yellow-800',
    running: 'bg-blue-100 text-blue-800',
    completed: 'bg-green-100 text-green-800',
    failed: 'bg-red-100 text-red-800',
    cancelled: 'bg-gray-100 text-gray-800',
  };
  
  const statusColor = statusColors[job.status as keyof typeof statusColors] || 'bg-gray-100 text-gray-800';
  
  return (
    <div className="border-b border-gray-200 py-3 hover:bg-gray-50">
      <div className="flex items-center justify-between">
        <div className="flex-1">
          <div className="flex items-center gap-3">
            <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusColor}`}>
              {job.status}
            </span>
            {job.stage && (
              <span className="text-sm text-gray-600">
                Stage: {job.stage}
              </span>
            )}
            <span className="text-sm text-gray-500">
              {job.chunkCount} chunks
            </span>
          </div>
          
          {job.status === 'running' && (
            <div className="mt-2">
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full transition-all"
                  style={{ width: `${job.progressPercent}%` }}
                />
              </div>
              <span className="text-xs text-gray-500 mt-1">
                {job.progressPercent}%
              </span>
            </div>
          )}
        </div>
        
        {job.durationMs && (
          <div className="text-sm text-gray-500">
            {(job.durationMs / 1000).toFixed(1)}s
          </div>
        )}
      </div>
    </div>
  );
}

export default function Dashboard() {
  const { data: metricsData, loading: metricsLoading, error: metricsError } = useDashboardMetrics('24h');
  const { data: jobsData, loading: jobsLoading } = useRecentJobs(10);
  
  // Subscribe to real-time updates
  useMetricsUpdates();
  
  if (metricsLoading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }
  
  if (metricsError) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="bg-red-50 border border-red-200 rounded-lg p-6 max-w-md">
          <h2 className="text-red-800 font-semibold mb-2">Connection Error</h2>
          <p className="text-red-600 text-sm">{metricsError.message}</p>
          <p className="text-gray-600 text-xs mt-2">
            Check that the backend is running and NEXT_PUBLIC_GRAPHQL_URL is set correctly.
          </p>
        </div>
      </div>
    );
  }
  
  const metrics = metricsData?.dashboardMetrics;
  
  if (!metrics) {
    return <div>No data available</div>;
  }
  
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-gradient-to-r from-blue-600 to-blue-800 text-white p-8">
        <h1 className="text-4xl font-bold mb-2">AI Brain Architecture Dashboard</h1>
        <p className="text-blue-100">
          Monitor and manage your modular cognitive AI system with real-time metrics and interactive visualizations
        </p>
      </header>
      
      {/* Metrics Grid */}
      <div className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
          <MetricCard
            title="Active Modules"
            value={metrics.activeModules}
            change={metrics.activeModulesChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
              </svg>
            }
          />
          
          <MetricCard
            title="Recent Conversations"
            value={metrics.recentConversations}
            change={metrics.conversationsChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
              </svg>
            }
          />
          
          <MetricCard
            title="Memory Usage"
            value={metrics.memoryUsageGB.toFixed(1)}
            unit="GB"
            change={metrics.memoryUsageChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" />
              </svg>
            }
          />
          
          <MetricCard
            title="System Health"
            value={`${metrics.systemHealth.toFixed(0)}%`}
            change={metrics.systemHealthChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            }
          />
          
          <MetricCard
            title="Avg Latency"
            value={metrics.avgLatencyMs.toFixed(0)}
            unit="ms"
            change={metrics.avgLatencyChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
            }
          />
          
          <MetricCard
            title="Cost & Performance"
            value={`$${metrics.costPerDay.toFixed(2)}`}
            unit="/day"
            change={metrics.costChange || 0}
            icon={
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            }
          />
        </div>
        
        {/* Recent Jobs */}
        <div className="bg-white rounded-lg shadow-md p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-bold text-gray-900">Recent Pipeline Jobs</h2>
            <span className="text-sm text-gray-500">Last 24 hours</span>
          </div>
          
          {jobsLoading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600 mx-auto"></div>
            </div>
          ) : jobsData?.jobs && jobsData.jobs.length > 0 ? (
            <div className="space-y-1">
              {jobsData.jobs.map((job: any) => (
                <JobRow key={job.id} job={job} />
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <p>No jobs yet. Upload a document to start extraction.</p>
            </div>
          )}
        </div>
        
        {/* Footer Info */}
        <div className="mt-6 text-center text-sm text-gray-500">
          <p>Last updated: {new Date(metrics.lastUpdated).toLocaleString()}</p>
          <p className="mt-1">Period: {metrics.period}</p>
        </div>
      </div>
    </div>
  );
}

