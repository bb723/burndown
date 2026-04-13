from typing import TypedDict, Literal, Optional
from datetime import datetime
import pandas as pd
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, joinedload
import streamlit as st
import os

# Database setup
Base = declarative_base()

class Property(Base):
    __tablename__ = 'properties'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    address = Column(String(200))
    property_type = Column(String(50))  # residential, commercial, etc.
    purchase_price = Column(Float, default=0.0)
    purchase_date = Column(DateTime)
    notes = Column(Text)
    capital_source_id = Column(Integer, ForeignKey('capital_sources.id'))
    
    # Relationship to projects
    projects = relationship("Project", back_populates="property")
    # Relationship to capital source
    capital_source = relationship("CapitalSource")

class Project(Base):
    __tablename__ = 'projects'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    property_id = Column(Integer, ForeignKey('properties.id'), nullable=False)
    category = Column(String(50))
    description = Column(Text)
    budget = Column(Float, default=0.0)  # Total project budget
    status = Column(String(20), default='active')  # active, completed, on-hold
    
    # Relationship to property
    property = relationship("Property", back_populates="projects")
    # Relationship to project stages
    stages = relationship("ProjectStage", back_populates="project")

class ProjectStage(Base):
    __tablename__ = 'project_stages'
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    name = Column(String(100), nullable=False)  # siding, roofing, plumbing, electrical, etc.
    description = Column(Text)
    projected_cost = Column(Float, default=0.0)
    spent_to_date = Column(Float, default=0.0)
    status = Column(String(20), default='pending')  # pending, in-progress, completed
    start_date = Column(DateTime)
    end_date = Column(DateTime)
    order_index = Column(Integer, default=0)  # for ordering stages
    capital_source_id = Column(Integer, ForeignKey('capital_sources.id'))
    
    # Relationship to project
    project = relationship("Project", back_populates="stages")
    # Relationship to capital source
    capital_source = relationship("CapitalSource")

class CapitalSource(Base):
    __tablename__ = 'capital_sources'
    
    id = Column(Integer, primary_key=True)
    source_name = Column(String(100), nullable=False)
    amount = Column(Float, nullable=False)
    expected_date = Column(DateTime)
    notes = Column(Text)

class CashEvent(Base):
    __tablename__ = 'cash_events'
    
    id = Column(Integer, primary_key=True)
    event_date = Column(DateTime, nullable=False)
    description = Column(String(200), nullable=False)
    type = Column(String(20), nullable=False)  # 'inflow' or 'outflow'
    amount = Column(Float, nullable=False)
    related_id = Column(Integer)  # points to project, stage, or source table
    related_type = Column(String(20))  # 'project', 'stage', or 'source'

# Database connection
def get_db_session():
    try:
        db_path = "burndown.db"
        engine = create_engine(f"sqlite:///{db_path}")
        Base.metadata.create_all(engine)
        Session = sessionmaker(bind=engine)
        return Session()
    except Exception as e:
        st.error(f"Database connection failed: {e}")
        return None

# TypedDict for events
Event = TypedDict(
    "Event",
    {
        "event_date": datetime,
        "description": str,
        "type": Literal["inflow", "outflow"],
        "amount": float,  # + for inflow, - for outflow
        "related_id": Optional[int],  # points to project, stage, or source table
    },
)

def get_events() -> list[Event]:
    """Retrieve all cash events from database"""
    session = get_db_session()
    if not session:
        return []
    
    try:
        events = session.query(CashEvent).order_by(CashEvent.event_date).all()
        return [
            Event(
                event_date=event.event_date,
                description=event.description,
                type=event.type,
                amount=event.amount,
                related_id=event.related_id
            )
            for event in events
        ]
    except Exception as e:
        st.error(f"Error retrieving events: {e}")
        return []
    finally:
        session.close()

def upsert_property(record):
    """Create or update a property"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        if 'id' in record and record['id']:
            # Update existing property
            property_obj = session.query(Property).filter_by(id=record['id']).first()
            if property_obj:
                for key, value in record.items():
                    if key != 'id':
                        setattr(property_obj, key, value)
        else:
            # Create new property
            property_obj = Property(**{k: v for k, v in record.items() if k != 'id'})
            session.add(property_obj)
        
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error upserting property: {e}")
        return False
    finally:
        session.close()

def upsert_project(record):
    """Create or update a project"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        if 'id' in record and record['id']:
            # Update existing project
            project = session.query(Project).filter_by(id=record['id']).first()
            if project:
                for key, value in record.items():
                    if key != 'id':
                        setattr(project, key, value)
        else:
            # Create new project
            project = Project(**{k: v for k, v in record.items() if k != 'id'})
            session.add(project)
        
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error upserting project: {e}")
        return False
    finally:
        session.close()

def upsert_project_stage(record):
    """Create or update a project stage"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        if 'id' in record and record['id']:
            # Update existing stage
            stage = session.query(ProjectStage).filter_by(id=record['id']).first()
            if stage:
                for key, value in record.items():
                    if key != 'id':
                        setattr(stage, key, value)
        else:
            # Create new stage
            stage = ProjectStage(**{k: v for k, v in record.items() if k != 'id'})
            session.add(stage)
        
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error upserting project stage: {e}")
        return False
    finally:
        session.close()

def upsert_capital(record):
    """Create or update a capital source"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        if 'id' in record and record['id']:
            # Update existing source
            source = session.query(CapitalSource).filter_by(id=record['id']).first()
            if source:
                for key, value in record.items():
                    if key != 'id':
                        setattr(source, key, value)
        else:
            # Create new source
            source = CapitalSource(**{k: v for k, v in record.items() if k != 'id'})
            session.add(source)
        
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error upserting capital source: {e}")
        return False
    finally:
        session.close()

def add_cash_event(event: Event):
    """Add a new cash event"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        cash_event = CashEvent(
            event_date=event['event_date'],
            description=event['description'],
            type=event['type'],
            amount=event['amount'],
            related_id=event.get('related_id'),
            related_type=event.get('related_type', 'source')  # default to source for inflows
        )
        session.add(cash_event)
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error adding cash event: {e}")
        return False
    finally:
        session.close()

def get_properties():
    """Retrieve all properties with capital source information"""
    session = get_db_session()
    if not session:
        return []
    
    try:
        return session.query(Property).options(joinedload(Property.capital_source)).all()
    except Exception as e:
        st.error(f"Error retrieving properties: {e}")
        return []
    finally:
        session.close()

def get_projects():
    """Retrieve all projects with property information and calculated spent amounts"""
    session = get_db_session()
    if not session:
        return []
    
    try:
        projects = session.query(Project).options(joinedload(Project.property)).all()
        
        # Calculate spent_to_date for each project based on stages
        for project in projects:
            total_spent = sum(stage.spent_to_date for stage in project.stages)
            project.spent_to_date = total_spent
        
        return projects
    except Exception as e:
        st.error(f"Error retrieving projects: {e}")
        return []
    finally:
        session.close()

def get_project_stages(project_id=None):
    """Retrieve project stages with capital source information, optionally filtered by project"""
    session = get_db_session()
    if not session:
        return []
    
    try:
        query = session.query(ProjectStage).options(
            joinedload(ProjectStage.project).joinedload(Project.property),
            joinedload(ProjectStage.capital_source)
        )
        if project_id:
            query = query.filter_by(project_id=project_id)
        return query.order_by(ProjectStage.start_date.asc().nullslast()).all()
    except Exception as e:
        st.error(f"Error retrieving project stages: {e}")
        return []
    finally:
        session.close()

def get_capital_sources():
    """Retrieve all capital sources"""
    session = get_db_session()
    if not session:
        return []
    
    try:
        return session.query(CapitalSource).all()
    except Exception as e:
        st.error(f"Error retrieving capital sources: {e}")
        return []
    finally:
        session.close()

def compute_running_balance(initial_budget=250_000) -> pd.DataFrame:
    """
    Returns dataframe sorted by event_date with columns:
    ['event_date','balance','description','type','amount','project_name','source_name','property_name','stage_name']
    Shows only projected events (stages, properties, capital sources) - no actual cash events
    """
    # Initialize empty list for projected events only
    cash_events = []
    
    # Get projected outflows from project stages
    session = get_db_session()
    if session:
        try:
            # Get all project stages with projected costs
            # Include stages that have projected costs regardless of status (pending, in-progress, completed)
            stages = session.query(ProjectStage).filter(
                ProjectStage.projected_cost > 0
            ).options(
                joinedload(ProjectStage.project).joinedload(Project.property),
                joinedload(ProjectStage.capital_source)
            ).all()
            
            for stage in stages:
                # For stages with start dates, use the start date
                # For stages without start dates, use current date but mark them differently
                if stage.start_date:
                    event_date = stage.start_date
                    description = f"Projected: {stage.name} - {stage.project.name}"
                else:
                    event_date = datetime.now()
                    description = f"Projected (No Start Date): {stage.name} - {stage.project.name}"
                
                cash_events.append({
                    'event_date': event_date,
                    'description': description,
                    'type': 'outflow',
                    'amount': -stage.projected_cost,  # Negative for outflow
                    'related_id': stage.id,
                    'related_type': 'stage',
                    'is_actual': False,
                    'project_name': stage.project.name if stage.project else None,
                    'property_name': stage.project.property.name if stage.project and stage.project.property else None,
                    'stage_name': stage.name,
                    'source_name': stage.capital_source.source_name if stage.capital_source else None
                })
            
            # Get property purchase prices as outflows
            properties = session.query(Property).options(joinedload(Property.capital_source)).filter(
                Property.purchase_price > 0,
                Property.purchase_date.isnot(None)
            ).all()
            
            for property_obj in properties:
                if property_obj.purchase_date:
                    cash_events.append({
                        'event_date': property_obj.purchase_date,
                        'description': f"Property Purchase: {property_obj.name}",
                        'type': 'outflow',
                        'amount': -property_obj.purchase_price,  # Negative for outflow
                        'related_id': property_obj.id,
                        'related_type': 'property',
                        'is_actual': False,
                        'project_name': None,
                        'property_name': property_obj.name,
                        'stage_name': None,
                        'source_name': property_obj.capital_source.source_name if property_obj.capital_source else None
                    })
            
            # Get expected inflows from capital sources (only active ones)
            sources = session.query(CapitalSource).filter(
                CapitalSource.expected_date.isnot(None),
                CapitalSource.amount > 0
            ).all()
            
            for source in sources:
                if source.expected_date:
                    cash_events.append({
                        'event_date': source.expected_date,
                        'description': f"Expected: {source.source_name}",
                        'type': 'inflow',
                        'amount': source.amount,  # Positive for inflow
                        'related_id': source.id,
                        'related_type': 'source',
                        'is_actual': False,
                        'project_name': None,
                        'property_name': None,
                        'stage_name': None,
                        'source_name': source.source_name
                    })
                    
        except Exception as e:
            st.error(f"Error retrieving projected data: {e}")
        finally:
            session.close()
    
    if not cash_events:
        # Return initial balance if no events
        return pd.DataFrame({
            'event_date': [datetime.now()],
            'balance': [initial_budget],
            'description': ['Initial Balance'],
            'type': ['initial'],
            'amount': [0],
            'project_name': [None],
            'source_name': [None],
            'property_name': [None],
            'stage_name': [None],
            'is_actual': [True]
        })
    
    # Convert to DataFrame and sort by date
    df = pd.DataFrame(cash_events)
    df = df.sort_values('event_date')
    
    # Calculate running balance
    df['balance'] = initial_budget + df['amount'].cumsum()
    
    # Fill in missing related data for actual events
    if session:
        try:
            for idx, row in df.iterrows():
                if row['is_actual'] and row['related_id']:
                    if row['type'] == 'outflow':
                        # Check if it's a project or stage
                        project = session.query(Project).options(joinedload(Project.property)).filter_by(id=row['related_id']).first()
                        if project:
                            df.at[idx, 'project_name'] = project.name
                            df.at[idx, 'property_name'] = project.property.name if project.property else None
                        else:
                            # Check if it's a stage
                            stage = session.query(ProjectStage).options(joinedload(ProjectStage.project).joinedload(Project.property)).filter_by(id=row['related_id']).first()
                            if stage:
                                df.at[idx, 'stage_name'] = stage.name
                                df.at[idx, 'project_name'] = stage.project.name if stage.project else None
                                df.at[idx, 'property_name'] = stage.project.property.name if stage.project and stage.project.property else None
                    elif row['type'] == 'inflow':
                        source = session.query(CapitalSource).filter_by(id=row['related_id']).first()
                        if source:
                            df.at[idx, 'source_name'] = source.source_name
        except Exception as e:
            st.error(f"Error retrieving related data: {e}")
        finally:
            session.close()
    
    return df[['event_date', 'balance', 'description', 'type', 'amount', 'project_name', 'source_name', 'property_name', 'stage_name', 'is_actual', 'related_type']]

def delete_property(property_id: int):
    """Delete a property"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        property_obj = session.query(Property).filter_by(id=property_id).first()
        if property_obj:
            session.delete(property_obj)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        st.error(f"Error deleting property: {e}")
        return False
    finally:
        session.close()

def delete_project(project_id: int):
    """Delete a project and all its stages"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        project = session.query(Project).filter_by(id=project_id).first()
        if project:
            # First delete all stages associated with this project
            stages = session.query(ProjectStage).filter_by(project_id=project_id).all()
            for stage in stages:
                session.delete(stage)
            
            # Then delete the project
            session.delete(project)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        st.error(f"Error deleting project: {e}")
        return False
    finally:
        session.close()

def delete_project_stage(stage_id: int):
    """Delete a project stage"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        stage = session.query(ProjectStage).filter_by(id=stage_id).first()
        if stage:
            session.delete(stage)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        st.error(f"Error deleting project stage: {e}")
        return False
    finally:
        session.close()

def delete_capital_source(source_id: int):
    """Delete a capital source"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        source = session.query(CapitalSource).filter_by(id=source_id).first()
        if source:
            session.delete(source)
            session.commit()
            return True
        return False
    except Exception as e:
        session.rollback()
        st.error(f"Error deleting capital source: {e}")
        return False
    finally:
        session.close()

def clear_all_cash_events():
    """Clear all cash events to reset the projection"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        session.query(CashEvent).delete()
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error clearing cash events: {e}")
        return False
    finally:
        session.close()

def clear_inflow_events():
    """Clear all inflow events from the database"""
    session = get_db_session()
    if not session:
        return False
    
    try:
        session.query(CashEvent).filter(CashEvent.type == 'inflow').delete()
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        st.error(f"Error clearing inflow events: {e}")
        return False
    finally:
        session.close()

def get_property_capital_utilization(property_id):
    """Calculate total capital utilization for a property (purchase price + all project stages)"""
    session = get_db_session()
    if not session:
        return 0.0
    
    try:
        # Get the property
        property_obj = session.query(Property).filter_by(id=property_id).first()
        if not property_obj:
            return 0.0
        
        # Start with purchase price
        total_utilization = property_obj.purchase_price or 0.0
        
        # Add all project stages for this property
        stages = session.query(ProjectStage).join(Project).filter(
            Project.property_id == property_id
        ).all()
        
        for stage in stages:
            total_utilization += stage.projected_cost or 0.0
        
        return total_utilization
        
    except Exception as e:
        st.error(f"Error calculating capital utilization: {e}")
        return 0.0
    finally:
        session.close() 