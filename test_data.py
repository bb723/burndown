#!/usr/bin/env python3
"""
Simple test script to verify the data layer functionality
"""

from datetime import datetime, timedelta
from data import (
    get_db_session, 
    upsert_property,
    upsert_project, 
    upsert_project_stage,
    upsert_capital, 
    add_cash_event,
    get_properties,
    get_projects,
    get_project_stages,
    get_capital_sources,
    compute_running_balance
)

def test_data_layer():
    """Test the data layer functionality"""
    print("🧪 Testing Burndown Data Layer...")
    
    # Test 1: Database connection
    print("\n1. Testing database connection...")
    session = get_db_session()
    if session:
        print("✅ Database connection successful")
        session.close()
    else:
        print("❌ Database connection failed")
        return
    
    # Test 2: Add a test property
    print("\n2. Testing property creation...")
    property_data = {
        'name': 'Test Property',
        'address': '123 Main St, Anytown, USA',
        'property_type': 'residential',
        'purchase_price': 250000.0,
        'notes': 'Test property for development'
    }
    
    if upsert_property(property_data):
        print("✅ Property created successfully")
    else:
        print("❌ Property creation failed")
    
    # Test 3: Add a test project
    print("\n3. Testing project creation...")
    properties = get_properties()
    if properties:
        property_id = properties[0].id
        project_data = {
            'name': 'Test Renovation Project',
            'property_id': property_id,
            'category': 'Renovation',
            'description': 'Kitchen and bathroom renovation',
            'projected_cost': 50000.0,
            'projected_outflow_date': datetime.now() + timedelta(days=30),
            'status': 'active'
        }
        
        if upsert_project(project_data):
            print("✅ Project created successfully")
        else:
            print("❌ Project creation failed")
    else:
        print("❌ No properties available for project creation")
    
    # Test 4: Add a test project stage
    print("\n4. Testing project stage creation...")
    projects = get_projects()
    if projects:
        project_id = projects[0].id
        stage_data = {
            'project_id': project_id,
            'name': 'Kitchen Renovation',
            'description': 'Kitchen cabinets and countertops',
            'projected_cost': 25000.0,
            'status': 'pending',
            'start_date': datetime.now() + timedelta(days=5),
            'end_date': datetime.now() + timedelta(days=20),
            'order_index': 1
        }
        
        if upsert_project_stage(stage_data):
            print("✅ Project stage created successfully")
        else:
            print("❌ Project stage creation failed")
    
    # Test 5: Add a test capital source
    print("\n5. Testing capital source creation...")
    source_data = {
        'source_name': 'Investment Fund A',
        'amount': 100000.0,
        'expected_date': datetime.now() + timedelta(days=15),
        'notes': 'Initial capital infusion'
    }
    
    if upsert_capital(source_data):
        print("✅ Capital source created successfully")
    else:
        print("❌ Capital source creation failed")
    
    # Test 6: Add test cash events
    print("\n6. Testing cash event creation...")
    
    # Get the created project, stage, and source
    projects = get_projects()
    stages = get_project_stages()
    sources = get_capital_sources()
    
    if projects and sources:
        project_id = projects[0].id
        source_id = sources[0].id
        
        # Add an inflow event
        inflow_event = {
            'event_date': datetime.now() - timedelta(days=5),
            'description': 'Initial capital infusion',
            'type': 'inflow',
            'amount': 100000.0,
            'related_id': source_id,
            'related_type': 'source'
        }
        
        if add_cash_event(inflow_event):
            print("✅ Inflow event created successfully")
        else:
            print("❌ Inflow event creation failed")
        
        # Add an outflow event for project
        outflow_event = {
            'event_date': datetime.now() - timedelta(days=2),
            'description': 'Contractor payment',
            'type': 'outflow',
            'amount': -25000.0,
            'related_id': project_id,
            'related_type': 'project'
        }
        
        if add_cash_event(outflow_event):
            print("✅ Project outflow event created successfully")
        else:
            print("❌ Project outflow event creation failed")
        
        # Add an outflow event for stage
        if stages:
            stage_id = stages[0].id
            stage_outflow_event = {
                'event_date': datetime.now() - timedelta(days=1),
                'description': 'Kitchen materials payment',
                'type': 'outflow',
                'amount': -15000.0,
                'related_id': stage_id,
                'related_type': 'stage'
            }
            
            if add_cash_event(stage_outflow_event):
                print("✅ Stage outflow event created successfully")
            else:
                print("❌ Stage outflow event creation failed")
    
    # Test 7: Test running balance computation
    print("\n7. Testing running balance computation...")
    df = compute_running_balance(initial_budget=250_000)
    
    if not df.empty:
        print("✅ Running balance computed successfully")
        print(f"   Final balance: ${df['balance'].iloc[-1]:,.2f}")
        print(f"   Number of events: {len(df)}")
    else:
        print("❌ Running balance computation failed")
    
    print("\n🎉 Data layer test completed!")

if __name__ == "__main__":
    test_data_layer() 