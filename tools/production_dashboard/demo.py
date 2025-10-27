#!/usr/bin/env python3
"""
Production Dashboard Demo Script
=================================

Demonstrates the key features of the event-sourced dashboard:
- Event logging
- Rehydration
- Metrics computation
- Export/import
- Health checks

Run this to populate the dashboard with sample data.
"""

import sys
import time
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from tools.production_dashboard import create_dashboard_service, get_config


def demo_event_logging():
    """Demonstrate logging events"""
    print("\n" + "="*60)
    print("📝 DEMO 1: Event Logging")
    print("="*60)
    
    service = create_dashboard_service()
    
    # Sample queries
    queries = [
        ("How should I deal with anger?", "Practice restraint and view challenges as opportunities for growth."),
        ("What is the meaning of life?", "To live in accordance with nature and reason."),
        ("How to handle difficult people?", "Focus on what you can control - your own reactions."),
        ("What is true happiness?", "Happiness comes from virtue and living according to reason."),
        ("How to overcome fear?", "Understand what is truly in your control and what is not."),
    ]
    
    models = ["claude", "gpt-4"]
    
    print(f"\n📤 Logging {len(queries)} query execution events...")
    
    for i, (query, response) in enumerate(queries, 1):
        model = random.choice(models)
        
        # Simulate realistic timings
        timings = {
            "retrieval": random.uniform(0.1, 0.3),
            "personality": random.uniform(0.02, 0.08),
            "routing": random.uniform(0.005, 0.02),
            "prompt": random.uniform(0.01, 0.05),
            "generation": random.uniform(1.5, 3.5),
        }
        timings["total"] = sum(timings.values())
        
        service.log_query_execution(
            query_text=query,
            response_text=response,
            model_used=model,
            timings=timings,
            context_passages=[
                {"id": f"passage_{j}", "text": f"Context {j}", "rank": j, "metadata": {}}
                for j in range(1, 6)
            ],
            personality_influence={
                "temperature_bias": 0.7,
                "tone": ["philosophical", "practical"],
            }
        )
        
        print(f"  ✅ Event {i}: {query[:50]}... ({model}, {timings['total']:.2f}s)")
        time.sleep(0.1)  # Small delay for realism
    
    # Log a failure
    print(f"\n⚠️ Logging 1 query failure event...")
    service.log_query_failure(
        query_text="This will fail",
        error=Exception("API rate limit exceeded"),
        model_attempted="gpt-4",
        elapsed_time_ms=500,
    )
    print(f"  ✅ Failure event logged")
    
    print(f"\n✅ Total events logged: {len(queries) + 1}")


def demo_rehydration():
    """Demonstrate state rehydration"""
    print("\n" + "="*60)
    print("🔄 DEMO 2: State Rehydration")
    print("="*60)
    
    service = create_dashboard_service()
    
    print(f"\n🔄 Rehydrating state from event store...")
    start_time = time.time()
    
    state = service.rehydrate()
    
    elapsed = time.time() - start_time
    
    print(f"✅ Rehydration complete in {elapsed:.3f}s")
    print(f"\n📊 Rehydrated State:")
    print(f"  • Query history: {len(state['query_history'])} items")
    print(f"  • Total queries: {state['total_queries']}")
    print(f"  • Successful: {state['successful_queries']}")
    print(f"  • Failed: {state['failed_queries']}")
    
    if state['total_queries'] > 0:
        success_rate = state['successful_queries'] / state['total_queries'] * 100
        print(f"  • Success rate: {success_rate:.1f}%")
    
    if state['model_usage']:
        print(f"  • Model usage: {dict(state['model_usage'])}")
    
    if state['latencies']:
        import numpy as np
        print(f"  • Avg latency: {np.mean(state['latencies']):.0f}ms")
        print(f"  • P95 latency: {np.percentile(state['latencies'], 95):.0f}ms")


def demo_metrics():
    """Demonstrate metrics computation"""
    print("\n" + "="*60)
    print("📊 DEMO 3: Metrics Computation")
    print("="*60)
    
    service = create_dashboard_service()
    
    print(f"\n📈 Computing metrics for last 7 days...")
    start_time = time.time()
    
    metrics = service.compute_metrics(
        start_time=datetime.utcnow() - timedelta(days=7)
    )
    
    elapsed = time.time() - start_time
    
    print(f"✅ Metrics computed in {elapsed:.3f}s")
    print(f"\n📊 Metrics:")
    print(f"  • Total queries: {metrics['total_queries']}")
    print(f"  • Success rate: {metrics['success_rate']:.1f}%")
    
    if metrics['mean_latency_ms']:
        print(f"  • Mean latency: {metrics['mean_latency_ms']:.0f}ms")
    
    if metrics['p50_latency_ms']:
        print(f"  • P50 latency: {metrics['p50_latency_ms']:.0f}ms")
    
    if metrics['p95_latency_ms']:
        print(f"  • P95 latency: {metrics['p95_latency_ms']:.0f}ms")
    
    if metrics['model_usage']:
        print(f"  • Model usage:")
        for model, count in metrics['model_usage'].items():
            print(f"    - {model}: {count} queries")


def demo_export():
    """Demonstrate data export"""
    print("\n" + "="*60)
    print("📤 DEMO 4: Data Export")
    print("="*60)
    
    service = create_dashboard_service()
    
    export_path = "data/production/exports/demo_export.json"
    
    print(f"\n📤 Exporting events to {export_path}...")
    start_time = time.time()
    
    count = service.export_events(
        output_path=export_path,
        format="json",
        start_date=datetime.utcnow() - timedelta(days=7)
    )
    
    elapsed = time.time() - start_time
    
    print(f"✅ Export complete in {elapsed:.3f}s")
    print(f"  • Events exported: {count}")
    print(f"  • Output file: {export_path}")
    
    # Check file size
    from pathlib import Path
    file_path = Path(export_path)
    if file_path.exists():
        size_kb = file_path.stat().st_size / 1024
        print(f"  • File size: {size_kb:.1f} KB")


def demo_health():
    """Demonstrate health checks"""
    print("\n" + "="*60)
    print("🔧 DEMO 5: Health Checks")
    print("="*60)
    
    service = create_dashboard_service()
    
    print(f"\n🏥 Running health checks...")
    
    health = service.get_health_status()
    
    print(f"\n📊 Health Status:")
    
    # Repository health
    repo = health["repository"]
    print(f"\n  🗄️ Event Repository:")
    print(f"    • Status: {'✅ Healthy' if repo['reachable'] else '❌ Unreachable'}")
    print(f"    • Event count: {repo.get('event_count', 0):,}")
    print(f"    • DB size: {repo.get('storage_size_bytes', 0) / 1024 / 1024:.2f} MB")
    
    if repo.get('wal_size_bytes'):
        print(f"    • WAL size: {repo['wal_size_bytes'] / 1024:.2f} KB")
    
    print(f"    • DB path: {repo.get('db_path', 'N/A')}")
    
    if repo.get('last_write'):
        print(f"    • Last write: {repo['last_write'][:19]}")
    
    # Analytics health
    if "analytics" in health:
        analytics = health["analytics"]
        print(f"\n  📈 Analytics Store:")
        
        if "error" in analytics:
            print(f"    • Status: ⚠️ {analytics['error']}")
        else:
            print(f"    • Status: ✅ Healthy")
            print(f"    • Active files: {analytics.get('active_files', 0)}")
            print(f"    • Active size: {analytics.get('active_size_mb', 0):.2f} MB")
            print(f"    • Archive size: {analytics.get('archive_size_mb', 0):.2f} MB")


def demo_backup():
    """Demonstrate backup creation"""
    print("\n" + "="*60)
    print("💾 DEMO 6: Backup Creation")
    print("="*60)
    
    service = create_dashboard_service()
    
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    backup_path = f"data/production/backups/demo_backup_{timestamp}.db"
    
    print(f"\n💾 Creating backup: {backup_path}...")
    start_time = time.time()
    
    result_path = service.create_backup(backup_path)
    
    elapsed = time.time() - start_time
    
    print(f"✅ Backup created in {elapsed:.3f}s")
    print(f"  • Backup path: {result_path}")
    
    # Check backup size
    from pathlib import Path
    backup_file = Path(result_path)
    if backup_file.exists():
        size_kb = backup_file.stat().st_size / 1024
        print(f"  • Backup size: {size_kb:.1f} KB")


def demo_restart_safety():
    """Demonstrate restart safety"""
    print("\n" + "="*60)
    print("🔄 DEMO 7: Restart Safety (Simulated)")
    print("="*60)
    
    print(f"\n📊 Step 1: Get current state...")
    service1 = create_dashboard_service()
    state1 = service1.rehydrate()
    
    print(f"  • Query count: {len(state1['query_history'])}")
    print(f"  • Total queries: {state1['total_queries']}")
    
    print(f"\n🔄 Step 2: Simulating process restart...")
    print(f"  (In real scenario: kill process, restart)")
    
    # Simulate restart by creating new service instance
    del service1
    time.sleep(0.5)
    
    print(f"\n📊 Step 3: Rehydrate after 'restart'...")
    service2 = create_dashboard_service()
    state2 = service2.rehydrate()
    
    print(f"  • Query count: {len(state2['query_history'])}")
    print(f"  • Total queries: {state2['total_queries']}")
    
    print(f"\n✅ Verification:")
    if state1['total_queries'] == state2['total_queries']:
        print(f"  ✅ State is identical! Restart safety verified.")
    else:
        print(f"  ❌ State mismatch! This shouldn't happen.")
    
    print(f"\n💡 This demonstrates stateless design:")
    print(f"  • Process can restart without data loss")
    print(f"  • State is derived from durable event log")
    print(f"  • st.session_state is just a cache")


def main():
    """Run all demos"""
    print("\n" + "="*60)
    print("🏛️ PRODUCTION DASHBOARD - DEMO SUITE")
    print("="*60)
    
    config = get_config()
    print(f"\n⚙️ Configuration:")
    print(f"  • DB Path: {config.database.db_path}")
    print(f"  • Analytics Path: {config.analytics.base_path}")
    print(f"  • Rehydration Window: {config.rehydration_window_days} days")
    
    demos = [
        ("Event Logging", demo_event_logging),
        ("Rehydration", demo_rehydration),
        ("Metrics", demo_metrics),
        ("Export", demo_export),
        ("Health Checks", demo_health),
        ("Backup", demo_backup),
        ("Restart Safety", demo_restart_safety),
    ]
    
    for i, (name, demo_func) in enumerate(demos, 1):
        try:
            demo_func()
        except Exception as e:
            print(f"\n❌ Demo {i} ({name}) failed: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print("✅ DEMO SUITE COMPLETE")
    print("="*60)
    
    print(f"\n📊 Next Steps:")
    print(f"  1. Run dashboard: streamlit run tools/production_dashboard/app.py")
    print(f"  2. View metrics in Overview page")
    print(f"  3. Test restart safety (Ctrl+C and restart)")
    print(f"  4. Explore event log in Event Explorer page")
    print(f"  5. Export data in Data Management page")
    
    print(f"\n📚 Documentation:")
    print(f"  • README: tools/production_dashboard/README.md")
    print(f"  • Quickstart: tools/production_dashboard/QUICKSTART.md")
    print(f"  • Architecture: tools/production_dashboard/ARCHITECTURE.md")
    
    print(f"\n🎉 Happy monitoring!")


if __name__ == "__main__":
    main()


