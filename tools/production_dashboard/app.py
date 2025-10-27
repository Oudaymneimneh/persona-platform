#!/usr/bin/env python3
"""
Production-Ready Streamlit Dashboard
=====================================

Stateless, restart-safe dashboard backed by durable event storage.

Design Principles:
1. Stateless UI: st.session_state is a cache, not the source of truth
2. Event-sourced: All state derived from replaying events
3. Restart-safe: Kill the process, restart → identical state
4. Observable: Health checks, metrics, audit trail built-in
5. Reliable: Backups, exports, graceful degradation

Run:
    streamlit run tools/production_dashboard/app.py
    
Environment Variables:
    APP_DB_PATH: SQLite database path
    APP_ANALYTICS_PATH: Parquet analytics directory
    APP_BACKUP_DIR: Backup storage location
    APP_LOG_LEVEL: Logging level (debug|info|warning|error)
"""

import sys
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Add parent directories to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from tools.production_dashboard import (
        create_dashboard_service,
        get_config,
        DomainEvent,
        EventKind,
    )
    from tools.production_dashboard.services.dashboard_service import DashboardState
    from src.core.reasoning_engine import UnifiedReasoningEngine
except ImportError as e:
    st.error(f"❌ Import error: {e}")
    st.error("Please ensure all dependencies are installed: pip install -r requirements.txt")
    st.stop()


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Page configuration
config = get_config()
st.set_page_config(
    page_title=config.dashboard_title,
    page_icon=config.page_icon,
    layout="wide",
    initial_sidebar_state="expanded"
)


# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #f0f2f6 0%, #e8eaf0 100%);
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background: #f8d7da;
        border: 1px solid #f5c6cb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-box {
        background: #d1ecf1;
        border: 1px solid #bee5eb;
        border-radius: 5px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


def initialize_system() -> bool:
    """
    Initialize system with durable services.
    
    This is called once per session. The dashboard service handles
    rehydration from events, so we get consistent state on restart.
    """
    if "initialized" in st.session_state and st.session_state.initialized:
        return True
    
    with st.spinner("🏛️ Initializing Production Dashboard..."):
        try:
            start_time = datetime.utcnow()
            
            # Create dashboard service (with event repository)
            st.session_state.service = create_dashboard_service()
            
            # Rehydrate state from events
            st.session_state.dashboard_state = st.session_state.service.rehydrate()
            
            # Initialize Marcus AI engine (optional, for live queries)
            try:
                st.session_state.engine = UnifiedReasoningEngine()
                engine_initialized = True
            except Exception as e:
                logger.warning(f"Marcus AI engine not available: {e}")
                st.session_state.engine = None
                engine_initialized = False
            
            # Log startup event
            startup_time_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
            components = ["dashboard_service", "event_repository"]
            if engine_initialized:
                components.append("reasoning_engine")
            
            st.session_state.service.log_system_startup(
                version=config.version,
                components=components,
                startup_time_ms=startup_time_ms,
                config={
                    "db_path": str(config.database.db_path),
                    "rehydration_days": config.rehydration_window_days,
                }
            )
            
            st.session_state.initialized = True
            st.session_state.startup_time = start_time
            
            logger.info(f"✅ System initialized in {startup_time_ms:.2f}ms")
            return True
            
        except Exception as e:
            logger.error(f"❌ Initialization failed: {e}", exc_info=True)
            st.error(f"Failed to initialize: {e}")
            return False


def main():
    """Main dashboard application"""
    
    # Header
    st.markdown(
        f'<div class="main-header">{config.page_icon} {config.dashboard_title}</div>',
        unsafe_allow_html=True
    )
    
    # Initialize
    if not initialize_system():
        st.stop()
    
    # Sidebar navigation
    st.sidebar.title("📋 Navigation")
    page = st.sidebar.radio(
        "Select View",
        [
            "🏠 Overview",
            "🔍 Query Testing",
            "📊 Metrics & Analytics",
            "🔧 System Health",
            "💾 Data Management",
            "📈 Event Explorer",
        ]
    )
    
    # System status in sidebar
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🎯 System Status")
    
    health = st.session_state.service.get_health_status()
    
    if health["repository"]["reachable"]:
        st.sidebar.success("✅ Repository Online")
        st.sidebar.metric(
            "Events Stored",
            f"{health['repository']['event_count']:,}"
        )
        st.sidebar.metric(
            "DB Size",
            f"{health['repository']['storage_size_bytes'] / 1024 / 1024:.1f} MB"
        )
    else:
        st.sidebar.error("❌ Repository Offline")
    
    # Quick stats
    state: DashboardState = st.session_state.dashboard_state
    
    with st.sidebar.expander("📊 Quick Stats"):
        st.write(f"**Total Queries:** {state['total_queries']}")
        st.write(f"**Success Rate:** {state['successful_queries'] / state['total_queries'] * 100:.1f}%" if state['total_queries'] > 0 else "N/A")
        st.write(f"**Query History:** {len(state['query_history'])} items")
        
        if state['last_startup']:
            st.write(f"**Last Startup:** {state['last_startup'][:19]}")
    
    # Route to selected page
    if page == "🏠 Overview":
        show_overview()
    elif page == "🔍 Query Testing":
        show_query_testing()
    elif page == "📊 Metrics & Analytics":
        show_metrics_analytics()
    elif page == "🔧 System Health":
        show_system_health()
    elif page == "💾 Data Management":
        show_data_management()
    elif page == "📈 Event Explorer":
        show_event_explorer()


def show_overview():
    """Dashboard overview with key metrics"""
    st.header("🏠 System Overview")
    
    state: DashboardState = st.session_state.dashboard_state
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Queries",
            f"{state['total_queries']:,}",
            help="All queries (successful + failed)"
        )
    
    with col2:
        success_rate = (state['successful_queries'] / state['total_queries'] * 100) if state['total_queries'] > 0 else 0
        st.metric(
            "Success Rate",
            f"{success_rate:.1f}%",
            delta=f"{state['successful_queries']}/{state['total_queries']}",
            help="Successful queries / total queries"
        )
    
    with col3:
        avg_latency = (sum(state['latencies']) / len(state['latencies'])) if state['latencies'] else 0
        st.metric(
            "Avg Latency",
            f"{avg_latency:.0f}ms",
            help="Average query response time"
        )
    
    with col4:
        st.metric(
            "Query History",
            len(state['query_history']),
            help=f"Last {config.rehydration_window_days} days"
        )
    
    # Model usage
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🤖 Model Usage")
        
        if state['model_usage']:
            df_models = pd.DataFrame(
                [(model, count) for model, count in state['model_usage'].items()],
                columns=['Model', 'Queries']
            )
            
            fig = px.pie(
                df_models,
                values='Queries',
                names='Model',
                title="Query Distribution by Model"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No model usage data yet")
    
    with col2:
        st.subheader("⏱️ Latency Distribution")
        
        if state['latencies']:
            fig = px.histogram(
                state['latencies'],
                nbins=30,
                title="Response Time Distribution",
                labels={'value': 'Latency (ms)', 'count': 'Count'}
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No latency data yet")
    
    # Recent activity
    if state['query_history']:
        st.markdown("---")
        st.subheader("📝 Recent Activity")
        
        recent = state['query_history'][-10:]
        
        for i, query in enumerate(reversed(recent), 1):
            with st.expander(
                f"{i}. {query['query'][:80]}..." if len(query['query']) > 80 else f"{i}. {query['query']}"
            ):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Timestamp:** {query['timestamp'][:19]}")
                    st.write(f"**Model:** {query['model_used']}")
                
                with col2:
                    st.write(f"**Latency:** {query['total_time_ms']:.0f}ms")
                    st.write(f"**Passages:** {len(query['context_passages'])}")
                
                st.markdown("**Response:**")
                st.info(query['response'][:500] + "..." if len(query['response']) > 500 else query['response'])
    
    # Rehydration info
    st.markdown("---")
    st.info(
        f"💡 **Stateless Design:** This dashboard state was rehydrated from {state['total_queries']} "
        f"events spanning the last {config.rehydration_window_days} days. "
        "You can restart the process at any time without losing data."
    )


def show_query_testing():
    """Interactive query testing with Marcus AI"""
    st.header("🔍 Query Testing & Live Monitoring")
    
    if st.session_state.engine is None:
        st.warning("⚠️ Marcus AI engine not available. This page requires a live engine instance.")
        st.info("The engine couldn't be initialized. Check your API keys and dependencies.")
        return
    
    st.markdown("""
    Test queries and watch them flow through the system.
    All executions are logged as events for audit and analytics.
    """)
    
    # Query input
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_input(
            "💬 Ask Marcus:",
            placeholder="e.g., How should I deal with anger?"
        )
    
    with col2:
        model_choice = st.selectbox(
            "🧠 Model",
            ["auto", "claude", "gpt-4"]
        )
    
    if st.button("🚀 Execute Query", type="primary"):
        if not query:
            st.warning("Please enter a question")
        else:
            execute_query_with_logging(query, model_choice)
    
    # Query history from state
    state: DashboardState = st.session_state.dashboard_state
    
    if state['query_history']:
        st.markdown("---")
        st.subheader("📜 Query History (from events)")
        
        for i, hist in enumerate(reversed(state['query_history'][-20:]), 1):
            with st.expander(
                f"{i}. [{hist['timestamp'][11:19]}] {hist['query'][:60]}..." 
                if len(hist['query']) > 60 else f"{i}. [{hist['timestamp'][11:19]}] {hist['query']}"
            ):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Model:** {hist['model_used']}")
                
                with col2:
                    st.write(f"**Latency:** {hist['total_time_ms']:.0f}ms")
                
                with col3:
                    st.write(f"**Passages:** {len(hist['context_passages'])}")
                
                st.markdown("**Response:**")
                st.success(hist['response'])


def execute_query_with_logging(query: str, model: str):
    """Execute query and log as event"""
    import time
    
    service = st.session_state.service
    engine = st.session_state.engine
    
    with st.status("🔄 Processing query...", expanded=True) as status:
        try:
            # Step 1: Retrieve context
            st.write("📚 Retrieving context...")
            start = time.time()
            context_passages = engine._retrieve_context(query, 5)
            retrieval_time = time.time() - start
            st.write(f"✅ Retrieved {len(context_passages)} passages in {retrieval_time:.2f}s")
            
            # Step 2: Personality analysis
            st.write("🎭 Analyzing personality...")
            start = time.time()
            influence = engine.personality.influence_response(query)
            personality_time = time.time() - start
            st.write(f"✅ Personality applied in {personality_time:.2f}s")
            
            # Step 3: Route
            st.write("🧠 Routing to model...")
            start = time.time()
            selected_model = engine._route_query(query, influence) if model == 'auto' else model
            routing_time = time.time() - start
            st.write(f"✅ Selected {selected_model} in {routing_time:.2f}s")
            
            # Step 4: Build prompt
            st.write("✍️ Building prompt...")
            start = time.time()
            prompt = engine._build_prompt(query, context_passages, influence)
            prompt_time = time.time() - start
            st.write(f"✅ Prompt built in {prompt_time:.2f}s")
            
            # Step 5: Generate
            st.write("💬 Generating response...")
            start = time.time()
            response = engine._generate_response(prompt, selected_model, influence['temperature_bias'])
            generation_time = time.time() - start
            st.write(f"✅ Response generated in {generation_time:.2f}s")
            
            total_time = retrieval_time + personality_time + routing_time + prompt_time + generation_time
            
            # Log to event store
            timings = {
                "retrieval": retrieval_time,
                "personality": personality_time,
                "routing": routing_time,
                "prompt": prompt_time,
                "generation": generation_time,
                "total": total_time,
            }
            
            service.log_query_execution(
                query_text=query,
                response_text=response,
                model_used=selected_model,
                timings=timings,
                context_passages=context_passages,
                personality_influence=influence,
            )
            
            # Rehydrate to update UI state
            st.session_state.dashboard_state = service.rehydrate()
            
            status.update(label="✅ Query complete!", state="complete")
            
            # Show result
            st.markdown("---")
            st.subheader("💬 Marcus's Response")
            st.success(response)
            
            # Performance
            st.markdown("---")
            st.subheader("📊 Performance")
            
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.metric("Retrieval", f"{retrieval_time:.2f}s")
            with col2:
                st.metric("Personality", f"{personality_time:.2f}s")
            with col3:
                st.metric("Routing", f"{routing_time:.2f}s")
            with col4:
                st.metric("Prompt", f"{prompt_time:.2f}s")
            with col5:
                st.metric("Generation", f"{generation_time:.2f}s")
            
            st.metric("**Total**", f"{total_time:.2f}s")
            
        except Exception as e:
            logger.error(f"Query execution failed: {e}", exc_info=True)
            
            # Log failure event
            service.log_query_failure(
                query_text=query,
                error=e,
                model_attempted=model,
            )
            
            # Rehydrate
            st.session_state.dashboard_state = service.rehydrate()
            
            status.update(label="❌ Query failed", state="error")
            st.error(f"Query failed: {e}")


def show_metrics_analytics():
    """Metrics and analytics dashboard"""
    st.header("📊 Metrics & Analytics")
    
    service = st.session_state.service
    state: DashboardState = st.session_state.dashboard_state
    
    # Time range selector
    st.subheader("📅 Time Range")
    
    col1, col2 = st.columns(2)
    
    with col1:
        days_back = st.selectbox(
            "Select Period",
            [1, 7, 30, 90],
            index=1,
            format_func=lambda x: f"Last {x} days"
        )
    
    start_time = datetime.utcnow() - timedelta(days=days_back)
    end_time = datetime.utcnow()
    
    # Compute metrics
    with st.spinner("Computing metrics..."):
        metrics = service.compute_metrics(start_time, end_time)
    
    # Key metrics
    st.markdown("---")
    st.subheader("📈 Key Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Queries", f"{metrics['total_queries']:,}")
    
    with col2:
        st.metric("Success Rate", f"{metrics['success_rate']:.1f}%")
    
    with col3:
        if metrics['p95_latency_ms']:
            st.metric("P95 Latency", f"{metrics['p95_latency_ms']:.0f}ms")
        else:
            st.metric("P95 Latency", "N/A")
    
    with col4:
        if metrics['mean_latency_ms']:
            st.metric("Mean Latency", f"{metrics['mean_latency_ms']:.0f}ms")
        else:
            st.metric("Mean Latency", "N/A")
    
    # Latency percentiles
    if metrics['p50_latency_ms']:
        st.markdown("---")
        st.subheader("⏱️ Latency Percentiles")
        
        percentile_data = {
            "Percentile": ["P50", "P95", "P99", "Mean"],
            "Latency (ms)": [
                metrics['p50_latency_ms'] or 0,
                metrics['p95_latency_ms'] or 0,
                metrics['p99_latency_ms'] or 0,
                metrics['mean_latency_ms'] or 0,
            ]
        }
        
        df_percentiles = pd.DataFrame(percentile_data)
        
        fig = px.bar(
            df_percentiles,
            x="Percentile",
            y="Latency (ms)",
            title="Latency Distribution",
            color="Latency (ms)",
            color_continuous_scale="Blues"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Model usage
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🤖 Model Usage")
        
        if metrics['model_usage']:
            df_models = pd.DataFrame(
                [(model, count) for model, count in metrics['model_usage'].items()],
                columns=['Model', 'Queries']
            )
            
            fig = px.bar(
                df_models,
                x='Model',
                y='Queries',
                title="Queries by Model",
                color='Model'
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No model usage data")
    
    with col2:
        st.subheader("❌ Error Types")
        
        if metrics['error_types']:
            df_errors = pd.DataFrame(
                [(error, count) for error, count in metrics['error_types'].items()],
                columns=['Error Type', 'Count']
            )
            
            fig = px.bar(
                df_errors,
                x='Count',
                y='Error Type',
                orientation='h',
                title="Error Taxonomy"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ No errors in this period!")


def show_system_health():
    """System health and diagnostics"""
    st.header("🔧 System Health")
    
    service = st.session_state.service
    
    # Health check
    health = service.get_health_status()
    
    # Repository health
    st.subheader("🗄️ Event Repository")
    
    repo_health = health["repository"]
    
    if repo_health["reachable"]:
        st.success("✅ Repository is healthy")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Events", f"{repo_health['event_count']:,}")
        
        with col2:
            st.metric("DB Size", f"{repo_health['storage_size_bytes'] / 1024 / 1024:.1f} MB")
        
        with col3:
            if repo_health.get('wal_size_bytes'):
                st.metric("WAL Size", f"{repo_health['wal_size_bytes'] / 1024:.1f} KB")
        
        st.write(f"**DB Path:** `{repo_health['db_path']}`")
        
        if repo_health.get('last_write'):
            st.write(f"**Last Write:** {repo_health['last_write'][:19]}")
        
        if repo_health.get('last_read'):
            st.write(f"**Last Read:** {repo_health['last_read'][:19]}")
    else:
        st.error("❌ Repository is unreachable")
        st.write(f"**Error:** {repo_health.get('error', 'Unknown')}")
    
    # Analytics health
    if "analytics" in health:
        st.markdown("---")
        st.subheader("📈 Analytics Store")
        
        analytics = health["analytics"]
        
        if "error" in analytics:
            st.warning(f"⚠️ Analytics: {analytics['error']}")
        else:
            st.success("✅ Analytics store is healthy")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Active Files", analytics.get('active_files', 0))
            
            with col2:
                st.metric("Active Size", f"{analytics.get('active_size_mb', 0):.1f} MB")
            
            with col3:
                st.metric("Archive Size", f"{analytics.get('archive_size_mb', 0):.1f} MB")
    
    # Configuration
    st.markdown("---")
    st.subheader("⚙️ Configuration")
    
    with st.expander("View Configuration"):
        st.code(config.display_config(), language="text")
    
    # Kill-and-restore test
    st.markdown("---")
    st.subheader("🧪 Restart Safety Test")
    
    st.markdown("""
    **Stateless Design Verification:**
    
    This dashboard is restart-safe. To verify:
    1. Note the current state (queries, metrics, etc.)
    2. Stop the Streamlit process (Ctrl+C)
    3. Restart: `streamlit run tools/production_dashboard/app.py`
    4. State should be identical (rehydrated from events)
    
    💡 **Why this works:** We never store state in memory. Everything is derived
    from the event log. `st.session_state` is just a cache for performance.
    """)
    
    if st.button("🔄 Trigger Rehydration Now"):
        with st.spinner("Rehydrating from events..."):
            st.session_state.dashboard_state = service.rehydrate()
        st.success("✅ Rehydration complete! State rebuilt from event store.")


def show_data_management():
    """Data management: export, import, backup"""
    st.header("💾 Data Management")
    
    service = st.session_state.service
    
    # Export section
    st.subheader("📤 Export Events")
    
    st.markdown("""
    Export events to file for backup, migration, or analysis.
    Supports JSON format (Parquet coming soon).
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        export_format = st.selectbox("Format", ["json"], help="Export file format")
    
    with col2:
        days_back = st.number_input("Days of history", 1, 365, 30)
    
    export_path = st.text_input(
        "Output path",
        f"exports/events_{datetime.utcnow().strftime('%Y%m%d')}.json"
    )
    
    if st.button("📤 Export"):
        with st.spinner("Exporting events..."):
            try:
                start_date = datetime.utcnow() - timedelta(days=days_back)
                count = service.export_events(
                    output_path=export_path,
                    format=export_format,
                    start_date=start_date,
                )
                
                st.success(f"✅ Exported {count} events to `{export_path}`")
            except Exception as e:
                st.error(f"❌ Export failed: {e}")
    
    # Import section
    st.markdown("---")
    st.subheader("📥 Import Events")
    
    st.markdown("""
    Import events from a backup file. Duplicates are skipped (idempotent).
    """)
    
    import_path = st.text_input("Import path", "exports/events.json")
    import_format = st.selectbox("Import format", ["json"])
    
    if st.button("📥 Import"):
        with st.spinner("Importing events..."):
            try:
                count = service.import_events(import_path, import_format)
                st.success(f"✅ Imported {count} new events (duplicates skipped)")
                
                # Rehydrate
                st.session_state.dashboard_state = service.rehydrate()
            except Exception as e:
                st.error(f"❌ Import failed: {e}")
    
    # Backup section
    st.markdown("---")
    st.subheader("💾 Database Backup")
    
    st.markdown("""
    Create a full backup of the SQLite database.
    Backups are crash-consistent and can be restored to any environment.
    """)
    
    backup_path = st.text_input(
        "Backup path",
        f"backups/events_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.db"
    )
    
    if st.button("💾 Create Backup"):
        with st.spinner("Creating backup..."):
            try:
                path = service.create_backup(backup_path)
                st.success(f"✅ Backup created: `{path}`")
            except Exception as e:
                st.error(f"❌ Backup failed: {e}")
    
    # Retention policy
    st.markdown("---")
    st.subheader("🗂️ Retention Policy")
    
    st.info(
        f"**Current policy:** Keep last {config.analytics.retention_days} days hot, "
        "archive older data.\n\n"
        "Archived data is moved to cold storage but remains queryable."
    )


def show_event_explorer():
    """Browse and search events"""
    st.header("📈 Event Explorer")
    
    service = st.session_state.service
    
    st.markdown("""
    Explore the raw event log. Events are the source of truth for all dashboard state.
    """)
    
    # Filters
    st.subheader("🔍 Filters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        event_kinds = st.multiselect(
            "Event Types",
            [k.value for k in EventKind],
            default=None
        )
    
    with col2:
        days_back = st.number_input("Days back", 1, 90, 7)
    
    with col3:
        limit = st.number_input("Max results", 10, 1000, 100)
    
    if st.button("🔍 Search"):
        from tools.production_dashboard.domain.events import EventFilter
        
        filters = EventFilter(
            kinds=[EventKind(k) for k in event_kinds] if event_kinds else None,
            start_time=datetime.utcnow() - timedelta(days=days_back),
            limit=limit,
            ascending=False
        )
        
        with st.spinner("Querying events..."):
            events = service.repository.query_events(filters)
        
        st.write(f"Found {len(events)} events")
        
        # Display events
        for i, event in enumerate(events, 1):
            with st.expander(f"{i}. {event.kind.value} - {event.timestamp.isoformat()[:19]}"):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Trace ID:** `{event.trace_id}`")
                    st.write(f"**Actor:** {event.actor}")
                    st.write(f"**Kind:** {event.kind.value}")
                
                with col2:
                    st.write(f"**Timestamp:** {event.timestamp.isoformat()}")
                    st.write(f"**Version:** {event.payload_version}")
                
                st.markdown("**Payload:**")
                st.json(event.payload)
                
                if event.tags:
                    st.markdown("**Tags:**")
                    st.json(event.tags)


if __name__ == "__main__":
    main()

