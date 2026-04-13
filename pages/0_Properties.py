import streamlit as st
import pandas as pd
from datetime import datetime
from data import get_properties, upsert_property, delete_property, get_property_capital_utilization, get_capital_sources

st.set_page_config(page_title="Properties - Burndown", page_icon="🏠", layout="wide")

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
    st.title("🏠 Properties Management")
    
    # Initialize session state for forms
    if 'property_form_key' not in st.session_state:
        st.session_state.property_form_key = 0
    if 'edit_property_id' not in st.session_state:
        st.session_state.edit_property_id = None
    if 'delete_property_id' not in st.session_state:
        st.session_state.delete_property_id = None
    if 'show_new_property_form' not in st.session_state:
        st.session_state.show_new_property_form = False
    
    # Main content area
    properties = get_properties()
    
    if not properties:
        st.info("No properties found. Add your first property using the button below.")
        # Show add property button even when no properties exist
        st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
        if st.button("➕ Add New", key="add_property_btn_empty"):
            st.session_state.show_new_property_form = True
        st.markdown('</div>', unsafe_allow_html=True)
        return
    
    # Display properties in an interactive table
    st.header("Current Properties")
    
    # Calculate total capital utilization across all properties
    total_capital_utilization = sum(get_property_capital_utilization(prop.id) for prop in properties)
    
    # Display summary metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Properties", len(properties))
    with col2:
        st.metric("Total Purchase Price", f"${sum(prop.purchase_price or 0 for prop in properties):,.2f}")
    with col3:
        st.metric("Total Capital Utilization", f"${total_capital_utilization:,.2f}")
    
    st.divider()
    
    # Table header
    with st.container():
        col1, col2, col3, col4, col5, col6, col7, col8, col9, col10 = st.columns([3, 2, 2, 2, 2, 2, 2, 2, 1, 1])
        
        with col1:
            st.markdown("**Property Name**")
        with col2:
            st.markdown("**Address**")
        with col3:
            st.markdown("**Type**")
        with col4:
            st.markdown("**Purchase Price**")
        with col5:
            st.markdown("**Purchase Date**")
        with col6:
            st.markdown("**Capital Source**")
        with col7:
            st.markdown("**Capital Utilization**", help="Total capital utilization includes the property purchase price plus all projected costs from project stages")
        with col8:
            st.markdown("**Notes**")
        with col9:
            st.markdown("**Edit**")
        with col10:
            st.markdown("**Delete**")
    
    st.divider()
    
    # Table rows
    for property_obj in properties:
        with st.container():
            col1, col2, col3, col4, col5, col6, col7, col8, col9, col10 = st.columns([3, 2, 2, 2, 2, 2, 2, 2, 1, 1])
            
            with col1:
                st.markdown(f"**{property_obj.name}**")
            with col2:
                st.markdown(property_obj.address or 'N/A')
            with col3:
                st.markdown(property_obj.property_type or 'N/A')
            with col4:
                st.markdown(f"${property_obj.purchase_price:,.2f}")
            with col5:
                purchase_date_str = property_obj.purchase_date.strftime('%m/%d/%Y') if property_obj.purchase_date else 'N/A'
                st.markdown(purchase_date_str)
            with col6:
                # Display capital source
                capital_source_name = property_obj.capital_source.source_name if property_obj.capital_source else 'N/A'
                st.markdown(capital_source_name)
            with col7:
                # Calculate capital utilization
                capital_utilization = get_property_capital_utilization(property_obj.id)
                # Color code based on utilization level
                if capital_utilization > 0:
                    st.markdown(f"<span style='color: #e74c3c; font-weight: bold;'>${capital_utilization:,.2f}</span>", unsafe_allow_html=True)
                else:
                    st.markdown(f"${capital_utilization:,.2f}")
            with col8:
                st.markdown(property_obj.notes or 'N/A')
            with col9:
                if st.button("✏️", key=f"edit_btn_{property_obj.id}", help="Edit property", use_container_width=True):
                    st.session_state.edit_property_id = property_obj.id
            with col10:
                if st.button("🗑️", key=f"delete_btn_{property_obj.id}", help="Delete property", type="secondary", use_container_width=True):
                    st.session_state.delete_property_id = property_obj.id
            
            st.divider()
    
    # Add New Property Button
    st.markdown('<div class="add-new-btn">', unsafe_allow_html=True)
    if st.button("➕ Add New", key="add_property_btn"):
        st.session_state.show_new_property_form = True
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Add New Property Modal
    if st.session_state.show_new_property_form:
        with st.expander("➕ Add New Property", expanded=True):
            st.subheader("Create New Property")
            
            with st.form("new_property_form"):
                name = st.text_input("Property Name", key="new_property_name")
                address = st.text_input("Address", key="new_address")
                property_type = st.selectbox(
                    "Property Type",
                    ["residential", "commercial", "industrial", "mixed-use", "land"],
                    key="new_property_type"
                )
                purchase_price = st.number_input("Purchase Price ($)", min_value=0.0, value=0.0, step=10000.0, key="new_purchase_price")
                purchase_date = st.date_input("Purchase Date", key="new_purchase_date")
                
                # Get available capital sources
                capital_sources = get_capital_sources()
                capital_source_options = ["None"] + [f"{cs.id}: {cs.source_name} - ${cs.amount:,.2f}" for cs in capital_sources]
                selected_capital_source_str = st.selectbox("Capital Source", capital_source_options, key="new_property_capital_source")
                
                notes = st.text_area("Notes", key="new_notes")
                
                col_submit, col_cancel = st.columns(2)
                with col_submit:
                    if st.form_submit_button("➕ Add Property"):
                        if name:
                            # Handle capital source selection
                            capital_source_id = None
                            if selected_capital_source_str != "None":
                                capital_source_id = int(selected_capital_source_str.split(':')[0])
                            
                            property_data = {
                                'name': name,
                                'address': address,
                                'property_type': property_type,
                                'purchase_price': purchase_price,
                                'purchase_date': datetime.combine(purchase_date, datetime.min.time()) if purchase_date else None,
                                'capital_source_id': capital_source_id,
                                'notes': notes
                            }
                            
                            if upsert_property(property_data):
                                st.success("Property added successfully!")
                                st.session_state.show_new_property_form = False
                                st.session_state.property_form_key += 1
                                st.rerun()
                            else:
                                st.error("Failed to add property")
                        else:
                            st.error("Please fill in the property name.")
                
                with col_cancel:
                    if st.form_submit_button("❌ Cancel"):
                        st.session_state.show_new_property_form = False
                        st.rerun()
    
    # Edit Property Modal
    if st.session_state.edit_property_id is not None:
        property_to_edit = next((p for p in properties if p.id == st.session_state.edit_property_id), None)
        
        if property_to_edit:
            with st.expander("✏️ Edit Property", expanded=True):
                st.subheader(f"Edit: {property_to_edit.name}")
                
                with st.form("edit_property_modal"):
                    edit_name = st.text_input("Property Name", value=property_to_edit.name, key="edit_property_name")
                    edit_address = st.text_input("Address", value=property_to_edit.address or "", key="edit_address")
                    edit_type = st.selectbox(
                        "Property Type",
                        ["residential", "commercial", "industrial", "mixed-use", "land"],
                        index=["residential", "commercial", "industrial", "mixed-use", "land"].index(property_to_edit.property_type) if property_to_edit.property_type else 0,
                        key="edit_property_type"
                    )
                    edit_price = st.number_input("Purchase Price ($)", min_value=0.0, value=float(property_to_edit.purchase_price), step=10000.0, key="edit_purchase_price")
                    edit_date = st.date_input("Purchase Date", value=property_to_edit.purchase_date.date() if property_to_edit.purchase_date else None, key="edit_purchase_date")
                    
                    # Get available capital sources for editing
                    capital_sources = get_capital_sources()
                    capital_source_options = ["None"] + [f"{cs.id}: {cs.source_name} - ${cs.amount:,.2f}" for cs in capital_sources]
                    
                    # Find current capital source index
                    current_capital_source = f"{property_to_edit.capital_source.id}: {property_to_edit.capital_source.source_name} - ${property_to_edit.capital_source.amount:,.2f}" if property_to_edit.capital_source else "None"
                    capital_source_index = capital_source_options.index(current_capital_source) if current_capital_source in capital_source_options else 0
                    
                    edit_capital_source = st.selectbox("Capital Source", capital_source_options, index=capital_source_index, key="edit_property_capital_source")
                    
                    edit_notes = st.text_area("Notes", value=property_to_edit.notes or "", key="edit_notes")
                    
                    col_save, col_cancel = st.columns(2)
                    with col_save:
                        if st.form_submit_button("💾 Save Changes"):
                            # Handle capital source selection
                            capital_source_id = None
                            if edit_capital_source != "None":
                                capital_source_id = int(edit_capital_source.split(':')[0])
                            
                            update_data = {
                                'id': property_to_edit.id,
                                'name': edit_name,
                                'address': edit_address,
                                'property_type': edit_type,
                                'purchase_price': edit_price,
                                'purchase_date': datetime.combine(edit_date, datetime.min.time()) if edit_date else None,
                                'capital_source_id': capital_source_id,
                                'notes': edit_notes
                            }
                            
                            if upsert_property(update_data):
                                st.success("Property updated successfully!")
                                st.session_state.edit_property_id = None
                                st.rerun()
                            else:
                                st.error("Failed to update property")
                    
                    with col_cancel:
                        if st.form_submit_button("❌ Cancel"):
                            st.session_state.edit_property_id = None
                            st.rerun()
    
    # Delete Property Modal
    if st.session_state.delete_property_id is not None:
        property_to_delete = next((p for p in properties if p.id == st.session_state.delete_property_id), None)
        
        if property_to_delete:
            with st.expander("🗑️ Delete Property", expanded=True):
                st.subheader(f"Delete: {property_to_delete.name}")
                st.warning(f"⚠️ Are you sure you want to delete '{property_to_delete.name}'? This will also delete all associated projects and stages! This action cannot be undone.")
                
                col_confirm, col_cancel = st.columns(2)
                with col_confirm:
                    if st.button("🗑️ Confirm Delete", type="primary"):
                        if delete_property(property_to_delete.id):
                            st.success("Property deleted successfully!")
                            st.session_state.delete_property_id = None
                            st.rerun()
                        else:
                            st.error("Failed to delete property")
                
                with col_cancel:
                    if st.button("❌ Cancel"):
                        st.session_state.delete_property_id = None
                        st.rerun()

if __name__ == "__main__":
    main() 