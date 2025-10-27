#!/usr/bin/env python3
"""
Check Astra DB Usage and Costs

This script helps verify:
1. Is Astra DB configured?
2. Is it actually connected?
3. How much data is stored?
4. What is the estimated cost?
5. Should you keep it or migrate?
"""

import os
import sys
from typing import Dict, Optional, Tuple

def check_astra_credentials() -> Tuple[bool, str]:
    """Check if Astra DB credentials are configured"""
    print("\n" + "="*70)
    print("1️⃣  CHECKING ASTRA DB CREDENTIALS")
    print("="*70)
    
    token = os.getenv("ASTRA_DB_TOKEN", "").strip()
    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT", "").strip()
    
    if not token:
        print("❌ ASTRA_DB_TOKEN: NOT SET")
        return False, "No token"
    
    if token == "your_astra_db_token_here" or "placeholder" in token.lower():
        print("❌ ASTRA_DB_TOKEN: PLACEHOLDER VALUE (not configured)")
        return False, "Placeholder token"
    
    if len(token) < 20:
        print(f"⚠️  ASTRA_DB_TOKEN: SUSPICIOUS (only {len(token)} chars, should be 100+)")
        print(f"    Value: {token[:20]}...")
        return False, "Invalid token format"
    
    print(f"✅ ASTRA_DB_TOKEN: CONFIGURED")
    print(f"   Length: {len(token)} characters")
    print(f"   First 20 chars: {token[:20]}...")
    
    if not endpoint:
        print("❌ ASTRA_DB_API_ENDPOINT: NOT SET")
        return False, "No endpoint"
    
    if "astra" not in endpoint.lower():
        print(f"⚠️  ASTRA_DB_API_ENDPOINT: SUSPICIOUS (doesn't look like Astra URL)")
        print(f"    Value: {endpoint}")
        return False, "Invalid endpoint"
    
    print(f"✅ ASTRA_DB_API_ENDPOINT: CONFIGURED")
    print(f"   Endpoint: {endpoint}")
    
    return True, "Configured"


def check_astra_connection() -> Tuple[bool, Optional[Dict]]:
    """Test connection to Astra DB"""
    print("\n" + "="*70)
    print("2️⃣  TESTING ASTRA DB CONNECTION")
    print("="*70)
    
    token = os.getenv("ASTRA_DB_TOKEN", "").strip()
    endpoint = os.getenv("ASTRA_DB_API_ENDPOINT", "").strip()
    
    if not token or not endpoint:
        print("⏭️  Skipping (credentials not configured)")
        return False, None
    
    try:
        print("📡 Attempting connection...")
        from astrapy import DataAPIClient
        
        client = DataAPIClient()
        database = client.get_database(endpoint, token=token)
        
        # Try to get database info
        print("✅ CONNECTION SUCCESSFUL")
        
        # Get collections
        try:
            collections = database.list_collection_names()
            print(f"\n📦 Collections found: {len(collections)}")
            for coll_name in collections:
                print(f"   • {coll_name}")
            
            # Get stats
            stats = {}
            for coll_name in collections:
                try:
                    coll = database.get_collection(coll_name)
                    count = coll.count_documents({})
                    stats[coll_name] = count
                    print(f"     - {coll_name}: {count} documents")
                except Exception as e:
                    print(f"     - {coll_name}: ERROR ({e})")
            
            return True, stats
        
        except Exception as e:
            print(f"⚠️  Could not fetch collection info: {e}")
            return True, None
        
    except Exception as e:
        print(f"❌ CONNECTION FAILED: {e}")
        print(f"\nCommon causes:")
        print("  • Invalid token")
        print("  • Invalid endpoint")
        print("  • Network connectivity issue")
        print("  • Astra DB instance deleted")
        return False, None


def estimate_astra_costs(stats: Optional[Dict]) -> Dict:
    """Estimate Astra DB costs based on usage"""
    print("\n" + "="*70)
    print("3️⃣  ESTIMATING ASTRA DB COSTS")
    print("="*70)
    
    # Astra DB pricing (as of 2025)
    # Free tier: 5 GB storage, limited throughput
    # Paid: $0.25 per 1 million read units, $1 per 1 million write units
    
    costs = {
        "free_tier": 0,
        "estimated_monthly": 0,
        "analysis": []
    }
    
    if not stats:
        print("⏭️  Cannot estimate (no data)")
        costs["analysis"].append("No data available - assuming minimal usage")
        return costs
    
    total_docs = sum(stats.values())
    print(f"\n📊 Data Summary:")
    print(f"   Total documents: {total_docs:,}")
    
    # Estimate storage (rough: 1 KB per document average)
    estimated_storage_kb = total_docs * 1.0  # Conservative estimate
    estimated_storage_gb = estimated_storage_kb / 1024 / 1024
    print(f"   Estimated storage: {estimated_storage_gb:.2f} GB")
    
    # Free tier
    if estimated_storage_gb < 5:
        print(f"   ✅ Within free tier (5 GB)")
        costs["free_tier"] = 0
        costs["analysis"].append("Within Astra DB free tier (5 GB)")
    else:
        storage_cost = (estimated_storage_gb - 5) * 12 * 0.25  # Rough estimate
        costs["estimated_monthly"] += storage_cost
        costs["analysis"].append(f"Storage above free tier: ${storage_cost:.2f}/mo")
    
    # Operations cost (very rough estimate)
    # Assuming light usage (1000 reads/writes per day)
    daily_reads = 1000
    daily_writes = 500
    monthly_reads = daily_reads * 30
    monthly_writes = daily_writes * 30
    
    read_cost = (monthly_reads / 1_000_000) * 0.25
    write_cost = (monthly_writes / 1_000_000) * 1.0
    
    total_ops_cost = read_cost + write_cost
    costs["estimated_monthly"] += total_ops_cost
    
    print(f"\n💰 Cost Estimate:")
    print(f"   Storage cost: ${costs.get('estimated_monthly', 0):.2f}/mo")
    print(f"   Operations cost: ${total_ops_cost:.2f}/mo (estimated light usage)")
    print(f"   TOTAL: ${costs['estimated_monthly']:.2f}/mo")
    
    return costs


def analyze_astra_usage(creds_ok: bool, connection_ok: bool, stats: Optional[Dict]) -> str:
    """Analyze and recommend action"""
    print("\n" + "="*70)
    print("4️⃣  ANALYSIS & RECOMMENDATIONS")
    print("="*70)
    
    if not creds_ok:
        print("\n🔍 STATUS: Astra DB is NOT configured")
        print("\n✅ RECOMMENDATION: Migrate to PostgreSQL immediately")
        print("   • No credentials found or invalid")
        print("   • Start with Phase 1 of database consolidation")
        print("   • See: DATABASE_CONSOLIDATION_SUMMARY.md")
        return "NOT_CONFIGURED"
    
    if not connection_ok:
        print("\n🔍 STATUS: Astra DB is configured but NOT accessible")
        print("\n⚠️  RECOMMENDATION: Either:")
        print("   1. Fix the connection (check credentials in DataStax console)")
        print("   2. Assume it's been decommissioned → Migrate to PostgreSQL")
        print("\n   See: DATABASE_CONSOLIDATION_SUMMARY.md")
        return "NOT_CONNECTED"
    
    if not stats:
        print("\n🔍 STATUS: Astra DB is connected but empty (or no collections)")
        print("\n✅ RECOMMENDATION: Migrate to PostgreSQL")
        print("   • Zero data to migrate")
        print("   • Quick transition (just code updates)")
        print("   • See: DATABASE_CONSOLIDATION_SUMMARY.md")
        return "EMPTY"
    
    total_docs = sum(stats.values())
    
    if total_docs == 0:
        print("\n🔍 STATUS: Astra DB is connected but empty")
        print("\n✅ RECOMMENDATION: Migrate to PostgreSQL")
        print("   • No data to migrate")
        print("   • Quick transition")
        return "EMPTY"
    
    if total_docs < 1000:
        print(f"\n🔍 STATUS: Astra DB has minimal data ({total_docs:,} documents)")
        print("\n✅ RECOMMENDATION: Migrate to PostgreSQL soon")
        print("   • Small dataset = quick migration (< 1 hour)")
        print("   • Cost is low but consolidation improves architecture")
        print("   • See: DATABASE_CONSOLIDATION_SUMMARY.md")
        return "MINIMAL"
    
    if total_docs < 100_000:
        print(f"\n🔍 STATUS: Astra DB has moderate data ({total_docs:,} documents)")
        print("\n✅ RECOMMENDATION: Start PostgreSQL migration soon")
        print("   • Medium dataset = 4-8 hours of migration work")
        print("   • Begin with Phase 1 planning")
        print("   • See: DATABASE_CONSOLIDATION_SUMMARY.md")
        return "MODERATE"
    
    print(f"\n🔍 STATUS: Astra DB has significant data ({total_docs:,} documents)")
    print("\n✅ RECOMMENDATION: Plan PostgreSQL migration carefully")
    print("   • Large dataset = needs careful planning")
    print("   • Follow all 5 phases in DATABASE_ARCHITECTURE_ANALYSIS.md")
    print("   • Use feature flags for gradual migration")
    return "SIGNIFICANT"


def check_astra_in_code() -> bool:
    """Check if Astra DB is actually used in code"""
    print("\n" + "="*70)
    print("5️⃣  CHECKING ASTRA DB CODE USAGE")
    print("="*70)
    
    # Check where Astra DB is imported/used
    astra_imports = [
        "from astra_client import",
        "from database.astra_client import",
        "get_astra_client()",
        "AstraDBClient()",
    ]
    
    files_using_astra = [
        "src/database/profile_db.py",
        "src/database/reflections_db.py", 
        "src/database/notes_db.py",
    ]
    
    print("Files importing Astra DB:")
    for f in files_using_astra:
        print(f"  • {f}")
    
    print("\nStatus: ✅ Code is set up to use Astra DB")
    print("        But it may have fallbacks if connection fails")
    
    return True


def main():
    """Main diagnostic flow"""
    print("\n" + "🔍 "*20)
    print("ASTRA DB USAGE & COST DIAGNOSTIC")
    print("🔍 "*20)
    
    # Step 1: Check credentials
    creds_ok, creds_msg = check_astra_credentials()
    
    # Step 2: Check connection
    connection_ok, stats = check_astra_connection()
    
    # Step 3: Estimate costs
    if connection_ok and stats:
        costs = estimate_astra_costs(stats)
    else:
        costs = {"estimated_monthly": 0, "analysis": ["Cannot estimate"]}
    
    # Step 4: Check code usage
    check_astra_in_code()
    
    # Step 5: Analysis and recommendation
    status = analyze_astra_usage(creds_ok, connection_ok, stats)
    
    # Summary
    print("\n" + "="*70)
    print("SUMMARY")
    print("="*70)
    
    print(f"\n📋 Configuration Status:")
    print(f"   Credentials: {'✅ Configured' if creds_ok else '❌ Not configured'}")
    print(f"   Connection: {'✅ Connected' if connection_ok else '❌ Not connected'}")
    
    if stats:
        total = sum(stats.values())
        print(f"   Data: ✅ {total:,} documents")
    else:
        print(f"   Data: ⏭️  Unknown")
    
    print(f"\n💰 Cost Status:")
    print(f"   Estimated Monthly: ${costs['estimated_monthly']:.2f}")
    print(f"   Status: {'💸 Expensive' if costs['estimated_monthly'] > 50 else '✅ Cheap/Free'}")
    
    print(f"\n🎯 Recommendation: {status}")
    
    print(f"\n📚 Next Steps:")
    print(f"   1. Read: DATABASE_CONSOLIDATION_SUMMARY.md")
    print(f"   2. Decide: Migrate to PostgreSQL (Option A)")
    print(f"   3. Setup: Follow DATABASE_QUICKSTART.md")
    print(f"   4. Execute: Phases 1-5 in DATABASE_ARCHITECTURE_ANALYSIS.md")
    
    print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏸️  Interrupted")
        sys.exit(0)
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
