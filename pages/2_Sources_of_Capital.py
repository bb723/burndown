import streamlit as st
import pandas as pd
from datetime import datetime
from data import get_capital_sources, upsert_capital, delete_capital_source, add_cash_event, get_properties, get_project_stages

st.set_page_config(page_title="Sources of Capital - Burndown", page_icon="💰", layout="wide")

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
    st.title("💰 Sources of Capital")
    
    # Initialize session state for forms
    if 'source_form_key' not in st.session_state:
        st.session_state.source_form_key = 0
    if 'edit_source_id' not in st.session_state:
        st.session_state.edit_source_id = None
    if 'delete_source_id' not in st.session_state:
        st.session_state.delete_source_id = None
    if 'show_new_source_form' not in st.session_state:
        st.session_state.show_new_source_form = False
    
    # Main content area
    sources = get_capital_sources()
    
    if not sources:
        st.info("No capital sources found. Add your first capital source using the button below.")
        # Show add source button even when no sources exist
        st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
        if st.button("➕ Add New", key="add_source_btn_empty"):
            st.session_state.show_new_source_form = True
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Add New Source Modal (for empty state)
        if st.session_state.show_new_source_form:
            with st.expander("➕ Add New Capital Source", expanded=True):
                st.subheader("Create New Capital Source")
                
                with st.form("new_source_form_empty"):
                    source_name = st.text_input("Source Name", key="new_source_name_empty")
                    amount = st.number_input("Amount ($)", min_value=0.0, value=0.0, step=1000.0, key="new_amount_empty")
                    
                    # Add source type selection
                    source_type = st.selectbox(
                        "Source Type",
                        ["Expected Inflow", "Initial Capital", "Loan", "Investment", "Other"],
                        help="Select 'Initial Capital' for your starting balance, or 'Expected Inflow' for future capital",
                        key="new_source_type_empty"
                    )
                    
                    # Show date field only for expected inflows
                    if source_type == "Expected Inflow":
                        expected_date = st.date_input("Expected Date", key="new_expected_date_empty")
                    else:
                        expected_date = None
                    
                    notes = st.text_area("Notes", key="new_notes_empty")
                    
                    col_submit, col_cancel = st.columns(2)
                    with col_submit:
                        if st.form_submit_button("➕ Add Source"):
                            if source_name and amount > 0:
                                # For Initial Capital, set the date to today
                                if source_type == "Initial Capital":
                                    actual_date = datetime.now().date()
                                    source_data = {
                                        'source_name': source_name,
                                        'amount': amount,
                                        'expected_date': datetime.combine(actual_date, datetime.min.time()),
                                        'notes': f"{source_type}: {notes}" if notes else source_type
                                    }
                                else:
                                    source_data = {
                                        'source_name': source_name,
                                        'amount': amount,
                                        'expected_date': datetime.combine(expected_date, datetime.min.time()) if expected_date else None,
                                        'notes': f"{source_type}: {notes}" if notes else source_type
                                    }
                                
                                if upsert_capital(source_data):
                                    st.success("Capital source added successfully!")
                                    st.session_state.show_new_source_form = False
                                    st.session_state.source_form_key += 1
                                    st.rerun()
                                else:
                                    st.error("Failed to add capital source")
                            else:
                                st.error("Please fill in the source name and amount.")
                    
                    with col_cancel:
                        if st.form_submit_button("❌ Cancel"):
                            st.session_state.show_new_source_form = False
                            st.rerun()
        
        return
    
    # Display sources in an interactive table
    st.header("Current Capital Sources")
    
    # Table header
    with st.container():
        col1, col2, col3, col4, col5, col6, col7 = st.columns([3, 2, 2, 2, 2, 1, 1])
        
        with col1:
            st.markdown("**Source Name**")
        with col2:
            st.markdown("**Amount**")
        with col3:
            st.markdown("**Type**")
        with col4:
            st.markdown("**Expected Date**")
        with col5:
            st.markdown("**Notes**")
        with col6:
            st.markdown("**Edit**")
        with col7:
            st.markdown("**Delete**")
    
    st.divider()
    
    # Table rows
    for source in sources:
        with st.container():
            col1, col2, col3, col4, col5, col6, col7 = st.columns([3, 2, 2, 2, 2, 1, 1])
            
            with col1:
                st.markdown(f"**{source.source_name}**")
            with col2:
                st.markdown(f"${source.amount:,.2f}")
            with col3:
                # Extract source type from notes
                source_type = "Expected Inflow"
                if source.notes and "Initial Capital:" in source.notes:
                    source_type = "Initial Capital"
                elif source.notes and "Loan:" in source.notes:
                    source_type = "Loan"
                elif source.notes and "Investment:" in source.notes:
                    source_type = "Investment"
                elif source.notes and "Other:" in source.notes:
                    source_type = "Other"
                st.markdown(source_type)
            with col4:
                                    st.markdown(source.expected_date.strftime('%m/%d/%Y') if source.expected_date else 'N/A')
            with col5:
                # Show clean notes without type prefix
                clean_notes = source.notes or 'N/A'
                if ":" in clean_notes:
                    clean_notes = clean_notes.split(":", 1)[1].strip()
                st.markdown(clean_notes)
            with col6:
                if st.button("✏️", key=f"edit_btn_{source.id}", help="Edit source", use_container_width=True):
                    st.session_state.edit_source_id = source.id
            with col7:
                if st.button("🗑️", key=f"delete_btn_{source.id}", help="Delete source", type="secondary", use_container_width=True):
                    st.session_state.delete_source_id = source.id
            
            st.divider()
    
    # Add New Source Button
    st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
    if st.button("➕ Add New", key="add_source_btn"):
        st.session_state.show_new_source_form = True
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Add New Source Modal
    if st.session_state.show_new_source_form:
        with st.expander("➕ Add New Capital Source", expanded=True):
            st.subheader("Create New Capital Source")
            
            with st.form("new_source_form"):
                source_name = st.text_input("Source Name", key="new_source_name")
                amount = st.number_input("Amount ($)", min_value=0.0, value=0.0, step=1000.0, key="new_amount")
                
                # Add source type selection
                source_type = st.selectbox(
                    "Source Type",
                    ["Expected Inflow", "Initial Capital", "Loan", "Investment", "Other"],
                    help="Select 'Initial Capital' for your starting balance, or 'Expected Inflow' for future capital",
                    key="new_source_type"
                )
                
                # Show date field only for expected inflows
                if source_type == "Expected Inflow":
                    expected_date = st.date_input("Expected Date", key="new_expected_date")
                else:
                    expected_date = None
                
                notes = st.text_area("Notes", key="new_notes")
                
                col_submit, col_cancel = st.columns(2)
                with col_submit:
                    if st.form_submit_button("➕ Add Source"):
                        if source_name and amount > 0:
                            # For Initial Capital, set the date to today
                            if source_type == "Initial Capital":
                                actual_date = datetime.now().date()
                                source_data = {
                                    'source_name': source_name,
                                    'amount': amount,
                                    'expected_date': datetime.combine(actual_date, datetime.min.time()),
                                    'notes': f"{source_type}: {notes}" if notes else source_type
                                }
                            else:
                                source_data = {
                                    'source_name': source_name,
                                    'amount': amount,
                                    'expected_date': datetime.combine(expected_date, datetime.min.time()) if expected_date else None,
                                    'notes': f"{source_type}: {notes}" if notes else source_type
                                }
                            
                            if upsert_capital(source_data):
                                st.success("Capital source added successfully!")
                                st.session_state.show_new_source_form = False
                                st.session_state.source_form_key += 1
                                st.rerun()
                            else:
                                st.error("Failed to add capital source")
                        else:
                            st.error("Please fill in the source name and amount.")
                
                with col_cancel:
                    if st.form_submit_button("❌ Cancel"):
                        st.session_state.show_new_source_form = False
                        st.rerun()
    
    # Edit Source Modal
    if st.session_state.edit_source_id is not None:
        source_to_edit = next((s for s in sources if s.id == st.session_state.edit_source_id), None)
        
        if source_to_edit:
            with st.expander("✏️ Edit Capital Source", expanded=True):
                st.subheader(f"Edit: {source_to_edit.source_name}")
                
                with st.form("edit_source_modal"):
                    edit_name = st.text_input("Source Name", value=source_to_edit.source_name, key="edit_source_name")
                    edit_amount = st.number_input("Amount ($)", min_value=0.0, value=float(source_to_edit.amount), step=1000.0, key="edit_amount")
                    
                    # Determine current source type from notes
                    current_source_type = "Expected Inflow"
                    if source_to_edit.notes and "Initial Capital:" in source_to_edit.notes:
                        current_source_type = "Initial Capital"
                    elif source_to_edit.notes and "Loan:" in source_to_edit.notes:
                        current_source_type = "Loan"
                    elif source_to_edit.notes and "Investment:" in source_to_edit.notes:
                        current_source_type = "Investment"
                    elif source_to_edit.notes and "Other:" in source_to_edit.notes:
                        current_source_type = "Other"
                    
                    edit_source_type = st.selectbox(
                        "Source Type",
                        ["Expected Inflow", "Initial Capital", "Loan", "Investment", "Other"],
                        index=["Expected Inflow", "Initial Capital", "Loan", "Investment", "Other"].index(current_source_type),
                        key="edit_source_type"
                    )
                    
                    # Show date field only for expected inflows
                    if edit_source_type == "Expected Inflow":
                        edit_date = st.date_input("Expected Date", value=source_to_edit.expected_date.date() if source_to_edit.expected_date else None, key="edit_expected_date")
                    else:
                        edit_date = None
                    
                    # Extract notes without the source type prefix
                    clean_notes = source_to_edit.notes or ""
                    if ":" in clean_notes:
                        clean_notes = clean_notes.split(":", 1)[1].strip()
                    
                    edit_notes = st.text_area("Notes", value=clean_notes, key="edit_notes")
                    
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.form_submit_button("💾 Save Changes"):
                            # For Initial Capital, set the date to today if not already set
                            if edit_source_type == "Initial Capital" and not edit_date:
                                edit_date = datetime.now().date()
                            
                            update_data = {
                                'id': source_to_edit.id,
                                'source_name': edit_name,
                                'amount': edit_amount,
                                'expected_date': datetime.combine(edit_date, datetime.min.time()) if edit_date else None,
                                'notes': f"{edit_source_type}: {edit_notes}" if edit_notes else edit_source_type
                            }
                            
                            if upsert_capital(update_data):
                                st.success("Capital source updated successfully!")
                                st.session_state.edit_source_id = None
                                st.rerun()
                            else:
                                st.error("Failed to update capital source")
                    
                    with col_cancel:
                        if st.form_submit_button("❌ Cancel"):
                            st.session_state.edit_source_id = None
                            st.rerun()
    
    # Delete Source Modal
    if st.session_state.delete_source_id is not None:
        source_to_delete = next((s for s in sources if s.id == st.session_state.delete_source_id), None)
        
        if source_to_delete:
            with st.expander("🗑️ Delete Capital Source", expanded=True):
                st.subheader(f"Delete: {source_to_delete.source_name}")
                st.warning(f"Are you sure you want to delete '{source_to_delete.source_name}'? This action cannot be undone.")
                
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("🗑️ Confirm Delete", type="primary"):
                        if delete_capital_source(source_to_delete.id):
                            st.success("Capital source deleted successfully!")
                            st.session_state.delete_source_id = None
                            st.rerun()
                        else:
                            st.error("Failed to delete capital source")
                
                with col_cancel:
                    if st.button("❌ Cancel"):
                        st.session_state.delete_source_id = None
                        st.rerun()
    
    # Running Total Section
    st.header("💰 Running Total Analysis")
    
    # Filter by capital source
    source_filter = st.selectbox(
        "Filter by Capital Source:",
        ["All Sources"] + [source.source_name for source in sources],
        help="Select a specific capital source to see its running total, or 'All Sources' to see overall balance"
    )
    
    # Get all events for running total
    all_events = []
    
    # Add capital sources as inflows
    for source in sources:
        if source_filter == "All Sources" or source.source_name == source_filter:
            if source.expected_date:
                all_events.append({
                    'date': source.expected_date,
                    'description': f"Capital Source: {source.source_name}",
                    'amount': source.amount,
                    'type': 'inflow',
                    'source_name': source.source_name
                })
    
    # Add property purchases as outflows
    properties = get_properties()
    for property_obj in properties:
        if property_obj.purchase_date and property_obj.purchase_price > 0:
            # Only include if it matches the filter or if showing all sources
            if source_filter == "All Sources" or (property_obj.capital_source and property_obj.capital_source.source_name == source_filter):
                all_events.append({
                    'date': property_obj.purchase_date,
                    'description': f"Property Purchase: {property_obj.name}",
                    'amount': -property_obj.purchase_price,
                    'type': 'outflow',
                    'source_name': property_obj.capital_source.source_name if property_obj.capital_source else 'Unassigned'
                })
    
    # Add project stages as outflows
    stages = get_project_stages()
    for stage in stages:
        if stage.start_date and stage.projected_cost > 0:
            # Only include if it matches the filter or if showing all sources
            if source_filter == "All Sources" or (stage.capital_source and stage.capital_source.source_name == source_filter):
                all_events.append({
                    'date': stage.start_date,
                    'description': f"Project Stage: {stage.name} - {stage.project.name}",
                    'amount': -stage.projected_cost,
                    'type': 'outflow',
                    'source_name': stage.capital_source.source_name if stage.capital_source else 'Unassigned'
                })
    
    # Sort events by date
    all_events.sort(key=lambda x: x['date'])
    
    # Calculate running balance
    running_balance = 0
    balance_data = []
    
    for event in all_events:
        running_balance += event['amount']
        balance_data.append({
            'Date': event['date'].strftime('%m/%d/%Y'),
            'Description': event['description'],
            'Amount': f"${event['amount']:+,.2f}",
            'Type': event['type'].title(),
            'Source': event['source_name'],
            'Running Balance': f"${running_balance:,.2f}"
        })
    
    # Display running total
    if balance_data:
        # Create DataFrame for display
        df = pd.DataFrame(balance_data)
        
        # Show summary metrics
        col1, col2, col3 = st.columns(3)
        with col1:
            total_inflows = sum(event['amount'] for event in all_events if event['amount'] > 0)
            st.metric("Total Inflows", f"${total_inflows:,.2f}")
        with col2:
            total_outflows = abs(sum(event['amount'] for event in all_events if event['amount'] < 0))
            st.metric("Total Outflows", f"${total_outflows:,.2f}")
        with col3:
            final_balance = running_balance
            balance_color = "green" if final_balance >= 0 else "red"
            st.metric("Final Balance", f"${final_balance:,.2f}", delta=None)
        
        # Display the running balance table
        st.subheader("Running Balance Timeline")
        st.dataframe(df, use_container_width=True)
        
        # Download CSV option
        if st.button("📊 Download Running Total CSV", key="download_running_total"):
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download Running Total CSV",
                data=csv,
                file_name=f"running_total_{source_filter.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                key="download_running_total_csv"
            )
    else:
        st.info("No events found for the selected filter. Add capital sources, properties, and project stages to see the running total.")


if __name__ == "__main__":
    main() 