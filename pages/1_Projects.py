import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from data import get_projects, get_properties, get_project_stages, get_capital_sources, upsert_project, upsert_project_stage, delete_project, delete_project_stage, add_cash_event
from typing import TypedDict, Literal

st.set_page_config(page_title="Projects - Burndown", page_icon="🏗️", layout="wide")

# Custom CSS for wider tables and better spacing
st.markdown("""
<style>
    .stButton > button {
        width: 100%;
    }
    .stDataFrame {
        width: 100%;
    }
    .stMarkdown {
        width: 100%;
    }
    .add-new-btn {
        position: relative;
        float: right;
        margin-top: 10px;
        margin-bottom: 20px;
    }
    .add-new-btn button {
        background-color: #ff4b4b !important;
        color: white !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 8px 16px !important;
        font-size: 14px !important;
        font-weight: 500 !important;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1) !important;
        transition: all 0.3s ease !important;
    }
    .add-new-btn button:hover {
        background-color: #ff3333 !important;
        box-shadow: 0 4px 8px rgba(0,0,0,0.2) !important;
        transform: translateY(-1px) !important;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("🏗️ Projects Management")
    
    # Initialize session state for form
    if 'project_form_key' not in st.session_state:
        st.session_state.project_form_key = 0
    if 'show_new_project_form' not in st.session_state:
        st.session_state.show_new_project_form = False
    
    # Main content area
    projects = get_projects()
    
    if not projects:
        st.info("No projects found. Add your first project using the button below.")
        # Show add project button even when no projects exist
        if st.button("➕ Add New Project", type="primary"):
            st.session_state.show_new_project_form = True
        return
    
    # Display projects in a table with inline actions
    st.header("Current Projects")
    
    # Initialize session state for inline editing
    if 'editing_project_id' not in st.session_state:
        st.session_state.editing_project_id = None
    if 'editing_field' not in st.session_state:
        st.session_state.editing_field = None
    if 'delete_project_id' not in st.session_state:
        st.session_state.delete_project_id = None
    
    # Create interactive table with action buttons
    # Table header
    with st.container():
        col1, col2, col3, col4, col5, col6, col7, col8, col9 = st.columns([3, 2, 2, 2, 2, 2, 2, 1, 1])
        
        with col1:
            st.markdown("**Project Name**")
        with col2:
            st.markdown("**Property**")
        with col3:
            st.markdown("**Category**")
        with col4:
            st.markdown("**Budget**")
        with col5:
            st.markdown("**Spent to Date**")
        with col6:
            st.markdown("**Status**")
        with col7:
            st.markdown("**Edit**")
        with col8:
            st.markdown("**Delete**")
    
    st.divider()
    
    # Table rows
    for i, project in enumerate(projects):
        with st.container():
            col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([3, 2, 2, 2, 2, 2, 1, 1])
            
            with col1:
                # Inline editing for project name
                if st.session_state.editing_project_id == project.id and st.session_state.editing_field == 'name':
                    new_name = st.text_input("Project Name", value=project.name, key=f"edit_name_{project.id}")
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.button("✓", key=f"save_name_{project.id}", help="Save"):
                            if new_name and new_name != project.name:
                                update_data = {'id': project.id, 'name': new_name}
                                if upsert_project(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_project_id = None
                                    st.session_state.editing_field = None
                                    st.rerun()
                            else:
                                st.session_state.editing_project_id = None
                                st.session_state.editing_field = None
                                st.rerun()
                    with col_cancel:
                        if st.button("✗", key=f"cancel_name_{project.id}", help="Cancel"):
                            st.session_state.editing_project_id = None
                            st.session_state.editing_field = None
                            st.rerun()
                else:
                    if st.button(f"**{project.name}**", key=f"click_name_{project.id}", help="Click to edit"):
                        st.session_state.editing_project_id = project.id
                        st.session_state.editing_field = 'name'
                        st.rerun()
            
            with col2:
                st.markdown(project.property.name if project.property else 'N/A')
            
            with col3:
                # Inline editing for category
                if st.session_state.editing_project_id == project.id and st.session_state.editing_field == 'category':
                    new_category = st.text_input("Category", value=project.category or "", key=f"edit_category_{project.id}")
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.button("✓", key=f"save_category_{project.id}", help="Save"):
                            update_data = {'id': project.id, 'category': new_category}
                            if upsert_project(update_data):
                                st.success("Updated!")
                                st.session_state.editing_project_id = None
                                st.session_state.editing_field = None
                                st.rerun()
                    with col_cancel:
                        if st.button("✗", key=f"cancel_category_{project.id}", help="Cancel"):
                            st.session_state.editing_project_id = None
                            st.session_state.editing_field = None
                            st.rerun()
                else:
                    if st.button(f"**{project.category or 'N/A'}**", key=f"click_category_{project.id}", help="Click to edit"):
                        st.session_state.editing_project_id = project.id
                        st.session_state.editing_field = 'category'
                        st.rerun()
            
            with col4:
                # Inline editing for budget
                if st.session_state.editing_project_id == project.id and st.session_state.editing_field == 'budget':
                    new_budget = st.number_input("Budget", value=float(project.budget), key=f"edit_budget_{project.id}")
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.button("✓", key=f"save_budget_{project.id}", help="Save"):
                            update_data = {'id': project.id, 'budget': new_budget}
                            if upsert_project(update_data):
                                st.success("Updated!")
                                st.session_state.editing_project_id = None
                                st.session_state.editing_field = None
                                st.rerun()
                    with col_cancel:
                        if st.button("✗", key=f"cancel_budget_{project.id}", help="Cancel"):
                            st.session_state.editing_project_id = None
                            st.session_state.editing_field = None
                            st.rerun()
                else:
                    if st.button(f"**${project.budget:,.2f}**", key=f"click_budget_{project.id}", help="Click to edit"):
                        st.session_state.editing_project_id = project.id
                        st.session_state.editing_field = 'budget'
                        st.rerun()
            
            with col5:
                st.markdown(f"${project.spent_to_date:,.2f}")
            
            with col6:
                # Inline editing for status
                if st.session_state.editing_project_id == project.id and st.session_state.editing_field == 'status':
                    new_status = st.selectbox("Status", ["active", "completed", "on-hold"], 
                                           index=["active", "completed", "on-hold"].index(project.status or "active"), 
                                           key=f"edit_status_{project.id}")
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.button("✓", key=f"save_status_{project.id}", help="Save"):
                            update_data = {'id': project.id, 'status': new_status}
                            if upsert_project(update_data):
                                st.success("Updated!")
                                st.session_state.editing_project_id = None
                                st.session_state.editing_field = None
                                st.rerun()
                    with col_cancel:
                        if st.button("✗", key=f"cancel_status_{project.id}", help="Cancel"):
                            st.session_state.editing_project_id = None
                            st.session_state.editing_field = None
                            st.rerun()
                else:
                    if st.button(f"**{project.status or 'active'}**", key=f"click_status_{project.id}", help="Click to edit"):
                        st.session_state.editing_project_id = project.id
                        st.session_state.editing_field = 'status'
                        st.rerun()
            
            with col7:
                if st.button("🗑️", key=f"delete_btn_{project.id}", help="Delete project", type="secondary", use_container_width=True):
                    st.session_state.delete_project_id = project.id
            
            st.divider()
    
    # Add New Project Button
    st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
    if st.button("➕ Add New", key="add_project_btn"):
        st.session_state.show_new_project_form = True
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Add New Project Modal
    if st.session_state.show_new_project_form:
        # Get available properties
        properties = get_properties()
        if not properties:
            st.error("No properties available. Please add a property first.")
            st.button("❌ Cancel", on_click=lambda: setattr(st.session_state, 'show_new_project_form', False))
            return
        
        st.markdown("""
        <style>
        .add-cascade {
            background: linear-gradient(135deg, #56ab2f 0%, #a8e6cf 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            margin: 20px 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.3);
            animation: slideDown 0.3s ease-out;
        }
        .add-cascade h3 {
            color: white;
            margin-bottom: 15px;
            font-size: 1.5em;
        }
        .add-cascade .stSelectbox, .add-cascade .stTextInput, .add-cascade .stTextArea, .add-cascade .stNumberInput {
            background-color: rgba(255,255,255,0.9);
            border-radius: 8px;
            padding: 5px;
        }
        </style>
        """, unsafe_allow_html=True)
        
        with st.container():
            st.markdown('''
            <div class="add-cascade">
                <h3>➕ Add New Project</h3>
                <p>Create a new project for your portfolio</p>
            </div>
            ''', unsafe_allow_html=True)
            
            with st.form("new_project_form"):
                property_options = [f"{p.id}: {p.name} - {p.address or 'No Address'}" for p in properties]
                selected_property_str = st.selectbox("Property", property_options, key="new_property")
                
                name = st.text_input("Project Name", key="new_name")
                category = st.text_input("Category", key="new_category")
                description = st.text_area("Description", key="new_description")
                budget = st.number_input("Project Budget ($)", min_value=0.0, value=0.0, step=100.0, key="new_budget")
                status = st.selectbox("Status", ["active", "completed", "on-hold"], key="new_status")
                
                col_submit, col_cancel = st.columns(2)
                with col_submit:
                    if st.form_submit_button("➕ Add Project"):
                        if name and selected_property_str:
                            property_id = int(selected_property_str.split(':')[0])
                            
                            project_data = {
                                'name': name,
                                'property_id': property_id,
                                'category': category,
                                'description': description,
                                'budget': budget,
                                'status': status
                            }
                            
                            if upsert_project(project_data):
                                st.success("Project added successfully!")
                                st.session_state.show_new_project_form = False
                                st.session_state.project_form_key += 1
                                st.rerun()
                            else:
                                st.error("Failed to add project")
                        else:
                            st.error("Please fill in the project name and select a property.")
                
                with col_cancel:
                    if st.form_submit_button("❌ Cancel"):
                        st.session_state.show_new_project_form = False
                        st.rerun()
    

    
    # Delete Project Modal
    if st.session_state.delete_project_id is not None:
        project_to_delete = next((p for p in projects if p.id == st.session_state.delete_project_id), None)
        
        if project_to_delete:
            st.markdown("""
            <style>
            .delete-cascade {
                background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
                color: white;
                padding: 25px;
                border-radius: 15px;
                margin: 20px 0;
                box-shadow: 0 10px 30px rgba(0,0,0,0.3);
                animation: slideDown 0.3s ease-out;
            }
            .delete-cascade h3 {
                color: white;
                margin-bottom: 15px;
                font-size: 1.5em;
            }
            </style>
            """, unsafe_allow_html=True)
            
            with st.container():
                st.markdown(f'''
                <div class="delete-cascade">
                    <h3>🗑️ Delete Project</h3>
                    <p><strong>Deleting:</strong> {project_to_delete.name}</p>
                </div>
                ''', unsafe_allow_html=True)
                
                st.warning(f"Are you sure you want to delete '{project_to_delete.name}'? This action cannot be undone.")
                
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("🗑️ Confirm Delete", type="primary"):
                        if delete_project(project_to_delete.id):
                            st.success("Project deleted successfully!")
                            st.session_state.delete_project_id = None
                            st.rerun()
                        else:
                            st.error("Failed to delete project")
                
                with col_cancel:
                    if st.button("❌ Cancel"):
                        st.session_state.delete_project_id = None
                        st.rerun()
    
    # Display all project stages in a comprehensive table
    st.header("All Project Stages")
    
    # Initialize session state for stage inline editing
    if 'editing_stage_id' not in st.session_state:
        st.session_state.editing_stage_id = None
    if 'editing_stage_field' not in st.session_state:
        st.session_state.editing_stage_field = None
    if 'delete_stage_id' not in st.session_state:
        st.session_state.delete_stage_id = None
    if 'show_new_stage_form' not in st.session_state:
        st.session_state.show_new_stage_form = False
    
    # Get all stages with project and property information
    all_stages = get_project_stages()
    
    if all_stages:
        # Table header
        with st.container():
            col1, col2, col3, col4, col5, col6, col7, col8, col9, col10, col11, col12 = st.columns([2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1])
            
            with col1:
                st.markdown("**Stage Name**")
            with col2:
                st.markdown("**Project**")
            with col3:
                st.markdown("**Property**")
            with col4:
                st.markdown("**Description**")
            with col5:
                st.markdown("**Projected Cost**")
            with col6:
                st.markdown("**Spent to Date**")
            with col7:
                st.markdown("**Status**")
            with col8:
                st.markdown("**Start Date**")
            with col9:
                st.markdown("**End Date**")
            with col10:
                st.markdown("**Capital Source**")
            with col11:
                st.markdown("**Delete**")
        
        st.divider()
        
        # Table rows
        for stage in all_stages:
            with st.container():
                col1, col2, col3, col4, col5, col6, col7, col8, col9, col10, col11, col12 = st.columns([2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1])
                
                with col1:
                    # Inline editing for stage name
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'name':
                        new_name = st.text_input("Stage Name", value=stage.name, key=f"edit_stage_name_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_name_{stage.id}", help="Save"):
                                if new_name and new_name != stage.name:
                                    update_data = {'id': stage.id, 'name': new_name}
                                    if upsert_project_stage(update_data):
                                        st.success("Updated!")
                                        st.session_state.editing_stage_id = None
                                        st.session_state.editing_stage_field = None
                                        st.rerun()
                                else:
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_name_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        if st.button(f"**{stage.name}**", key=f"click_stage_name_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'name'
                            st.rerun()
                
                with col2:
                    st.markdown(stage.project.name if stage.project else 'N/A')
                with col3:
                    st.markdown(stage.project.property.name if stage.project and stage.project.property else 'N/A')
                with col4:
                    st.markdown(stage.description or 'N/A')
                with col5:
                    # Inline editing for projected cost
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'projected_cost':
                        new_cost = st.number_input("Projected Cost", value=float(stage.projected_cost), key=f"edit_stage_cost_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_cost_{stage.id}", help="Save"):
                                update_data = {'id': stage.id, 'projected_cost': new_cost}
                                if upsert_project_stage(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_cost_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        if st.button(f"**${stage.projected_cost:,.2f}**", key=f"click_stage_cost_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'projected_cost'
                            st.rerun()
                
                with col6:
                    st.markdown(f"${stage.spent_to_date:,.2f}")
                with col7:
                    # Inline editing for status
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'status':
                        new_status = st.selectbox("Status", ["pending", "in-progress", "completed"], 
                                               index=["pending", "in-progress", "completed"].index(stage.status), 
                                               key=f"edit_stage_status_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_status_{stage.id}", help="Save"):
                                update_data = {'id': stage.id, 'status': new_status}
                                if upsert_project_stage(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_status_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        if st.button(f"**{stage.status}**", key=f"click_stage_status_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'status'
                            st.rerun()
                
                with col8:
                    # Inline editing for start date
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'start_date':
                        new_start_date = st.date_input("Start Date", value=stage.start_date.date() if stage.start_date else None, key=f"edit_stage_start_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_start_{stage.id}", help="Save"):
                                update_data = {'id': stage.id, 'start_date': datetime.combine(new_start_date, datetime.min.time()) if new_start_date else None}
                                if upsert_project_stage(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_start_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        start_date_str = stage.start_date.strftime('%m/%d/%Y') if stage.start_date else 'N/A'
                        if st.button(f"**{start_date_str}**", key=f"click_stage_start_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'start_date'
                            st.rerun()
                
                with col9:
                    # Inline editing for end date
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'end_date':
                        new_end_date = st.date_input("End Date", value=stage.end_date.date() if stage.end_date else None, key=f"edit_stage_end_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_end_{stage.id}", help="Save"):
                                update_data = {'id': stage.id, 'end_date': datetime.combine(new_end_date, datetime.min.time()) if new_end_date else None}
                                if upsert_project_stage(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_end_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        end_date_str = stage.end_date.strftime('%m/%d/%Y') if stage.end_date else 'N/A'
                        if st.button(f"**{end_date_str}**", key=f"click_stage_end_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'end_date'
                            st.rerun()
                
                with col10:
                    # Inline editing for capital source
                    if st.session_state.editing_stage_id == stage.id and st.session_state.editing_stage_field == 'capital_source':
                        capital_sources = get_capital_sources()
                        capital_source_options = ["None"] + [f"{cs.id}: {cs.source_name} - ${cs.amount:,.2f}" for cs in capital_sources]
                        
                        # Find current capital source index
                        current_capital_source = f"{stage.capital_source.id}: {stage.capital_source.source_name} - ${stage.capital_source.amount:,.2f}" if stage.capital_source else "None"
                        capital_source_index = capital_source_options.index(current_capital_source) if current_capital_source in capital_source_options else 0
                        
                        new_capital_source = st.selectbox("Capital Source", capital_source_options, index=capital_source_index, key=f"edit_stage_capital_{stage.id}")
                        col_save, col_cancel = st.columns(2)
                        with col_save:
                            if st.button("✓", key=f"save_stage_capital_{stage.id}", help="Save"):
                                capital_source_id = None
                                if new_capital_source != "None":
                                    capital_source_id = int(new_capital_source.split(':')[0])
                                
                                update_data = {'id': stage.id, 'capital_source_id': capital_source_id}
                                if upsert_project_stage(update_data):
                                    st.success("Updated!")
                                    st.session_state.editing_stage_id = None
                                    st.session_state.editing_stage_field = None
                                    st.rerun()
                        with col_cancel:
                            if st.button("✗", key=f"cancel_stage_capital_{stage.id}", help="Cancel"):
                                st.session_state.editing_stage_id = None
                                st.session_state.editing_stage_field = None
                                st.rerun()
                    else:
                        capital_source_name = stage.capital_source.source_name if stage.capital_source else 'N/A'
                        if st.button(f"**{capital_source_name}**", key=f"click_stage_capital_{stage.id}", help="Click to edit"):
                            st.session_state.editing_stage_id = stage.id
                            st.session_state.editing_stage_field = 'capital_source'
                            st.rerun()
                
                with col11:
                    if st.button("🗑️", key=f"delete_stage_btn_{stage.id}", help="Delete stage", type="secondary", use_container_width=True):
                        st.session_state.delete_stage_id = stage.id
                
                st.divider()
        
        # Add New Stage Button
        st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
        if st.button("➕ Add New", key="add_stage_btn"):
            st.session_state.show_new_stage_form = True
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Download CSV Button
        st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
        if st.button("📊 Download CSV", key="download_stages_csv"):
            # Create DataFrame from stages data
            stages_data = []
            for stage in all_stages:
                stages_data.append({
                    'Stage Name': stage.name,
                    'Project': stage.project.name if stage.project else 'N/A',
                    'Property': stage.project.property.name if stage.project and stage.project.property else 'N/A',
                    'Description': stage.description or 'N/A',
                    'Projected Cost': f"${stage.projected_cost:,.2f}",
                    'Spent to Date': f"${stage.spent_to_date:,.2f}",
                    'Status': stage.status,
                    'Start Date': stage.start_date.strftime('%m/%d/%Y') if stage.start_date else 'N/A',
                    'End Date': stage.end_date.strftime('%m/%d/%Y') if stage.end_date else 'N/A',
                    'Capital Source': stage.capital_source.source_name if stage.capital_source else 'N/A'
                })
            
            if stages_data:
                df = pd.DataFrame(stages_data)
                csv = df.to_csv(index=False)
                st.download_button(
                    label="📥 Download Project Stages CSV",
                    data=csv,
                    file_name=f"project_stages_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    key="download_stages_csv_button"
                )
            else:
                st.warning("No stages data to download.")
        st.markdown('</div>', unsafe_allow_html=True)
        

        
        # Delete Stage Modal
        if st.session_state.delete_stage_id is not None:
            stage_to_delete = next((s for s in all_stages if s.id == st.session_state.delete_stage_id), None)
            
            if stage_to_delete:
                st.markdown("---")
                st.markdown("### 🗑️ Delete Stage")
                st.markdown(f"**Deleting:** {stage_to_delete.name}")
                
                with st.container():
                    st.markdown("""
                    <style>
                    .delete-stage-modal {
                        background-color: #fff5f5;
                        padding: 20px;
                        border-radius: 10px;
                        border: 2px solid #dc3545;
                        margin: 10px 0;
                    }
                    </style>
                    """, unsafe_allow_html=True)
                    
                    with st.container():
                        st.markdown('<div class="delete-stage-modal">', unsafe_allow_html=True)
                        
                        st.warning(f"Are you sure you want to delete '{stage_to_delete.name}'? This action cannot be undone.")
                        
                        col_confirm, col_cancel = st.columns(2)
                        with col_confirm:
                            if st.button("🗑️ Confirm Delete", type="primary", key="confirm_delete_stage"):
                                if delete_project_stage(stage_to_delete.id):
                                    st.success("Stage deleted successfully!")
                                    st.session_state.delete_stage_id = None
                                    st.rerun()
                                else:
                                    st.error("Failed to delete stage")
                        
                        with col_cancel:
                            if st.button("❌ Cancel", key="cancel_delete_stage"):
                                st.session_state.delete_stage_id = None
                                st.rerun()
                        
                        st.markdown('</div>', unsafe_allow_html=True)
        
        # Add New Stage Modal
        if st.session_state.show_new_stage_form:
            st.markdown("---")
            st.markdown("### ➕ Add New Stage")
            
            if projects:
                with st.container():
                    st.markdown("""
                    <style>
                    .add-stage-modal {
                        background-color: #f8f9fa;
                        padding: 20px;
                        border-radius: 10px;
                        border: 2px solid #28a745;
                        margin: 10px 0;
                    }
                    </style>
                    """, unsafe_allow_html=True)
                    
                    with st.container():
                        st.markdown('<div class="add-stage-modal">', unsafe_allow_html=True)
                        
                        with st.form("new_stage_form"):
                            selected_project_for_stage = st.selectbox(
                                "Select project for new stage:",
                                [f"{p.id}: {p.name} ({p.property.name if p.property else 'No Property'})" for p in projects],
                                key="new_stage_project"
                            )
                            
                            stage_name = st.text_input("Stage Name", key="new_stage_name")
                            stage_description = st.text_area("Description", key="new_stage_description")
                            stage_cost = st.number_input("Projected Cost ($)", min_value=0.0, value=0.0, step=100.0, key="new_stage_cost")
                            stage_status = st.selectbox("Status", ["pending", "in-progress", "completed"], key="new_stage_status")
                            stage_start = st.date_input("Start Date", key="new_stage_start")
                            stage_end = st.date_input("End Date", key="new_stage_end")
                            stage_order = st.number_input("Order Index", min_value=0, value=0, key="new_stage_order")
                            
                            # Get available capital sources for stage
                            capital_sources = get_capital_sources()
                            capital_source_options = ["None"] + [f"{cs.id}: {cs.source_name} - ${cs.amount:,.2f}" for cs in capital_sources]
                            selected_capital_source_str = st.selectbox("Capital Source", capital_source_options, key="new_stage_capital_source")
                            
                            col_submit, col_cancel = st.columns(2)
                            with col_submit:
                                if st.form_submit_button("➕ Add Stage"):
                                    if stage_name and selected_project_for_stage:
                                        project_id = int(selected_project_for_stage.split(':')[0])
                                        
                                        # Handle capital source selection
                                        capital_source_id = None
                                        if selected_capital_source_str != "None":
                                            capital_source_id = int(selected_capital_source_str.split(':')[0])
                                        
                                        stage_data = {
                                            'project_id': project_id,
                                            'name': stage_name,
                                            'description': stage_description,
                                            'projected_cost': stage_cost,
                                            'status': stage_status,
                                            'start_date': datetime.combine(stage_start, datetime.min.time()) if stage_start else None,
                                            'end_date': datetime.combine(stage_end, datetime.min.time()) if stage_end else None,
                                            'order_index': stage_order,
                                            'capital_source_id': capital_source_id
                                        }
                                        
                                        if upsert_project_stage(stage_data):
                                            st.success("Stage added successfully!")
                                            st.session_state.show_new_stage_form = False
                                            st.rerun()
                                        else:
                                            st.error("Failed to add stage")
                                    else:
                                        st.error("Please fill in the stage name and select a project.")
                            
                            with col_cancel:
                                if st.form_submit_button("❌ Cancel"):
                                    st.session_state.show_new_stage_form = False
                                    st.rerun()
                        
                        st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("No projects available. Please add a project first.")
                if st.button("❌ Cancel"):
                    st.session_state.show_new_stage_form = False
                    st.rerun()
    else:
        st.info("No project stages found. Add stages to projects to see them here.")
        if projects:
            st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
            if st.button("➕ Add New", key="add_stage_btn_empty"):
                st.session_state.show_new_stage_form = True
            st.markdown('</div>', unsafe_allow_html=True)

if __name__ == "__main__":
    main() 