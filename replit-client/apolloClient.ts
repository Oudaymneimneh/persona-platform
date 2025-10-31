/**
 * Apollo Client Setup for Replit Dashboard
 * 
 * Provides typed GraphQL client for the Marcus AI backend.
 * Includes authentication, caching, and real-time subscriptions.
 * 
 * @author Marcus AI Team
 */

import {
  ApolloClient,
  InMemoryCache,
  HttpLink,
  split,
  ApolloLink,
  from,
} from '@apollo/client';
import { GraphQLWsLink } from '@apollo/client/link/subscriptions';
import { getMainDefinition } from '@apollo/client/utilities';
import { onError } from '@apollo/client/link/error';
import { setContext } from '@apollo/client/link/context';
import { createClient as createWsClient } from 'graphql-ws';

// =====================================================
// CONFIGURATION
// =====================================================

const GRAPHQL_HTTP_URL = process.env.NEXT_PUBLIC_GRAPHQL_URL || 'http://localhost:8000/graphql';
const GRAPHQL_WS_URL = process.env.NEXT_PUBLIC_GRAPHQL_WS_URL || 'ws://localhost:8000/graphql';
const API_KEY = process.env.NEXT_PUBLIC_API_KEY || '';

// =====================================================
// HTTP LINK
// =====================================================

const httpLink = new HttpLink({
  uri: GRAPHQL_HTTP_URL,
  credentials: 'include',
});

// =====================================================
// WEBSOCKET LINK (for subscriptions)
// =====================================================

const wsClient = createWsClient({
  url: GRAPHQL_WS_URL,
  connectionParams: () => ({
    authToken: API_KEY,
  }),
  lazy: true,
  retryAttempts: 5,
  retryWait: async (retries) => {
    await new Promise((resolve) => setTimeout(resolve, Math.min(1000 * 2 ** retries, 10000)));
  },
});

const wsLink = new GraphQLWsLink(wsClient);

// =====================================================
// AUTH LINK (inject API key)
// =====================================================

const authLink = setContext((_, { headers }) => {
  return {
    headers: {
      ...headers,
      'X-API-Key': API_KEY,
      'Content-Type': 'application/json',
    },
  };
});

// =====================================================
// ERROR LINK (logging & recovery)
// =====================================================

const errorLink = onError(({ graphQLErrors, networkError, operation, forward }) => {
  if (graphQLErrors) {
    graphQLErrors.forEach(({ message, locations, path, extensions }) => {
      console.error(
        `[GraphQL error]: Message: ${message}, Location: ${locations}, Path: ${path}`,
        extensions
      );
    });
  }

  if (networkError) {
    console.error(`[Network error]: ${networkError}`);
  }

  // Optional: retry logic
  // return forward(operation);
});

// =====================================================
// SPLIT LINK (HTTP vs WebSocket)
// =====================================================

const splitLink = split(
  ({ query }) => {
    const definition = getMainDefinition(query);
    return (
      definition.kind === 'OperationDefinition' &&
      definition.operation === 'subscription'
    );
  },
  wsLink,
  httpLink
);

// =====================================================
// CACHE CONFIGURATION
// =====================================================

const cache = new InMemoryCache({
  typePolicies: {
    Query: {
      fields: {
        dashboardMetrics: {
          merge(existing, incoming) {
            return incoming;
          },
        },
        jobs: {
          keyArgs: ['status', 'limit', 'offset'],
          merge(existing = [], incoming, { args }) {
            if (args?.offset === 0) {
              return incoming;
            }
            return [...existing, ...incoming];
          },
        },
        chunks: {
          keyArgs: ['filter', 'limit', 'offset'],
          merge(existing = [], incoming, { args }) {
            if (args?.offset === 0) {
              return incoming;
            }
            return [...existing, ...incoming];
          },
        },
      },
    },
    Job: {
      fields: {
        updatedAt: {
          read(existing) {
            return existing ? new Date(existing) : null;
          },
        },
      },
    },
    DashboardMetrics: {
      keyFields: ['period'],
    },
  },
});

// =====================================================
// APOLLO CLIENT
// =====================================================

export const apolloClient = new ApolloClient({
  link: from([errorLink, authLink, splitLink]),
  cache,
  defaultOptions: {
    watchQuery: {
      fetchPolicy: 'cache-and-network',
      errorPolicy: 'all',
    },
    query: {
      fetchPolicy: 'network-only',
      errorPolicy: 'all',
    },
    mutate: {
      errorPolicy: 'all',
    },
  },
  name: 'marcus-ai-replit-client',
  version: '1.0.0',
});

// =====================================================
// HELPER HOOKS & UTILITIES
// =====================================================

/**
 * Get authentication headers for non-GraphQL requests
 */
export function getAuthHeaders() {
  return {
    'X-API-Key': API_KEY,
    'Content-Type': 'application/json',
  };
}

/**
 * Reset Apollo cache and WebSocket connection
 */
export async function resetApolloClient() {
  await apolloClient.clearStore();
  wsClient.dispose();
}

/**
 * Manually refetch dashboard metrics
 */
export async function refetchDashboard() {
  await apolloClient.refetchQueries({
    include: ['DashboardMetrics', 'PipelineStats'],
  });
}

export default apolloClient;

